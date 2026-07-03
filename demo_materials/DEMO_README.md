# Demo 说明：GRPO-LoRA 数学推理模型 Web 化封装

## 1. Demo 目标

本 Demo 聚焦项目核心思路：将 notebook 中完成的 GRPO + LoRA 微调成果，封装为一个可交互、可复现、可展示的数学推理 Web 原型。用户输入 GSM8K 风格数学题后，系统调用本地 Qwen2-1.5B-Instruct 基座模型和 `grpo_saved_lora` 参数，返回分步推理、最终答案、格式检查结果和运行状态。

Demo 不追求生产级部署，重点证明三件事：

- 微调参数可以从实验产物转化为推理服务。
- 前端交互能直观展示模型推理过程和训练收益。
- 模型、参数、指标、样例和运行路径可以被清晰组织，具备进一步扩展为可追踪智能工作流的基础。

## 2. Demo 材料结构

```text
app.py                         Flask 后端，负责模型加载、LoRA 注入和推理接口
run_server.py                  本地服务启动入口
templates/index.html           Web 页面
static/app.js                  前端交互逻辑
static/styles.css              页面样式
requirements.txt               Python 依赖
grpo_output/grpo_saved_lora/   已训练 LoRA adapter
grpo_output/metrics_*.json     训练后评估指标
demo_materials/                本 Demo 的说明材料
```

基座模型 `Qwen2-1.5B-Instruct/` 因体积较大，不上传到 GitHub；运行时需放在项目根目录，或通过 `MODEL_PATH` 指定。

## 3. 运行方式

```bash
pip install -r requirements.txt
python run_server.py
```

打开：

```text
http://127.0.0.1:7861
```

如果模型目录和 LoRA 参数均存在，页面状态会显示“模型就绪”。如果缺少依赖或模型文件，页面会在运行信息区显示具体原因。

## 4. 推荐演示流程

1. 打开 Web 页面，展示右侧训练指标：Base solve rate 约 10.45%，LoRA solve rate 约 67.76%，format rate 达到 100%。
2. 选择示例题或输入一条新数学题。
3. 点击“生成”，观察模型输出的 `<think>` 推理过程和 `<answer>` 最终答案。
4. 说明 CPU 环境可跑但较慢，CUDA 环境会显著提升推理速度。
5. 展示 `demo_materials/TECHNICAL_PATH.md`，说明后续可接入日志追踪、批量评测和工作流编排。

## 5. 可行性证据

- 已完成 LoRA adapter 加载路径：`Qwen2-1.5B-Instruct + grpo_saved_lora`。
- 已完成端到端 Web 调用链路：前端输入 -> Flask API -> 模型生成 -> 前端展示。
- 已保存评估结果，可对比 Base 与 LoRA 的解题率、格式率和平均推理 token。
- 已提供样例题和本地检查脚本，便于复现实验。

