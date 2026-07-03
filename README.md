# llm-reasoning-grpo-lora

This project improves the mathematical reasoning ability of Qwen2-1.5B-Instruct with GRPO and LoRA, then wraps the adapted model as an interactive Web demo.

## Overview

The project contains an end-to-end workflow:

1. Load a pretrained Qwen2-1.5B-Instruct model.
2. Attach and train a LoRA adapter with GRPO.
3. Prepare GSM8K-style math problems in chat format.
4. Use reward functions to encourage correct answers and structured reasoning.
5. Evaluate the base and LoRA models across multiple rounds.
6. Serve the adapted model through a Flask Web interface.

The Web demo lets users input a math word problem and view the model's step-by-step reasoning, final answer, model status, and evaluation metrics.

## Main Result

The evaluation artifacts in `grpo_output/` show a clear improvement after fine-tuning:

- Base model mean solve rate: 10.45%
- LoRA model mean solve rate: 67.76%
- LoRA format rate: 100.00%
- Average thinking tokens: 140.6 for LoRA vs 49.0 for base

These results are averaged across 5 evaluation rounds on GSM8K.

## Repository Contents

- `P01_Enhancing_Reasoning_Capability_in_LLMs_student.ipynb`: original training and evaluation notebook
- `app.py`: Flask backend for loading the base model, applying the LoRA adapter, and serving inference APIs
- `run_server.py`: local Web server entrypoint
- `templates/index.html`: Web page structure
- `static/app.js`: frontend API calls and UI interactions
- `static/styles.css`: frontend styling
- `requirements.txt`: Python dependencies for the Web demo
- `grpo_output/`: saved metrics, evaluation responses, training statistics, and LoRA adapter
- `grpo_output/grpo_saved_lora/`: trained LoRA adapter used by the demo
- `demo_materials/`: Demo documentation, technical path, sample questions, privacy notes, and asset checker
- `GRPO_LoRA_数学推理Web项目提议.docx`: concise project proposal document
- `build_project_proposal_docx.py`: script used to generate the proposal document

## Requirements

For training or reproducing the notebook:

- Python environment with PyTorch, Transformers, TRL, PEFT, and related ML dependencies
- Access to Qwen2-1.5B-Instruct
- Access to GSM8K-style math reasoning data
- GPU resources are recommended for LoRA and GRPO training

For running the Web demo:

- Python 3
- Dependencies in `requirements.txt`
- Local base model directory `Qwen2-1.5B-Instruct/`
- LoRA adapter directory `grpo_output/grpo_saved_lora/`
- CUDA GPU is recommended for faster inference, but CPU inference can run slowly for small demos

Large base model files are intentionally not included in the GitHub repository. Place the downloaded base model under:

```text
Qwen2-1.5B-Instruct/
```

or specify a custom path with `MODEL_PATH`.

## Run the Web Demo

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the server:

```bash
python run_server.py
```

Open:

```text
http://127.0.0.1:7861
```

Optional custom paths:

```bash
MODEL_PATH=/path/to/Qwen2-1.5B-Instruct LORA_DIR=/path/to/grpo_saved_lora PORT=7861 python run_server.py
```

## Demo Materials

The `demo_materials/` folder is prepared for project submission:

- `DEMO_README.md`: Demo goal, structure, running steps, and recommended presentation flow
- `TECHNICAL_PATH.md`: architecture, model loading path, prompt format, frontend/backend design, and extension plan
- `DATA_AND_PRIVACY.md`: data sources, privacy handling, excluded files, and verification method
- `sample_questions.json`: sample math questions for demonstration
- `check_demo_assets.py`: script for checking whether required Demo files are present

Run the asset checker:

```bash
python demo_materials/check_demo_assets.py
```

## Reproduce Notebook Workflow

1. Open `P01_Enhancing_Reasoning_Capability_in_LLMs_student.ipynb`.
2. Prepare the required Python and GPU environment.
3. Make sure the base model and dataset are available.
4. Run the notebook from top to bottom.

## Packaging Notes

The submission package should include code, LoRA adapter, evaluation artifacts, proposal document, and Demo documentation. It should exclude:

- `Qwen2-1.5B-Instruct/`
- `Qwen.tar` or other downloaded model archives
- `__pycache__/`
- server logs
- local temporary folders

## Notes

- The project focuses on reasoning-format compliance and answer accuracy.
- Training and evaluation outputs are stored under `grpo_output/`.
- The Web demo is a prototype for showing feasibility and project value, not a production deployment.
