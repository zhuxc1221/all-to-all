<div align="center">

# All to All · 文件格式转换

**一个可在多种 AI 助手中使用的文件转换技能，按用途转换文件，并检查转换后保留了什么。**

[English](README.md) · [MIT](LICENSE) · [安装](#安装) · [哪些可以转](#哪些可以转) · [哪些无法实现](#哪些无法实现) · [隐私](#隐私)

<img src="assets/workflow-zh.svg" width="100%" alt="检查源文件，转换副本，重新打开成品并核对内容。">

</div>

---

把文件或路径交给助手，告诉它成品要用在哪里。同一份 PDF，如果用来投影，每页转成一张幻灯片图片就够了。如果还要修改标题和图表，就需要重建可编辑对象。用途决定了该选哪条转换路线，也决定了交付前要检查什么。

## 运行条件

- 通过助手转换时，助手需支持 [Agent Skills](https://agentskills.io/specification)，能读取源文件并调用转换工具。只转 CSV、TSV 和扁平 JSON 时，也可以[直接运行 Python 脚本](#单独使用表格脚本)。
- 内置表格脚本使用 Python 3.7 或更高版本，无第三方 Python 依赖。其他路线按需准备工具，例如用 LibreOffice 导出办公文档，用 FFmpeg 处理音视频。

## 安装

下载并解压仓库，或用 Git 克隆后进入仓库目录：

```sh
git clone https://github.com/zhuxc1221/all-to-all.git
cd all-to-all
```

按你使用的工具选**一条**命令。安装器只在本机复制文件，遇到已有安装会退出并保留原件。Windows 可将 `python3` 换成 `py -3`。

| 工具 | 安装到个人目录 | 调用示例 |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `python3 scripts/install_skill.py claude` | `/all-to-all 把 input.csv 转成 output.json` |
| [VS Code 中的 GitHub Copilot](https://code.visualstudio.com/docs/agent-customization/agent-skills) | `python3 scripts/install_skill.py copilot` | 在智能体聊天中要求“用 all-to-all 转换工作区里的 input.csv”。 |
| [Codex](https://developers.openai.com/codex/skills) | `python3 scripts/install_skill.py codex` | `$all-to-all 把 input.csv 转成 output.json` |

只想在某个项目中使用，可在安装命令后加 `--project 项目路径`。上述三个工具的项目技能目录分别是 `.claude/skills`、`.github/skills`、`.agents/skills`。已经在 Codex 中装过且能用，可以直接保留，不必重复安装。

其他兼容工具也可以按各自文档手动放置 `all-to-all/` 文件夹，其中保留 [SKILL.md](SKILL.md)、[LICENSE](LICENSE)、`scripts/table_convert.py` 和 `references/routes.md`。可选的 `agents/openai.yaml` 只用于 Codex 界面展示。纯聊天环境若无法读取文件、执行工具，只能说明转换步骤。

> 把 input.csv 转成 JSON。账户编号保留为字符串，并检查 00123 开头的两个零是否保留。

## 工作流程

| 步骤 | 检查什么 |
| --- | --- |
| 检查源文件 | 确认实际格式，以及要保留的工作表、音轨、可编辑文字等内容。 |
| 转换副本 | 选择本机能读取源文件、写出目标格式的工具，将结果写到独立路径，保留原件。 |
| 核对成品 | 重新打开输出，按用途比较单元格值、页面版式或音频时长，说明具体损失。 |

## 哪些可以转

**已实测**表示用表中注明的样本转换并核对过。**依赖工具**表示有可行路线，能否达到要求还需看本机工具和实际文件。

| 从 → 到 | 验证状态 | 条件与结果 |
| --- | --- | --- |
| CSV ↔ TSV、CSV ↔ JSON、TSV ↔ JSON | 已实测 · 内置脚本 | 六个方向都已测试。适合列名非空且唯一、每条记录字段相同的字符串表格。覆盖前导零、中文、空字符串、引号和单元格内换行。 |
| DOCX → PDF | 已实测 · LibreOffice | 已核对一页文字文档的页数与文字。复杂文档仍需检查字体替换和分页。 |
| WAV → MP3 | 已实测 · FFmpeg | 一秒合成音频已成功编码并解码，已核对编码格式和时长。 |
| PPTX 或 XLSX → PDF | 依赖工具 | 用 Office 或 LibreOffice 导出，检查幻灯片字体、工作表打印区域和分页。 |
| PDF → TXT、DOCX、XLSX 或 PPTX | 依赖工具 | 文本 PDF 可抽取文字，扫描页需要 OCR。表格和可编辑幻灯片需要重建，只需保留外观时可逐页转图。 |
| Markdown → HTML、DOCX 或 EPUB · HTML 或 DOCX → Markdown | 依赖工具 | 可用 Pandoc 转换文档结构。需带齐引用的图片，并复查复杂版式。 |
| XLSX ↔ CSV | 依赖工具 | 导出时选择工作表和公式取值方式，导入时指定列类型，避免编号丢失前导零。 |
| PNG ↔ JPEG · SVG → PNG | 依赖工具 | 导出 JPEG 时要为透明区域选底色。SVG 转 PNG 时要确定像素尺寸。 |
| MP4、MKV 或 MOV → MP3 · MKV → MP4 | 依赖工具 | 提取音频需要源文件有音轨。更换容器时，不兼容的流还需重新编码。 |
| ZIP ↔ TAR | 依赖工具 | 核对成员路径和内容。权限、链接和时间戳可能变化。 |

## 哪些无法实现

| 想要的结果 | 源文件能提供什么 |
| --- | --- |
| MP3 → 压缩前的无损 WAV | 可以解码为 WAV 用于剪辑。MP3 压缩时舍弃的声音细节无法恢复。 |
| 单层 JPEG → 原 PSD 图层或原始透明度 | 可以生成单层文件，也可以重新估算蒙版。原图层和透明通道已经丢失。 |
| 照片 → 原设计的 SVG 路径或尺寸准确的三维 CAD | 可以描摹可见轮廓。原始曲线、被遮挡的结构和真实尺寸需要其他资料。 |
| 只有数值的 CSV → 原 Excel 工作簿 | 可以新建工作表。原来的公式、其他工作表和样式没有记录在 CSV 中。 |
| 扫描 PDF → 原来可编辑的 Word 或 PPT | 可以用 OCR 识别部分文字。扫描页没有保存原始样式、幻灯片对象或动画。 |
| 无音轨视频 → 原声 · 烧录字幕 → 原字幕文件 | 无音轨就没有原声可提取。烧录字幕可以通过 OCR 估计文字与时间，无法还原原字幕文件。 |
| 含嵌套结构或非字符串值的 JSON → 用内置脚本直接导出 CSV | 脚本会拒绝嵌套对象、数字、布尔值和 null。需先约定映射规则，或换用能保留类型的格式。 |

遇到表中没有的组合，技能会先检查是否有对应的读取器和写入器。缺少软件、文件损坏或缺少解密密码，都可能让原本可行的转换暂时无法执行。更多判断方法见[转换参考](references/routes.md)。

## 单独使用表格脚本

在仓库根目录运行：

```sh
python3 scripts/table_convert.py input.csv output.json
python3 scripts/table_convert.py input.tsv output.csv --input-encoding gb18030
python3 -m unittest discover -s tests -v
```

输入默认按 UTF-8 读取，接受 BOM，输出为 UTF-8。脚本会将整张表读入内存，适合中小型表格。交付前会回读结果，目标文件已存在时会退出并保留原文件。

## 隐私

表格脚本在本机运行，不发起网络请求。缺少工具时，技能不会自行把文件上传到在线转换服务。交给助手的文件和工具输出受对应服务的数据设置约束。

## 许可证

[MIT](LICENSE)。
