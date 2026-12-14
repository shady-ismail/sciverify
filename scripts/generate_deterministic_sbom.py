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
import tempfile
from pathlib import Path

DECLARED_DEPS = [["numpy", ">=1.26.0"], ["z3-solver", ">=4.13.0"]]
REPO_ROOT = Path(__file__).resolve().parent.parent


def _validate_cli_path(raw_path: str | Path, *, label: str = "path") -> Path:
    raw_str = str(raw_path)
    if "\x00" in raw_str:
        raise ValueError(f"Invalid {label}: null byte is not allowed.")
    candidate = Path(raw_str)
    if ".." in candidate.parts:
        raise ValueError(f"Invalid {label}: parent traversal '..' is not allowed.")
    resolved = candidate.resolve(strict=False)
    cwd_base = Path.cwd().resolve()
    repo_base = REPO_ROOT.resolve()
    tmp_base = Path(tempfile.gettempdir()).resolve()
    sys_tmp_base = Path("/tmp").resolve()
    if not (
        resolved.is_relative_to(cwd_base)
        or resolved.is_relative_to(repo_base)
        or resolved.is_relative_to(tmp_base)
        or resolved.is_relative_to(sys_tmp_base)
    ):
        raise ValueError(
            f"Invalid {label}: {resolved} must be within the working directory, repository, or temp directory."
        )
    return resolved


def _validate_version(raw_version: str) -> str:
    if not raw_version or "\x00" in raw_version or "/" in raw_version or "\\" in raw_version or ".." in raw_version:
        raise ValueError(f"Invalid version string: {raw_version!r}")
    return raw_version


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_sbom(dist_dir: Path, version: str, epoch: int) -> dict:
    dist_dir = _validate_cli_path(dist_dir, label="dist_dir")
    version = _validate_version(version)
    ts = dt.datetime.fromtimestamp(epoch, tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    artifacts = sorted(
        p for p in dist_dir.iterdir()
        if p.is_file()
        and p.resolve().is_relative_to(dist_dir)
        and (p.name.endswith(".whl") or p.name.endswith(".tar.gz") or p.name.endswith(".tgz"))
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
    try:
        dist_dir = _validate_cli_path(argv[1], label="dist_dir")
        version = _validate_version(argv[2])
        out_path = _validate_cli_path(argv[3], label="out_json")
    except ValueError as exc:
        sys.stderr.write(f"{exc}\n")
        return 2
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH", "0"))
    if epoch <= 0:
        sys.stderr.write("SOURCE_DATE_EPOCH must be set to a positive integer commit timestamp.\n")
        return 2
    sbom = build_sbom(dist_dir, version, epoch)
    out_path.write_text(json.dumps(sbom, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
