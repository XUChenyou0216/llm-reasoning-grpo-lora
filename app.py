import json
import os
import re
import time
from pathlib import Path

from flask import Flask, jsonify, render_template, request


ROOT = Path(__file__).resolve().parent
MODEL_PATH = Path(os.environ.get("MODEL_PATH", ROOT / "Qwen2-1.5B-Instruct"))
LORA_DIR = Path(os.environ.get("LORA_DIR", ROOT / "grpo_output" / "grpo_saved_lora"))
OUTPUT_DIR = ROOT / "grpo_output"

THINK_START = "<think>"
THINK_END = "</think>"
ANSWER_START = "<answer>"
ANSWER_END = "</answer>"

SYSTEM_PROMPT = f"""You are a helpful math assistant.

Solve the math problem step by step.
Carefully track units, quantities, and percentage relationships.
For percentage and profit problems, identify the correct base quantity and avoid double counting.
Before writing the final answer, check the final arithmetic once.

Your response must use this exact format:

{THINK_START}
Write your step-by-step reasoning here.
{THINK_END}
{ANSWER_START}answer{ANSWER_END}

The answer must be only the final number, without units, symbols, commas, or explanation."""


def read_json(path):
    with Path(path).open("r", encoding="utf-8") as file:
        return json.load(file)


def extract_answer(text):
    match = re.search(
        re.escape(ANSWER_START) + r"\s*(.*?)\s*" + re.escape(ANSWER_END),
        text or "",
        flags=re.DOTALL,
    )
    if match:
        return match.group(1).strip(), True

    numbers = re.findall(r"-?\d+(?:\.\d+)?", text or "")
    return (numbers[-1], False) if numbers else (None, False)


def split_reasoning(text):
    match = re.search(
        re.escape(THINK_START) + r"(.*?)" + re.escape(THINK_END),
        text or "",
        flags=re.DOTALL,
    )
    answer, has_format = extract_answer(text)
    return {
        "reasoning": match.group(1).strip() if match else "",
        "answer": answer,
        "has_format": has_format,
    }


def load_metrics():
    metrics = {}
    for name in ("base", "lora"):
        files = sorted(OUTPUT_DIR.glob(f"metrics_*_{name}_*.json"))
        if files:
            data = read_json(files[-1])
            metrics[name] = data.get("results", {}).get("summary", {})
    return metrics


def load_examples(limit=6):
    path = OUTPUT_DIR / "responses_lora" / "round_1_responses.json"
    if not path.exists():
        return []
    data = read_json(path)
    return [
        {
            "question": item.get("question", ""),
            "answer": item.get("predicted", ""),
            "correct": item.get("correct", False),
        }
        for item in data.get("results", [])[:limit]
    ]


class QwenLoraRuntime:
    def __init__(self, model_path, lora_dir):
        self.model_path = Path(model_path)
        self.lora_dir = Path(lora_dir)
        self.model = None
        self.tokenizer = None
        self.device = "cpu"
        self.error = None

    def dependency_error(self):
        missing = []
        for package in ("torch", "transformers", "peft", "safetensors"):
            try:
                __import__(package)
            except Exception:
                missing.append(package)
        if missing:
            return "Missing Python packages: " + ", ".join(missing)
        return None

    def status(self):
        if not self.model_path.exists():
            return False, f"Base model directory not found: {self.model_path}"
        if not (self.model_path / "config.json").exists():
            return False, f"config.json not found in base model directory: {self.model_path}"
        if not self.lora_dir.exists():
            return False, f"LoRA directory not found: {self.lora_dir}"
        if not (self.lora_dir / "adapter_model.safetensors").exists():
            return False, f"adapter_model.safetensors not found in: {self.lora_dir}"
        dependency_error = self.dependency_error()
        if dependency_error:
            return False, dependency_error
        return True, "Ready"

    def load(self):
        ready, message = self.status()
        if not ready:
            self.error = message
            raise RuntimeError(message)
        if self.model is not None:
            return

        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if self.device == "cuda" else torch.float32

        self.tokenizer = AutoTokenizer.from_pretrained(
            str(self.model_path),
            trust_remote_code=True,
            local_files_only=True,
        )
        base_model = AutoModelForCausalLM.from_pretrained(
            str(self.model_path),
            torch_dtype=dtype,
            device_map="auto" if self.device == "cuda" else None,
            trust_remote_code=True,
            local_files_only=True,
        )
        self.model = PeftModel.from_pretrained(base_model, str(self.lora_dir))
        self.model.eval()
        if self.device == "cpu":
            self.model.to(self.device)
        self.error = None

    def generate(self, question, temperature=0.7, max_new_tokens=768):
        self.load()
        import torch

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ]
        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=int(max_new_tokens),
                do_sample=float(temperature) > 0,
                temperature=max(float(temperature), 0.01),
                pad_token_id=self.tokenizer.eos_token_id,
            )

        generated = outputs[0][inputs["input_ids"].shape[-1] :]
        text = self.tokenizer.decode(generated, skip_special_tokens=True).strip()
        parsed = split_reasoning(text)
        return {
            "response": text,
            "reasoning": parsed["reasoning"] or text,
            "answer": parsed["answer"],
            "has_format": parsed["has_format"],
            "device": self.device,
        }


app = Flask(__name__)
runtime = QwenLoraRuntime(MODEL_PATH, LORA_DIR)
METRICS = load_metrics()
EXAMPLES = load_examples()


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/status")
def api_status():
    ready, message = runtime.status()
    return jsonify(
        {
            "ready": ready,
            "message": message,
            "model_path": str(runtime.model_path),
            "lora_dir": str(runtime.lora_dir),
            "metrics": METRICS,
            "examples": EXAMPLES,
        }
    )


@app.post("/api/generate")
def api_generate():
    payload = request.get_json(force=True) or {}
    question = (payload.get("question") or "").strip()
    if not question:
        return jsonify({"error": "请输入一道数学题。"}), 400

    start = time.time()
    try:
        result = runtime.generate(
            question=question,
            temperature=payload.get("temperature", 0.7),
            max_new_tokens=payload.get("max_new_tokens", 768),
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 503

    result["elapsed_seconds"] = round(time.time() - start, 2)
    return jsonify(result)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "7860"))
    app.run(host="127.0.0.1", port=port, debug=True)
