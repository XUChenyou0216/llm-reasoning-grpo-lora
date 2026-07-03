# 数据与脱敏说明

## 1. 使用的数据和材料

本 Demo 使用以下材料：

- 公开 GSM8K 风格数学题作为示例输入；
- `grpo_output/metrics_*.json` 中的聚合评估指标；
- `grpo_output/responses_lora/` 中的历史评估响应作为示例来源；
- `grpo_output/grpo_saved_lora/` 中的 LoRA adapter 作为核心模型参数。

## 2. 不上传或不展示的内容

为控制体积和降低敏感信息风险，以下内容不作为 Demo 必要上传材料：

- 完整基座模型 `Qwen2-1.5B-Instruct/`，因体积较大，仅本地运行时提供；
- `Qwen.tar`、`Qwen.tar.gz` 等本地传输压缩包；
- 运行日志、缓存文件、`__pycache__`；
- 与项目无关的本地系统目录或临时目录。

## 3. 脱敏处理

Demo 文档只展示聚合指标，不展示个人身份信息、服务器路径中的用户信息或完整训练环境细节。若需要公开展示，应进一步检查：

- metrics 文件名中是否包含学号或个人标识；
- notebook 输出中是否包含用户目录、token、私有路径；
- Web 页面是否暴露本机绝对路径。

当前 Web 的 `/api/status` 主要用于本地 Demo。如部署到公网，建议隐藏绝对路径，只返回“模型已加载 / 未加载”等状态。

## 4. 验证方式

- 运行 `python demo_materials/check_demo_assets.py` 检查必要文件是否齐全；
- 打开 Web 页面检查模型状态；
- 使用 `demo_materials/sample_questions.json` 中的题目做端到端生成测试；
- 对照 `metrics_*.json` 验证 LoRA 相比 Base 的指标提升。

