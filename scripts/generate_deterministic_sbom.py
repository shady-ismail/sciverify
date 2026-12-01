# SPDX-FileCopyrightText: 2026 Shady Ismail
#
# SPDX-License-Identifier: MIT
"""Deterministic CycloneDX 1.5 SBOM generator bound to built artifact SHA-256 digests."""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.metadata as importlib_metadata
import json
import os
import sys
from pathlib import Path

DECLARED_DEPS = [["numpy", ">=1.26.0"], ["z3-solver", ">=4.13.0"]]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_sbom(dist_dir: Path, version: str, epoch: int) -> dict:
    ts = dt.datetime.fromtimestamp(epoch, tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    artifacts = sorted(
        p for p in dist_dir.iterdir()
        if p.is_file() and (p.name.endswith(".whl") or p.name.endswith(".tar.gz") or p.name.endswith(".tgz"))
    )
    if not artifacts:
        raise RuntimeError(f"No built distribution artifacts found in {dist_dir}")

    components = []
    for art in artifacts:
        digest = sha256_file(art)
        components.append({
            "type": "file",
            "bom-ref": f"artifact:{art.name}",
            "name": art.name,
            "version": version,
            "hashes": [{"alg": "SHA-256", "content": digest}],
            "licenses": [{"license": {"id": "MIT"}}],
        })

    for dep_name, dep_spec in sorted(DECLARED_DEPS):
        try:
            resolved = importlib_metadata.version(dep_name)
        except importlib_metadata.PackageNotFoundError:
            resolved = "unresolved"
        comp = {
            "type": "library",
            "bom-ref": f"dep:{dep_name}@{resolved}",
            "name": dep_name,
            "version": resolved,
            "properties": [{"name": "declared_requirement", "value": dep_spec}],
        }
        components.append(comp)

    serial_seed = hashlib.sha256(
        json.dumps(
            {"pkg": "sciverify", "version": version, "epoch": epoch, "files": [c["hashes"][0]["content"] for c in components if "hashes" in c]},
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()
    uuid_det = f"{serial_seed[0:8]}-{serial_seed[8:12]}-5{serial_seed[13:16]}-8{serial_seed[17:20]}-{serial_seed[20:32]}"

    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{uuid_det}",
        "version": 1,
        "metadata": {
            "timestamp": ts,
            "component": {
                "type": "application",
                "bom-ref": "root:sciverify",
                "name": "sciverify",
                "version": version,
                "licenses": [{"license": {"id": "MIT"}}],
                "externalReferences": [{"type": "vcs", "url": "https://github.com/shady-ismail/sciverify"}],
            },
        },
        "components": components,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        sys.stderr.write("Usage: generate_deterministic_sbom.py <dist_dir> <version> <out_json>\n")
        return 2
    dist_dir = Path(argv[1])
    version = argv[2]
    out_path = Path(argv[3])
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH", "0"))
    if epoch <= 0:
        sys.stderr.write("SOURCE_DATE_EPOCH must be set to a positive integer commit timestamp.\n")
        return 2
    sbom = build_sbom(dist_dir, version, epoch)
    out_path.write_text(json.dumps(sbom, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
