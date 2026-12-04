#!/usr/bin/env python3
"""打包扩展仓库并输出 sha256/大小，供索引仓库的 submit.py 使用。

版本号优先取 ``--version``，未提供时使用 ``extension.json`` 中的 ``version``。
产物位于 ``dist/<identifier>-<version>.zip``，zip 顶层目录等于 ``identifier``，
可直接作为 GitHub Release 资产上传。

用法：
    python scripts/build_release.py
    python scripts/build_release.py --version 1.2.3
"""
from __future__ import annotations

import argparse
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
EXCLUDED_FILES = {".gitignore", ".gitattributes", ".editorconfig", "README.md", "build.txt"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="打包 SRA 扩展仓库")
    parser.add_argument("--version",
                        help="覆盖 extension.json 中的版本号；默认使用清单内版本")
    return parser.parse_args(argv)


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


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        manifest = json.loads((ROOT / "extension.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"[ERROR] 无法读取 extension.json: {error}")

    identifier = str(manifest.get("identifier", "")).strip()
    manifest_version = str(manifest.get("version", "")).strip()
    version = (args.version or manifest_version).strip()
    if not identifier or not version:
        raise SystemExit("[ERROR] extension.json 缺少 identifier 或 version")

    override = version != manifest_version
    DIST.mkdir(exist_ok=True)
    archive_path = DIST / f"{identifier}-{version}.zip"
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in collect_files():
            relative = path.relative_to(ROOT).as_posix()
            if override and relative == "extension.json":
                # 版本号来自命令行时，同步改写包内清单，保持产物自洽
                content = json.dumps({**manifest, "version": version},
                                     ensure_ascii=False, indent=2) + "\n"
                archive.writestr(f"{identifier}/extension.json", content)
                continue
            archive.write(path, f"{identifier}/{relative}")

    data = archive_path.read_bytes()
    print(f"[OK] {archive_path}")
    print(f"version: {version}" + (f"（覆盖清单中的 {manifest_version}）" if override else ""))
    print(f"size:   {len(data)}")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
