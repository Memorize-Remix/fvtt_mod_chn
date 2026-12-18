#!/usr/bin/env python3
"""Build a dependency-free module archive with source file modification times.

Pass ``--release-tag`` (or ``--version``) when building a GitHub release.  The
manifest is rewritten to the current version and to the ``latest`` download
URLs, so the asset uploaded with a release never points at an old tag.
"""
import argparse
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = f"https://github.com/{os.environ.get('GITHUB_REPOSITORY', 'Memorize-Remix/fvtt_mod_chn')}"
MANIFEST_URL = f"{REPO_URL}/releases/latest/download/module.json"
DOWNLOAD_URL = f"{REPO_URL}/releases/latest/download/mod_chn.zip"


def _version_from_tag(tag: str) -> str:
    return tag[1:] if tag[:1].lower() == "v" else tag


def update_manifest(tag: str, version: str) -> None:
    """Rewrite module.json for a release asset and for the uploaded zip."""
    path = ROOT / "module.json"
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    data["version"] = version
    data["manifest"] = MANIFEST_URL
    data["download"] = DOWNLOAD_URL
    data["changelog"] = f"{REPO_URL}/releases/tag/{tag}"
    compatibility = data.setdefault("compatibility", {})
    compatibility["verified"] = "14"
    path.write_text(json.dumps(data, ensure_ascii=False, indent="\t") + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--release-tag",
        default=os.environ.get("RELEASE_TAG", ""),
        help="GitHub release tag, e.g. 14.2 or v14.2",
    )
    parser.add_argument(
        "--version",
        default=os.environ.get("RELEASE_VERSION", ""),
        help="Module version when no release tag is available",
    )
    args = parser.parse_args()

    tag = args.release_tag.strip()
    version = args.version.strip()
    if tag or version:
        if not tag:
            tag = version
        if not version:
            version = _version_from_tag(tag)
        update_manifest(tag, version)
        print(f"manifest: version {version}, changelog {tag}")

    subprocess.run([sys.executable, str(ROOT / "scripts/merge_cn.py")], cwd=ROOT, check=True)
    manifest = json.loads((ROOT / "module.json").read_text(encoding="utf-8-sig"))
    files = ["module.json", "cn.json", *manifest["esmodules"]]
    with zipfile.ZipFile(ROOT / "mod_chn.zip", "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in files:
            path = (ROOT / name).resolve()
            if not path.is_relative_to(ROOT):
                raise ValueError(f"Module file outside the repository: {name}")
            # Use the actual mtime so extracting a release preserves the file date.
            archive.write(path, arcname=name)
    print(ROOT / "mod_chn.zip")


if __name__ == "__main__":
    main()
