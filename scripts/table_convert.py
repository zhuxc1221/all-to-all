"""Convert flat UTF-8 string records across CSV, TSV and JSON. Python 3."""
import argparse
import csv
import json
import os
from pathlib import Path
import sys
import tempfile

FORMATS = {".csv", ".tsv", ".json"}


def header(keys):
    if not keys or any(not k.strip() for k in keys) or len(set(keys)) != len(keys):
        raise ValueError("需要非空且不重复的列名")
    return keys


def unique(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("JSON 对象含重复字段")
    return dict(pairs)


def read(path, fmt, encoding):
    with path.open(encoding=encoding, newline="") as f:
        if fmt == ".json":
            rows = json.load(f, object_pairs_hook=unique)
            if not isinstance(rows, list) or not rows or not isinstance(rows[0], dict):
                raise ValueError("需要非空的 JSON 记录数组，才能确定表头")
            keys = header(list(rows[0]))
            data = []
            for i, row in enumerate(rows, 1):
                if (not isinstance(row, dict) or row.keys() != rows[0].keys()
                        or not all(isinstance(v, str) for v in row.values())):
                    raise ValueError(f"记录 {i} 含不同的列或非字符串值，需要指定映射")
                data.append([row[k] for k in keys])
            return keys, data
        reader = csv.reader(f, delimiter="\t" if fmt == ".tsv" else ",", strict=True)
        keys = header(next(reader, []))
        data = []
        for i, row in enumerate(reader, 2):
            if len(row) != len(keys):
                raise ValueError(f"第 {i} 条记录的列数与表头不符")
            data.append(row)
        return keys, data


def convert(src, dst, encoding):
    a, b = src.suffix.lower(), dst.suffix.lower()
    if a not in FORMATS or b not in FORMATS:
        raise ValueError("此脚本支持 .csv、.tsv、.json")
    if os.path.lexists(dst):
        raise FileExistsError(f"目标已存在：{dst}")
    keys, rows = read(src, a, encoding)
    if b == ".json" and not rows:
        raise ValueError("只有表头，导出空 JSON 数组会丢失列名")
    with tempfile.TemporaryDirectory(dir=dst.parent) as d:
        tmp = Path(d) / ("result" + b)
        with tmp.open("w", encoding="utf-8", newline="") as f:
            if b == ".json":
                json.dump([dict(zip(keys, r)) for r in rows], f,
                          ensure_ascii=False, indent=2, allow_nan=False)
                f.write("\n")
            else:
                w = csv.writer(f, delimiter="\t" if b == ".tsv" else ",")
                w.writerow(keys)
                w.writerows(rows)
        if read(tmp, b, "utf-8") != (keys, rows):
            raise ValueError("回读结果与源表不一致")
        # Exclusive creation protects existing files even during concurrent conversions.
        with tmp.open("rb") as source, dst.open("xb") as target:
            import shutil
            try:
                shutil.copyfileobj(source, target)
                target.flush()
            except BaseException:
                target.close()
                dst.unlink()
                raise
    print(f"{dst}（{len(rows)} 行，{len(keys)} 列）")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    p.add_argument("--input-encoding", default="utf-8-sig")
    args = p.parse_args()
    try:
        convert(args.source, args.destination, args.input_encoding)
    except (ValueError, OSError, LookupError, csv.Error) as err:
        sys.exit(str(err))
