#!/usr/bin/env python3
"""Sync the portable mentor and build or check its four public ZIPs."""

import argparse
import io
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAME = "study-guide-mentor"
SOURCE = ROOT / ".agents" / "skills" / NAME
PLUGIN = ROOT / "plugins" / NAME
RUNTIME = PLUGIN / "skills" / NAME
DIST = ROOT / "dist"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def regular_file(path):
    require(path.resolve() == path and path.is_file(),
            f"Expected a regular file without symlinks: {path}")
    return path.read_bytes()


def source_files():
    files = {"SKILL.md": regular_file(SOURCE / "SKILL.md")}
    for folder in ("references", "examples"):
        directory = SOURCE / folder
        require(directory.resolve() == directory and directory.is_dir(),
                f"Invalid source directory: {directory}")
        pages = sorted(p for p in directory.iterdir()
                       if not p.name.startswith(".") and p.name.endswith(".md"))
        require(pages, f"No Markdown pages in {directory}")
        for page in pages:
            require("\\" not in page.name, f"Invalid filename: {page.name}")
            files[f"{folder}/{page.name}"] = regular_file(page)
    return files


def archive(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as bundle:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            entry.compress_type = zipfile.ZIP_STORED
            bundle.writestr(entry, data)
    return buffer.getvalue()


def packages(files):
    payload = {f"skills/{NAME}/{name}": data for name, data in files.items()}
    outputs = {"gemini": archive(files)}
    versions = set()
    for platform in ("codex", "claude", "antigravity"):
        manifest = f".{platform}-plugin/plugin.json"
        raw = regular_file(PLUGIN / manifest)
        metadata = json.loads(raw)
        require(metadata.get("name") == NAME, f"Wrong name in {manifest}")
        versions.add(metadata["version"])
        if platform == "codex":
            interface = metadata.get("interface")
            require(isinstance(interface, dict) and interface.get("capabilities") == ["Read"],
                    f'{manifest} must set interface.capabilities to ["Read"]')
            outputs["chatgpt"] = archive({
                manifest: raw,
                "README.md": regular_file(PLUGIN / "README.md"),
                **payload,
            })
        else:
            outputs[platform] = archive({manifest: raw, **payload})
    require(len(versions) == 1, "Plugin manifest versions disagree")
    return {DIST / f"{NAME}-{key}.zip": data for key, data in outputs.items()}


def check_runtime(files):
    require(RUNTIME.is_dir(), f"Missing generated runtime: {RUNTIME}")
    actual = set()
    for path in RUNTIME.rglob("*"):
        name = path.relative_to(RUNTIME).as_posix()
        require(not path.is_symlink(), f"Symlink in runtime: {name}")
        if path.is_dir():
            require(name in ("references", "examples"),
                    f"Unexpected runtime directory: {name}")
            continue
        require(name in files, f"Unexpected runtime file: {name}")
        require(regular_file(path) == files[name], f"Runtime differs: {name}")
        actual.add(name)
    require(actual == files.keys(), f"Missing files: {sorted(files.keys() - actual)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("sync", "check"))
    args = parser.parse_args()

    for path in (SOURCE, PLUGIN, RUNTIME, DIST):
        require(path.resolve() == path, f"Symlink in package path: {path}")

    files = source_files()
    outputs = packages(files)

    if args.command == "sync":
        # Only this generated skill subtree is replaced.
        if RUNTIME.exists():
            shutil.rmtree(RUNTIME)
        for name, data in sorted(files.items()):
            target = RUNTIME / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

        DIST.mkdir(parents=True, exist_ok=True)
        for path, data in outputs.items():
            require(not path.is_symlink(), f"Symlink output: {path}")
            if path.exists():
                require(path.is_file(), f"Invalid output: {path}")
                path.unlink()
            path.write_bytes(data)

    check_runtime(files)
    for path, data in outputs.items():
        require(regular_file(path) == data, f"Archive differs: {path}")
        print(f"OK  {path.relative_to(ROOT)}")
    print(f"OK  {len(files)} portable skill files match the source")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"package-mentor: {error}")
