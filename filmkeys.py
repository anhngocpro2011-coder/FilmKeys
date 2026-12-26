"""Offline continuity checks and lossless reference packs."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile


def pack(manifest, output):
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    keys = data["keys"]
    if not isinstance(keys, list) or not 1 <= len(keys) <= 10:
        raise ValueError("Provide 1 to 10 images in upload order")
    if len(set(k.casefold() for k in keys)) != len(keys):
        raise ValueError("Duplicate image name")
    refs = set(re.findall(r"@IMAGE_\d+", data["prompt"]))
    if refs != {f"@IMAGE_{i}" for i in range(1, len(keys)+1)}:
        raise ValueError("Prompt references must match the image list exactly")
    state = data["locks"].copy()
    for shot in data["shots"]:
        state.update(shot.get("changes", {}))
        for field, expected in state.items():
            if shot["observed"].get(field) != expected:
                raise ValueError(f'{shot["id"]} / {field} expected {expected}')
    entries = []
    mapping = []
    for i, name in enumerate(keys, 1):
        path = manifest.parent / name
        if (re.search(r'[\\/:\x00-\x1f]', name) or
                path.resolve().parent != manifest.resolve().parent or
                path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}):
            raise ValueError(f"Invalid local image name {name!r}")
        raw = path.read_bytes()
        if not (raw.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff"))
                or (raw[:4] == b"RIFF" and raw[8:12] == b"WEBP")):
            raise ValueError(f"Unknown image signature {name}")
        target = f"{i:02}_IMAGE_{i:02}__{name}"
        entries.append((target, raw))
        mapping.append(f"@IMAGE_{i} = {target}")
    with ZipFile(output, "x") as archive:
        for name, raw in entries:
            archive.writestr(name, raw)
        archive.writestr("MAPPING.txt", "\n".join(mapping) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    try:
        pack(args.manifest, args.output)
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        cli.error(str(error))
