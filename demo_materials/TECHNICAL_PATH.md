# 关键技术路径

## 1. 整体架构

```text
用户浏览器
  -> static/app.js 发起 /api/generate
  -> Flask 后端 app.py
  -> transformers 加载 Qwen2-1.5B-Instruct
  -> peft 注入 grpo_saved_lora
  -> 生成 <think>...</think><answer>...</answer>
  -> 前端分区展示推理过程、最终答案和格式状态
```

## 2. 核心模块

### 模型加载

`app.py` 中的 `QwenLoraRuntime` 负责检查：

- 基座模型目录是否存在；
- `config.json` 是否存在；
- LoRA 目录是否存在；
- `adapter_model.safetensors` 是否存在；
- `torch / transformers / peft / safetensors` 是否可导入。

检查通过后，后端使用：

```python
AutoTokenizer.from_pretrained(...)
AutoModelForCausalLM.from_pretrained(...)
PeftModel.from_pretrained(base_model, lora_dir)
```

完成模型和 LoRA 的组合加载。

### Prompt 约束

系统提示词要求模型以固定结构输出：

```text
<think>
step-by-step reasoning
</think>
<answer>number</answer>
```

这与训练阶段的奖励函数目标保持一致，便于前端解析和评估。

### 前端呈现

前端分为三块：

- 题目输入和参数设置；
- 思考过程与最终答案；
- 训练指标、样例题和运行状态。

这使 Demo 同时呈现“模型可用性”和“微调收益”。

## 3. 与项目提议的对应关系

- 具体目标：已完成数学推理模型的 Web 化封装。
- 核心价值：把 notebook 实验结果转化为可交互推理服务，展示 LoRA 的实际增益。
- 可行性：已有模型、LoRA、评估指标、前后端代码和样例输入，能形成最小闭环。

## 4. 后续扩展方向

- 增加请求日志与生成结果记录，实现可追踪推理链路。
- 增加批量评测入口，对上传题集自动计算 solve rate 与 format rate。
- 支持多模型对比，如 Base、LoRA、Ollama 千问模型并排展示。
- 接入队列或异步任务，改善 CPU 或低显存环境下的等待体验。

