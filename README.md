# llm-reasoning-grpo-lora

End-to-end notebook project for improving the reasoning ability of a small instruct model with parameter-efficient fine-tuning.

## Overview

This repository contains a Jupyter notebook that fine-tunes Qwen2-1.5B-Instruct with LoRA and GRPO, then evaluates the adapted model on GSM8K.

The workflow covered in the notebook is:

1. Load a pretrained instruct model.
2. Attach a LoRA adapter for efficient fine-tuning.
3. Prepare GSM8K into the chat-style format required by GRPO training.
4. Define reward functions that encourage correct and well-formatted Chain-of-Thought responses.
5. Train the model with GRPO.
6. Compare base and LoRA model performance on the evaluation set.

## Main Result

The evaluation artifacts in `grpo_output/` show a clear improvement after fine-tuning:

- Base model mean solve rate: 10.45%
- LoRA model mean solve rate: 67.76%
- LoRA format rate: 100.00%
- Average thinking tokens: 140.6 for LoRA vs 49.0 for base

These results are averaged across 5 evaluation rounds on GSM8K.

## Repository Contents

- `P01_Enhancing_Reasoning_Capability_in_LLMs_student.ipynb`: main notebook
- `grpo_output/`: saved metrics, evaluation responses, and training statistics
- `README.md`: project overview and reproduction notes

## Requirements

The notebook was designed for the EBU6505 Reasoning and Agents environment and expects:

- Python environment from the course setup
- Access to the pre-downloaded Qwen2-1.5B-Instruct model
- Access to the GSM8K dataset
- GPU resources suitable for LoRA and GRPO training

## Reproduce

1. Open `P01_Enhancing_Reasoning_Capability_in_LLMs_student.ipynb`.
2. Make sure the course environment is activated.
3. Select the `reasoning-llms` kernel if you are running in JHub.
4. Run the notebook from top to bottom.

## Notes

- The project focuses on reasoning-format compliance and answer accuracy.
- Training and evaluation outputs are stored under `grpo_output/`.
- Large model files are not included in the repository.