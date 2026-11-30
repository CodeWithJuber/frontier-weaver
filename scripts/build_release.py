#!/usr/bin/env python3
"""Build deterministic Frontier Weaver release assets using only the standard library."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "universal-frontier-research"
BUILDER = SKILL / "scripts" / "build_universal.py"
PROJECT = "frontier-weaver"
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$")


class ReleaseError(Exception):
    """A release source, build, or output error."""


def archive_bytes(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buffer.getvalue()


def canonical_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    paths = [SKILL / "SKILL.md", SKILL / "LICENSE.txt"]
    for directory in ("references", "scripts", "assets"):
        paths.extend(path for path in (SKILL / directory).rglob("*") if path.is_file())
    for path in sorted(paths, key=lambda item: item.as_posix()):
        if "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            continue
        if path.is_symlink():
            raise ReleaseError(f"Refusing symlinked canonical file: {path}")
        relative = path.relative_to(SKILL).as_posix()
        files[f"{SKILL.name}/{relative}"] = path.read_bytes()
    return files


def repository_files(output: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    excluded = {".git", "dist", "release", "__pycache__", ".pytest_cache"}
    for path in sorted(REPO.rglob("*"), key=lambda item: item.as_posix()):
        if not path.is_file():
            continue
        relative = path.relative_to(REPO)
        if any(part in excluded for part in relative.parts) or path.suffix in {".pyc", ".pyo"}:
            continue
        if path.is_symlink():
            raise ReleaseError(f"Refusing symlinked repository file: {relative}")
        if output == path or output in path.parents:
            continue
        files[f"{PROJECT}/{relative.as_posix()}"] = path.read_bytes()
    return files


def release_notes(version: str, asset_names: list[str]) -> str:
    changelog = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    pattern = re.compile(
        rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(changelog)
    if not match:
        raise ReleaseError(f"CHANGELOG.md has no section for [{version}]")
    assets = "\n".join(f"- `{name}`" for name in [*asset_names, "SHA256SUMS.txt"])
    return f"""# Frontier Weaver v{version}

{match.group(1).strip()}

## Release assets

{assets}

## Verification

CI runs the complete standard-library test suite, source validation, deterministic distribution build, byte verification, and release packaging before publication. Verify downloaded assets against `SHA256SUMS.txt`.

Compatibility labels describe specifications, official documentation, or prompt fallbacks. They do not certify unlaunched third-party client runtimes.
"""


def write_plan(output: Path, plan: dict[str, bytes], force: bool) -> None:
    output = output.expanduser().resolve()
    conflicts = []
    for relative, content in plan.items():
        path = output / relative
        current = output
        for part in Path(relative).parts:
            current = current / part
            if current.is_symlink():
                raise ReleaseError(f"Refusing symlinked output component: {relative}")
        if path.exists() and (not path.is_file() or path.read_bytes() != content):
            conflicts.append(relative)
    if conflicts and not force:
        raise ReleaseError(
            "Refusing to overwrite differing release files: " + ", ".join(conflicts) +
            ". Use a new output directory or explicitly pass --force."
        )
    for relative, content in plan.items():
        path = output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_file() or path.read_bytes() != content:
            path.write_bytes(content)


def build(version: str, output: Path, force: bool) -> dict[str, bytes]:
    if not SEMVER.fullmatch(version):
        raise ReleaseError(f"Invalid Semantic Version: {version!r}")
    if (REPO / "VERSION").read_text(encoding="utf-8").strip() != version:
        raise ReleaseError("VERSION does not match the requested release version")
    registry = json.loads((SKILL / "assets" / "platforms.json").read_text(encoding="utf-8"))
    if registry.get("version") != version:
        raise ReleaseError("Canonical platforms.json version does not match the release version")

    with tempfile.TemporaryDirectory(prefix="frontier-weaver-release-") as temporary:
        dist = Path(temporary) / "dist"
        base = [sys.executable, str(BUILDER), "--targets", "all", "--output", str(dist)]
        subprocess.run([*base, "--archive"], check=True)
        subprocess.run([*base, "--verify", "--archive"], check=True)
        dist_files = {
            path.relative_to(dist).as_posix(): path.read_bytes()
            for path in dist.rglob("*") if path.is_file()
        }

    skill_name = f"universal-frontier-research-{version}.skill"
    adapters_name = f"{PROJECT}-{version}-adapters.zip"
    source_name = f"{PROJECT}-{version}-opensource.zip"
    source_files = repository_files(output.expanduser().resolve())
    source_files.update({f"{PROJECT}/dist/{name}": content for name, content in dist_files.items()})
    assets = {
        skill_name: archive_bytes(canonical_files()),
        adapters_name: dist_files["universal-frontier-research-dist.zip"],
        source_name: archive_bytes(source_files),
    }
    checksums = "".join(
        f"{hashlib.sha256(content).hexdigest()}  {name}\n" for name, content in sorted(assets.items())
    ).encode("utf-8")
    plan = {f"assets/{name}": content for name, content in assets.items()}
    plan["assets/SHA256SUMS.txt"] = checksums
    plan["RELEASE_NOTES.md"] = release_notes(version, list(assets)).encode("utf-8")
    write_plan(output, plan, force)
    return plan


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default=(REPO / "VERSION").read_text(encoding="utf-8").strip())
    parser.add_argument("--output", type=Path, default=REPO / "release")
    parser.add_argument("--force", action="store_true", help="Overwrite differing generated release files")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        plan = build(args.version, args.output, args.force)
    except (ReleaseError, OSError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    output = args.output.expanduser().resolve()
    print(f"Release package: {output}")
    for path, content in sorted(plan.items()):
        print(f"{hashlib.sha256(content).hexdigest()}  {path}  {len(content)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
