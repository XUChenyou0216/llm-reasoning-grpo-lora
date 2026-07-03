from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

required_paths = [
    "app.py",
    "run_server.py",
    "requirements.txt",
    "templates/index.html",
    "static/app.js",
    "static/styles.css",
    "grpo_output/grpo_saved_lora/adapter_config.json",
    "grpo_output/grpo_saved_lora/adapter_model.safetensors",
    "demo_materials/DEMO_README.md",
    "demo_materials/TECHNICAL_PATH.md",
    "demo_materials/DATA_AND_PRIVACY.md",
    "demo_materials/sample_questions.json",
]

optional_local_paths = [
    "Qwen2-1.5B-Instruct/config.json",
    "Qwen2-1.5B-Instruct/model.safetensors",
]


def check(paths, label):
    print(f"\n{label}")
    ok = True
    for rel_path in paths:
        path = ROOT / rel_path
        exists = path.exists()
        status = "OK" if exists else "MISSING"
        print(f"- {status}: {rel_path}")
        ok = ok and exists
    return ok


if __name__ == "__main__":
    required_ok = check(required_paths, "Required demo assets")
    check(optional_local_paths, "Optional local base model assets")
    print("\nResult:", "READY" if required_ok else "INCOMPLETE")
