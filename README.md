<div align="center">

# All to All

**A Codex skill for converting files and checking what survives the conversion.**

[简体中文](README-zh.md) · [Set up](#set-up) · [Conversion guide](#conversion-guide) · [Limits](#conversion-limits) · [Privacy](#privacy)

<img src="assets/workflow.svg" width="100%" alt="Inspect the source, convert a copy, then reopen the output and check what matters.">

</div>

---

Attach a file and tell Codex what you need to do with the result. A PDF for a presentation can become one slide image per page. A deck you plan to edit needs text boxes and graphics rebuilt. The skill uses that distinction to choose a tool and decide what to verify.

## Requirements

- Codex with access to the files and local conversion tools.
- The bundled table converter needs Python 3.7 or later and uses only the standard library. Other routes need a suitable tool, such as LibreOffice for office documents or FFmpeg for audio and video. Install only what your task needs.

## Set up

The repository root contains [SKILL.md](SKILL.md). Clone it into your personal skills directory on macOS or Linux:

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
git clone https://github.com/zhuxc1221/all-to-all.git "$skills/all-to-all"
```

On Windows, extract the repository to `%USERPROFILE%\.codex\skills\all-to-all`. If you use `CODEX_HOME`, place it under that directory’s `skills` folder. In either case, `SKILL.md` should sit directly inside `all-to-all`.

Attach a file in Codex and try:

> Use $all-to-all to convert this CSV to JSON. Keep the account IDs as strings and check that 00123 still has both leading zeros.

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

The table script runs locally and makes no network requests. The skill does not upload files to an online converter when a tool is missing. Files attached to a Codex conversation and tool output are still subject to the model host’s data settings.
