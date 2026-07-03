import html
import zipfile

OUTPUT_PATH = "GRPO_LoRA_数学推理Web项目提议.docx"
TITLE = "项目提议：GRPO-LoRA 数学推理模型 Web 化封装"
SECTIONS = [
    ("一、具体目标", "本项目拟将已完成 GRPO 强化学习与 LoRA 微调的 Qwen2-1.5B-Instruct 数学推理模型，封装为可交互 Web 应用。系统支持用户输入 GSM8K 风格数学题，自动加载本地基座模型与 LoRA 参数，输出分步推理、最终答案、运行状态和训练评估指标，形成可演示、可复现实验原型。"),
    ("二、核心价值", "项目价值在于把 notebook 中的一次性训练结果转化为可使用的推理服务。相比仅保存指标，Web 化部署能直观展示微调收益：LoRA 模型在评估中 solve rate 从约 10.45% 提升至 67.76%，format rate 达到 100%。参考 arXiv:2512.20469 关于可追踪、可复用智能工作流的思想，本项目也强调模型、参数、指标与交互过程的统一封装。"),
    ("三、可行性简析", "关键路径为：整理基座模型与 LoRA adapter，使用 Flask 构建后端推理接口，前端提供题目输入、参数调节和结果展示，并通过历史评估文件展示性能。所需资源包括 Qwen2-1.5B-Instruct、grpo_saved_lora、Python 推理依赖和可选 CUDA GPU。主要风险是本地 CPU 推理较慢、LoRA 与依赖版本不兼容；验证方式为状态接口检查、样例题端到端生成、与保存的 GSM8K 指标对照。"),
]
REFERENCE = "参考：arXiv:2512.20469, Bohrium + SciMaster: Building the Infrastructure and Ecosystem for Agentic Science at Scale."

def paragraph(text, style=None, align=None):
    escaped = html.escape(text)
    style_xml = f'<w:pStyle w:val="{style}"/>' if style else ""
    align_xml = f'<w:jc w:val="{align}"/>' if align else ""
    return f"""
    <w:p>
      <w:pPr>{style_xml}{align_xml}<w:spacing w:line="360" w:lineRule="auto"/></w:pPr>
      <w:r>
        <w:rPr><w:rFonts w:ascii="SimSun" w:eastAsia="宋体" w:hAnsi="SimSun"/><w:sz w:val="22"/></w:rPr>
        <w:t>{escaped}</w:t>
      </w:r>
    </w:p>"""

body_parts = [paragraph(TITLE, style="Title", align="center")]
for heading, body in SECTIONS:
    body_parts.append(paragraph(heading, style="Heading2"))
    body_parts.append(paragraph(body))
body_parts.append(paragraph(REFERENCE))

document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>{''.join(body_parts)}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr></w:body>
</w:document>'''
content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>'''
rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
document_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>'''
styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:sz w:val="32"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:sz w:val="26"/></w:rPr></w:style></w:styles>'''

with zipfile.ZipFile(OUTPUT_PATH, "w", zipfile.ZIP_DEFLATED) as docx:
    docx.writestr("[Content_Types].xml", content_types_xml)
    docx.writestr("_rels/.rels", rels_xml)
    docx.writestr("word/_rels/document.xml.rels", document_rels_xml)
    docx.writestr("word/document.xml", document_xml)
    docx.writestr("word/styles.xml", styles_xml)
print(OUTPUT_PATH)
