#!/usr/bin/env python3
"""打包扩展仓库并输出 sha256/大小，供索引仓库的 submit.py 使用。

用法：
    python scripts/build_release.py

产物位于 ``dist/<identifier>-<version>.zip``，zip 顶层目录等于 ``identifier``，
可直接作为 GitHub Release 资产上传。
"""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

# 仅排除开发用文件，其余目录（如子包、资源）会原样打入扩展包
EXCLUDED_DIRS = {".git", ".github", ".idea", ".vscode", ".venv", "dist",
                 "__pycache__", "scripts", "tests"}
EXCLUDED_FILES = {".gitignore", ".gitattributes", ".editorconfig", "README.md"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def collect_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue
        if relative.name in EXCLUDED_FILES or path.suffix.lower() in EXCLUDED_SUFFIXES:
            continue
        files.append(path)
    return files


def main() -> int:
    try:
        manifest = json.loads((ROOT / "extension.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"[ERROR] 无法读取 extension.json: {error}")

    identifier = str(manifest.get("identifier", "")).strip()
    version = str(manifest.get("version", "")).strip()
    if not identifier or not version:
        raise SystemExit("[ERROR] extension.json 缺少 identifier 或 version")

    DIST.mkdir(exist_ok=True)
    archive_path = DIST / f"{identifier}-{version}.zip"
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in collect_files():
            relative = path.relative_to(ROOT).as_posix()
            archive.write(path, f"{identifier}/{relative}")

    data = archive_path.read_bytes()
    print(f"[OK] {archive_path}")
    print(f"size:   {len(data)}")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
