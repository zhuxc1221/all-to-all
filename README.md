<div align="center">

# All to All

**A portable Agent Skill for converting files and checking what survives the conversion.**

[简体中文](README-zh.md) · [MIT](LICENSE) · [Set up](#set-up) · [Conversion guide](#conversion-guide) · [Limits](#conversion-limits) · [Privacy](#privacy)

<img src="assets/workflow.svg" width="100%" alt="Inspect the source, convert a copy, then reopen the output and check what matters.">

</div>

---

Give your assistant a file or path and tell it what you need to do with the result. A PDF for a presentation can become one slide image per page. A deck you plan to edit needs text boxes and graphics rebuilt. The skill uses that distinction to choose a tool and decide what to verify.

## Requirements

- For assistant-driven conversion, use an [Agent Skills](https://agentskills.io/specification) host with access to the source files and local conversion tools. For CSV, TSV, and flat JSON, you can also [run the Python script directly](#run-the-table-converter).
- The bundled table converter needs Python 3.7 or later and uses only the standard library. Other routes need a suitable tool, such as LibreOffice for office documents or FFmpeg for audio and video. Install only what your task needs.

## Set up

Download and extract the repository, or clone it and enter its directory:

```sh
git clone https://github.com/zhuxc1221/all-to-all.git
cd all-to-all
```

Run **one** command for the host you use. The installer copies the skill files locally and leaves an existing installation untouched. On Windows you can use `py -3` in place of `python3`.

| Host | Personal install command | Try it |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `python3 scripts/install_skill.py claude` | `/all-to-all Convert input.csv to output.json` |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/agent-customization/agent-skills) | `python3 scripts/install_skill.py copilot` | In agent chat, ask it to use all-to-all to convert a workspace file. |
| [Codex](https://developers.openai.com/codex/skills) | `python3 scripts/install_skill.py codex` | `$all-to-all Convert input.csv to output.json` |

To install for one project, append `--project PATH` to the install command. The project directories are `.claude/skills`, `.github/skills`, and `.agents/skills`, respectively. If you already have a working Codex installation, keep it and skip installing a duplicate.

Other compatible hosts can load the same `all-to-all/` folder from their documented skills directory. Keep [SKILL.md](SKILL.md), [LICENSE](LICENSE), `scripts/table_convert.py`, and `references/routes.md` together. The optional `agents/openai.yaml` is only UI metadata for Codex. A text-only assistant without file or tool access can explain a conversion but cannot produce the output itself.

> Convert input.csv to JSON. Keep the account IDs as strings and check that 00123 still has both leading zeros.

## Workflow

| Stage | What the skill does |
| --- | --- |
| Inspect | Identify the source format and the parts the user needs, such as a worksheet, audio track, or editable text. |
| Convert | Choose a reader and writer available locally. Write to a separate path and keep the source. |
| Verify | Reopen the result. Compare what matters for the task, such as cell values, page layout, or audio duration. Report any losses. |

<a id="哪些可以转"></a>

## Conversion guide

**Tested** means the named sample was converted and checked. **Tool-dependent** routes need a compatible local tool and a check with your file.

| From → to | Status | What to expect |
| --- | --- | --- |
| CSV ↔ TSV, CSV ↔ JSON, TSV ↔ JSON | Tested · bundled script | All six directions. Flat string records with unique, nonempty headers. Tests cover leading zeros, Chinese text, empty strings, quotes, and embedded line breaks. |
| DOCX → PDF | Tested · LibreOffice | Page count and extracted text checked on a one-page document. Check fonts and pagination on more complex documents. |
| WAV → MP3 | Tested · FFmpeg | A one-second tone was encoded and decoded. Codec and duration were checked. |
| PPTX or XLSX → PDF | Tool-dependent | Export with an office suite. Check slide fonts, print areas, and page breaks. |
| PDF → TXT, DOCX, XLSX, or PPTX | Tool-dependent | Extract an existing text layer or use OCR on scans. Tables and editable slides need reconstruction. Image-only slides preserve appearance. |
| Markdown → HTML, DOCX, or EPUB · HTML or DOCX → Markdown | Tool-dependent | A tool such as Pandoc can convert the document structure. Include linked images and review complex layouts. |
| XLSX ↔ CSV | Tool-dependent | Select a worksheet and decide how to export formulas. Set column types on import so IDs keep their leading zeros. |
| PNG ↔ JPEG · SVG → PNG | Tool-dependent | Choose a background for transparent pixels when writing JPEG, and a pixel size when rasterizing SVG. |
| MP4, MKV, or MOV → MP3 · MKV → MP4 | Tool-dependent | Audio extraction needs an audio track. A container change may also require re-encoding incompatible streams. |
| ZIP ↔ TAR | Tool-dependent | Check member paths and contents. Permissions, links, and timestamps may change. |

<a id="哪些无法实现"></a>

## Conversion limits

| Requested result | What the source can actually provide |
| --- | --- |
| MP3 → the original lossless WAV | You can decode to WAV for editing. Audio discarded by MP3 compression cannot be recovered. |
| Flattened JPEG → original PSD layers or transparency | You can create a single-layer file or estimate a mask. The original layers and alpha channel are absent. |
| Photo → original SVG paths or dimensionally accurate 3D CAD | You can trace visible outlines. Original curves, hidden geometry, and real dimensions need other source material. |
| Values-only CSV → original XLSX workbook | You can create a worksheet. The original formulas, other sheets, and formatting are missing. |
| Scanned PDF → original editable Word or PowerPoint file | OCR can recover some text. A scan does not record styles, slide objects, or animations. |
| Silent video → original audio · burned-in subtitles → original subtitle file | No audio track can be extracted from a silent file. OCR can estimate caption text and timing from the pixels. |
| Nested or typed JSON → CSV with the bundled script | The script rejects nested objects, numbers, booleans, and nulls. Agree on a mapping or choose a typed format. |

For an unlisted pair, the skill checks whether a reader and writer exist. Missing software, a damaged file, or a required password can block a conversion even when the format pair is feasible. See the [format notes (Chinese)](references/routes.md).

## Run the table converter

From the repository root:

```sh
python3 scripts/table_convert.py input.csv output.json
python3 scripts/table_convert.py input.tsv output.csv --input-encoding gb18030
python3 -m unittest discover -s tests -v
```

Input defaults to UTF-8 and accepts a BOM. Output is UTF-8. The script holds the table in memory, reads the result back before delivery, and refuses to overwrite an existing file.

## Privacy

The table script runs locally and makes no network requests. The skill does not upload files to an online converter when a tool is missing. Files and tool output shared with an assistant are subject to that service’s data settings.

## License

[MIT](LICENSE).
