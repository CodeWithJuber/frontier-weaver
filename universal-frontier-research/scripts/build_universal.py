#!/usr/bin/env python3
"""Build portable distributions of the Universal Frontier Research skill.

Python standard library only. Generated content is deterministic: no wall-clock
 timestamps, random values, network calls, or third-party packages are used.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_NAME = "build-manifest.json"
ARCHIVE_NAME = "universal-frontier-research-dist.zip"
RESEARCH_REFERENCES = (
    "question-discovery",
    "critical-inquiry",
    "scientific-research-agent-prompts",
    "cross-domain",
    "ml-ai",
    "mathematics",
    "bio-med",
    "physics",
    "systems-engineering",
    "quranic-studies",
)
DOMAIN_REFERENCES = {
    "ml-ai": "ml-ai",
    "mathematics": "mathematics",
    "bio-med": "bio-med",
    "physics": "physics",
    "systems-engineering": "systems-engineering",
    "quranic-studies": "quranic-studies",
}
TARGET_KINDS = {
    "skill",
    "agents_md",
    "agent_plugin",
    "openhands_plugin",
    "standalone",
    "aider",
    "scenarios",
}
SUPPORT_LABELS = {"standard", "documented", "fallback"}
SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class BuildError(Exception):
    """A source, configuration, output, or verification error."""


def text_bytes(value: str) -> bytes:
    return value.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def json_text(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BuildError(f"Cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise BuildError(f"Expected a JSON object in {path}")
    return value


def parse_frontmatter(skill_text: str) -> tuple[dict[str, str], str]:
    lines = skill_text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise BuildError("SKILL.md must start with YAML frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise BuildError("SKILL.md frontmatter has no closing ---") from exc
    metadata: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        if ":" not in line or line[:1].isspace():
            raise BuildError(f"Unsupported frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()
    body = "\n".join(lines[end + 1 :]).lstrip("\n") + "\n"
    return metadata, body


def safe_relative(value: str, *, allow_empty: bool = False) -> str:
    if not value and allow_empty:
        return ""
    if not value or "\\" in value or "\x00" in value:
        raise BuildError(f"Unsafe relative path: {value!r}")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise BuildError(f"Unsafe relative path: {value!r}")
    return str(path)


def source_files() -> dict[str, bytes]:
    """Return canonical skill files only; never collect generated output or caches."""
    result: dict[str, bytes] = {}
    fixed = [ROOT / "SKILL.md", ROOT / "LICENSE.txt"]
    for folder in ("references", "scripts", "assets"):
        base = ROOT / folder
        if base.exists():
            fixed.extend(path for path in base.rglob("*") if path.is_file())
    for path in sorted(fixed, key=lambda item: item.as_posix()):
        relative = path.relative_to(ROOT).as_posix()
        if "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            continue
        if path.is_symlink():
            raise BuildError(f"Canonical source must not contain symlinked files: {relative}")
        result[relative] = path.read_bytes()
    return result


def load_registries() -> tuple[dict, dict]:
    return (
        read_json(ROOT / "assets" / "platforms.json"),
        read_json(ROOT / "assets" / "scenarios.json"),
    )


def validate_source(platforms: dict, scenarios: dict) -> dict[str, object]:
    errors: list[str] = []
    skill_path = ROOT / "SKILL.md"
    try:
        skill_text = skill_path.read_text(encoding="utf-8")
        metadata, _ = parse_frontmatter(skill_text)
    except (OSError, BuildError) as exc:
        raise BuildError(str(exc)) from exc

    skill_name = platforms.get("skill_name")
    if not isinstance(skill_name, str) or not SAFE_ID.fullmatch(skill_name):
        errors.append("platforms.json has an invalid skill_name")
        skill_name = ""
    if metadata.get("name") != skill_name or ROOT.name != skill_name:
        errors.append("frontmatter name, registry skill_name, and source directory must match")
    if set(metadata) != {"name", "description"}:
        errors.append("portable SKILL.md frontmatter must contain only name and description")
    description = metadata.get("description", "")
    if not description or len(description) > 1024:
        errors.append("description must contain 1–1024 characters")
    if len(skill_text.splitlines()) > 500:
        errors.append("SKILL.md exceeds 500 lines")
    if not (ROOT / "LICENSE.txt").is_file():
        errors.append("LICENSE.txt is missing")

    for path in sorted((ROOT / "scripts").glob("*.py")):
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, SyntaxError) as exc:
            errors.append(f"Python syntax error in {path.name}: {exc}")

    for source_path in [skill_path, *sorted((ROOT / "references").glob("*.md"))]:
        content = source_path.read_text(encoding="utf-8")
        for match in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", content):
            destination = match.group(1).split("#", 1)[0]
            if not destination or re.match(r"^[a-z]+://", destination):
                continue
            if not (source_path.parent / destination).resolve().is_file():
                errors.append(f"Broken local link in {source_path.name}: {destination}")
        if re.search(r"\$\{(?:CLAUDE|CODEX|GEMINI)[A-Z_]*\}", content):
            errors.append(f"Vendor-specific path variable in portable file: {source_path.name}")

    targets = platforms.get("targets")
    if not isinstance(targets, list) or not targets:
        errors.append("platforms.json targets must be a non-empty list")
        targets = []
    seen_targets: set[str] = set()
    for target in targets:
        if not isinstance(target, dict):
            errors.append("every target must be an object")
            continue
        target_id = target.get("id", "")
        if not isinstance(target_id, str) or not SAFE_ID.fullmatch(target_id):
            errors.append(f"invalid target id: {target_id!r}")
            continue
        if target_id in seen_targets:
            errors.append(f"duplicate target id: {target_id}")
        seen_targets.add(target_id)
        if target.get("kind") not in TARGET_KINDS:
            errors.append(f"{target_id}: invalid kind")
        if target.get("support") not in SUPPORT_LABELS:
            errors.append(f"{target_id}: invalid support label")
        for field in ("title", "path"):
            if not isinstance(target.get(field), str):
                errors.append(f"{target_id}: {field} must be a string")
        if not isinstance(target.get("clients"), list) or not target["clients"]:
            errors.append(f"{target_id}: clients must be a non-empty list")
        docs = target.get("docs")
        if not isinstance(docs, list) or not docs or not all(
            isinstance(url, str) and url.startswith("https://") for url in docs
        ):
            errors.append(f"{target_id}: docs must contain HTTPS source URLs")
        try:
            rendered_path = target.get("path", "").format(skill_name=skill_name)
            safe_relative(rendered_path, allow_empty=True)
        except (BuildError, KeyError, ValueError) as exc:
            errors.append(f"{target_id}: invalid path template: {exc}")

    scenario_items = scenarios.get("scenarios")
    if not isinstance(scenario_items, list) or not scenario_items:
        errors.append("scenarios.json scenarios must be a non-empty list")
        scenario_items = []
    seen_scenarios: set[str] = set()
    coverage: dict[str, set[str]] = {domain: set() for domain in DOMAIN_REFERENCES}
    for scenario in scenario_items:
        if not isinstance(scenario, dict):
            errors.append("every scenario must be an object")
            continue
        scenario_id = scenario.get("id", "")
        if not isinstance(scenario_id, str) or not SAFE_ID.fullmatch(scenario_id):
            errors.append(f"invalid scenario id: {scenario_id!r}")
            continue
        if scenario_id in seen_scenarios:
            errors.append(f"duplicate scenario id: {scenario_id}")
        seen_scenarios.add(scenario_id)
        for field in ("title", "mode", "task", "deliverable"):
            if not isinstance(scenario.get(field), str) or not scenario[field].strip():
                errors.append(f"{scenario_id}: {field} must be non-empty text")
        checks = scenario.get("checks")
        if not isinstance(checks, list) or len(checks) < 2 or not all(
            isinstance(item, str) and item.strip() for item in checks
        ):
            errors.append(f"{scenario_id}: at least two non-empty checks are required")
        playbooks = scenario.get("playbooks")
        if not isinstance(playbooks, list) or not playbooks:
            errors.append(f"{scenario_id}: playbooks must be a non-empty list")
            playbooks = []
        for playbook in playbooks:
            if playbook not in RESEARCH_REFERENCES:
                errors.append(f"{scenario_id}: unknown playbook {playbook!r}")
        domains = scenario.get("domains")
        if not isinstance(domains, list):
            errors.append(f"{scenario_id}: domains must be a list")
            domains = []
        for domain in domains:
            if domain not in DOMAIN_REFERENCES:
                errors.append(f"{scenario_id}: unknown domain {domain!r}")
            else:
                coverage[domain].add(scenario.get("mode", ""))
                if domain not in playbooks:
                    errors.append(f"{scenario_id}: active domain {domain} lacks its playbook")
    for domain, modes in coverage.items():
        missing = {"discovery", "hypothesis", "verification"} - modes
        if missing:
            errors.append(f"{domain}: missing scenario modes {', '.join(sorted(missing))}")

    if errors:
        raise BuildError("Source validation failed:\n- " + "\n- ".join(errors))
    return {
        "skill_name": skill_name,
        "description": description,
        "version": str(platforms.get("version", "0.0.0")),
        "targets": targets,
        "scenarios": scenario_items,
        "metadata": metadata,
    }


def rendered_target_path(target: dict, skill_name: str) -> str:
    return safe_relative(target["path"].format(skill_name=skill_name), allow_empty=True)


def add_target_file(plan: dict[str, bytes], target: dict, relative: str, content: str | bytes) -> None:
    relative = safe_relative(relative)
    path = f"{target['id']}/{relative}"
    if path in plan:
        raise BuildError(f"Generated path collision: {path}")
    plan[path] = content.encode("utf-8") if isinstance(content, str) else content


def add_skill_copy(
    plan: dict[str, bytes], target: dict, skill_name: str, canonical: dict[str, bytes]
) -> None:
    prefix = rendered_target_path(target, skill_name)
    if not prefix:
        raise BuildError(f"{target['id']}: skill target requires a non-empty path")
    for relative, content in canonical.items():
        add_target_file(plan, target, f"{prefix}/{relative}", content)


def render_install(target: dict, skill_name: str) -> str:
    target_path = rendered_target_path(target, skill_name)
    kind = target["kind"]
    if kind in {"skill", "agents_md"}:
        action = (
            f"Copy `{target_path}` into the repository root, preserving that relative path. "
            "Start a new session and use the client's skill listing or explicit invocation to confirm discovery."
        )
        if kind == "agents_md":
            action += " Keep `AGENTS.md` at the same repository root; it is a router, not a replacement for the skill."
    elif kind == "agent_plugin":
        action = "Load this target directory as an Agent Plugins v1 package with a client that explicitly supports that specification."
    elif kind == "openhands_plugin":
        action = "Load this target directory through OpenHands' documented Claude-compatible plugin mechanism. Scripts are resolved relative to the skill file, not through Claude-specific variables."
    elif kind == "standalone":
        action = "Paste `SYSTEM_PROMPT.md` into a system/instructions field or the start of a chat. `CORE_PROMPT.md` is the shorter router; it requires access to the separately supplied playbooks. No native discovery is implied."
    elif kind == "aider":
        action = "Run `aider --read CONVENTIONS.md` from this directory, or use `/read CONVENTIONS.md` inside Aider. The file is self-contained."
    else:
        action = "Choose a scenario from `scenarios/index.md`, replace its placeholders, and use it with any generated skill or standalone prompt."
    docs = "\n".join(f"- {url}" for url in target["docs"])
    return f"""# {target['title']}

- Target ID: `{target['id']}`
- Intended clients: {', '.join(target['clients'])}
- Compatibility basis: **{target['support']}**
- Runtime certification: **not client-tested by this generator**

## Use

{action}

## Limits

This artifact was structurally generated and validated. The builder did not install it into or launch the named client. Tool access, script execution, cloud availability, session persistence, and invocation syntax remain client-controlled. Do not enable automatic script approval merely to run this workflow.

## Primary documentation

{docs}
"""


def remove_build_section(body: str) -> str:
    return re.sub(
        r"\n## Build portable distributions\n.*?(?=\n## |\Z)",
        "\n",
        body,
        flags=re.DOTALL,
    ).strip() + "\n"


def standalone_prompt(canonical: dict[str, bytes], *, full: bool) -> str:
    _, body = parse_frontmatter(canonical["SKILL.md"].decode("utf-8"))
    body = remove_build_section(body)
    if not full:
        return f"""# Universal Frontier Research — core prompt

Use this as instruction text only when the domain playbooks are otherwise available. It does not provide native skill discovery, files, tools, or execution by itself.

{body}"""
    sections = [
        "# Universal Frontier Research — self-contained orchestrator prompt",
        "Paste this document into a system/instructions field or the start of a research conversation. It is a fallback, not a native plugin. References mentioned in the core workflow are appended under matching playbook headings. If file or code tools are unavailable, produce research-state artifacts inline and mark tests `DESIGNED` or `BLOCKED`; never claim file creation or execution.",
        body,
    ]
    for name in RESEARCH_REFERENCES:
        content = canonical[f"references/{name}.md"].decode("utf-8")
        sections.append(f"## Bundled playbook: `{name}`\n\n{content}")
    return "\n\n".join(section.strip() for section in sections) + "\n"


def render_agents_md(skill_name: str) -> str:
    return f"""# Universal Frontier Research router

For unsolved problems, research-question discovery, anomalies, formal conjectures, cross-domain hypotheses, adversarial novelty checks, or primary-source exegesis, read and follow `.agents/skills/{skill_name}/SKILL.md`.

Load only the domain references selected by that skill. Preserve its epistemic labels, execution honesty, persistent research state, kill tests, and final audit. This router is intentionally concise; it does not replace the skill or its playbooks.
"""


def agent_plugin_manifest(skill_name: str, version: str, description: str) -> str:
    return json_text(
        {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            "name": skill_name,
            "version": version,
            "description": description,
            "author": {"name": "Universal Frontier Research contributors"},
            "license": "MIT",
            "keywords": ["research", "open-problems", "hypotheses", "verification"],
        }
    )


def openhands_manifest(skill_name: str, version: str, description: str) -> str:
    return json_text(
        {"name": skill_name, "version": version, "description": description}
    )


def render_scenario(scenario: dict, scenario_registry: dict) -> str:
    playbooks = ", ".join(f"`references/{name}.md`" for name in scenario["playbooks"])
    domains = ", ".join(scenario["domains"]) if scenario["domains"] else "select from the evidence"
    checks = "\n".join(f"- {item}" for item in scenario["checks"])
    placeholders = ", ".join(f"`{{{{{name}}}}}`" for name in scenario_registry["placeholders"])
    if scenario["mode"] == "verification":
        ending = "For one claim, give the decisive evidence, its assumptions, and the remaining boundary. Rank alternatives only when they matter."
    else:
        ending = "End with the boundary diagnosis, ranked hypotheses where applicable, evidence audit, current decision, and one exact next action."
    return f"""# {scenario['title']}

Replace these placeholders before use: {placeholders}. `TOPIC` states the object or question, `CONTEXT` supplies files, prior work, evidence, or constraints, and `BUDGET` states the time/search/test budget.

## Ready-to-use prompt

Use the **universal-frontier-research** workflow. If native skill discovery is unavailable, first supply the self-contained `SYSTEM_PROMPT.md`; do not pretend that file or execution tools exist.

- Scenario mode: **{scenario['mode']}**
- Active domain(s): {domains}
- Required playbooks in a skill-enabled host: {playbooks}
- Topic: **{{{{TOPIC}}}}**
- Context and supplied evidence: {{{{CONTEXT}}}}
- Budget: {{{{BUDGET}}}}

{scenario['task']}

Required adversarial checks:
{checks}

Run the appropriate status-check, boundary-map, hypothesis, and verification phases for this mode. Preserve `[ESTABLISHED]`, `[CONTESTED]`, `[INFERENCE]`, `[NOVEL HYPOTHESIS]`, `[NEGATIVE RESULT]`, and `[UNVERIFIED]` where consequential. Label every test `DESIGNED`, `EXECUTED`, or `BLOCKED`.

## Required deliverable

{scenario['deliverable']}

{ending}
"""


def render_scenario_index(scenario_items: list[dict]) -> str:
    rows = []
    for scenario in sorted(scenario_items, key=lambda item: item["id"]):
        domains = ", ".join(scenario["domains"]) if scenario["domains"] else "general"
        rows.append(
            f"| [{scenario['title']}]({scenario['id']}.md) | {scenario['mode']} | {domains} |"
        )
    return """# Scenario library

These are editable prompt templates, not completed research results. Replace every placeholder. Use them with a native skill, the self-contained standalone prompt, or another agent that accepts instruction text.

| Scenario | Mode | Domain |
| --- | --- | --- |
""" + "\n".join(rows) + "\n"


def render_compatibility(targets: list[dict], verified_on: str) -> str:
    rows = []
    for target in targets:
        path = rendered_target_path(target, "universal-frontier-research") or "prompt files"
        source_links = ", ".join(
            f"[source {index}]({url})" for index, url in enumerate(target["docs"], start=1)
        )
        rows.append(
            f"| `{target['id']}` | {target['title']} | `{path}` | {target['support']} | {source_links} |"
        )
    return f"""# Generated compatibility matrix

Registry verification date: **{verified_on}**. Recheck official documentation before redistributing updated clients.

“Standard” means generated to a published specification; “documented” means an official source documents the loading mechanism or path; “fallback” means prompt text only. **None of these labels means the builder launched or certified the client.** Hosted/cloud surfaces, invocation syntax, scripts, permissions, and persistence can differ.

| Target | Artifact | Relative path | Basis | Primary sources |
| --- | --- | --- | --- | --- |
{chr(10).join(rows)}
"""


def render_building(version: str) -> str:
    return f"""# Build and verify

Version `{version}`. The canonical source is the Agent Skill folder containing `SKILL.md`, `references/`, `scripts/`, `assets/`, and `LICENSE.txt`. Edit that source, not generated copies.

```bash
python3 scripts/build_universal.py --check
python3 scripts/build_universal.py --list-targets
python3 scripts/build_universal.py --targets all --output ./dist --archive
python3 scripts/build_universal.py --targets claude,codex,standalone,scenarios --output ./dist
python3 scripts/build_universal.py --verify --targets all --output ./dist --archive
```

Run commands from the canonical skill directory or provide the full path to the script. Python 3.10+ and the standard library are sufficient. No network access is required.

The builder validates frontmatter, local links, Python syntax, registry entries, domain/scenario coverage, safe paths, and generated collisions. It refuses differing-file overwrites unless `--force` is supplied. Identical files and unrelated user files are preserved. `--verify` compares every planned byte, including the deterministic archive when requested.

`build-manifest.json` contains sorted target IDs and SHA-256/byte counts for generated payloads. The manifest and archive exclude themselves from payload hashing. ZIP members are sorted and use fixed timestamps and permissions, so identical source and target selections produce identical archive bytes.
"""


def build_plan(config: dict[str, object], selected: list[str], registries: tuple[dict, dict]) -> dict[str, bytes]:
    platforms, scenario_registry = registries
    canonical = source_files()
    skill_name = str(config["skill_name"])
    description = str(config["description"])
    version = str(config["version"])
    targets_by_id = {target["id"]: target for target in config["targets"]}
    plan: dict[str, bytes] = {}
    for target_id in selected:
        target = targets_by_id[target_id]
        kind = target["kind"]
        if kind in {"skill", "agents_md", "agent_plugin", "openhands_plugin"}:
            add_skill_copy(plan, target, skill_name, canonical)
        if kind == "agents_md":
            add_target_file(plan, target, "AGENTS.md", render_agents_md(skill_name))
        elif kind == "agent_plugin":
            add_target_file(
                plan, target, "plugin.json", agent_plugin_manifest(skill_name, version, description)
            )
            add_target_file(plan, target, "LICENSE", canonical["LICENSE.txt"])
        elif kind == "openhands_plugin":
            add_target_file(
                plan,
                target,
                ".claude-plugin/plugin.json",
                openhands_manifest(skill_name, version, description),
            )
            add_target_file(plan, target, "LICENSE", canonical["LICENSE.txt"])
        elif kind == "standalone":
            add_target_file(
                plan, target, "SYSTEM_PROMPT.md", standalone_prompt(canonical, full=True)
            )
            add_target_file(
                plan, target, "CORE_PROMPT.md", standalone_prompt(canonical, full=False)
            )
        elif kind == "aider":
            add_target_file(plan, target, "CONVENTIONS.md", standalone_prompt(canonical, full=True))
        elif kind == "scenarios":
            scenario_items = list(config["scenarios"])
            add_target_file(plan, target, "scenarios/index.md", render_scenario_index(scenario_items))
            add_target_file(
                plan,
                target,
                "scenarios/scenarios.json",
                json_text(scenario_registry),
            )
            for scenario in sorted(scenario_items, key=lambda item: item["id"]):
                add_target_file(
                    plan,
                    target,
                    f"scenarios/{scenario['id']}.md",
                    render_scenario(scenario, scenario_registry),
                )
        add_target_file(plan, target, "INSTALL.md", render_install(target, skill_name))

    plan["adapters.json"] = json_text(platforms).encode("utf-8")
    plan["COMPATIBILITY.md"] = text_bytes(
        render_compatibility(list(config["targets"]), str(platforms["verified_on"]))
    )
    plan["BUILDING.md"] = text_bytes(render_building(version))
    collisions = detect_case_collisions(plan)
    if collisions:
        raise BuildError("Case-insensitive output collisions: " + ", ".join(collisions))
    return plan


def detect_case_collisions(plan: dict[str, bytes]) -> list[str]:
    seen: dict[str, str] = {}
    collisions: list[str] = []
    for path in plan:
        folded = path.casefold()
        if folded in seen and seen[folded] != path:
            collisions.extend([seen[folded], path])
        seen[folded] = path
    return sorted(set(collisions))


def make_manifest(config: dict[str, object], selected: list[str], plan: dict[str, bytes]) -> bytes:
    files = [
        {"path": path, "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        for path, content in sorted(plan.items())
    ]
    value = {
        "schema_version": 1,
        "skill": config["skill_name"],
        "version": config["version"],
        "targets": selected,
        "files": files,
        "notes": [
            "Payload hashes exclude this manifest and the optional archive.",
            "Structural generation is not client-runtime certification.",
        ],
    }
    return text_bytes(json_text(value))


def make_archive(plan: dict[str, bytes]) -> bytes:
    import io

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path, content in sorted(plan.items()):
            info = zipfile.ZipInfo(path, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buffer.getvalue()


def complete_plan(
    config: dict[str, object], selected: list[str], registries: tuple[dict, dict], archive: bool
) -> dict[str, bytes]:
    plan = build_plan(config, selected, registries)
    plan[MANIFEST_NAME] = make_manifest(config, selected, plan)
    if archive:
        plan[ARCHIVE_NAME] = make_archive(plan)
    return dict(sorted(plan.items()))


def validate_output_location(output: Path) -> None:
    if output == ROOT or output in ROOT.parents:
        raise BuildError("Output must not replace the canonical skill or one of its ancestors")
    if ROOT in output.parents:
        first = output.relative_to(ROOT).parts[0]
        if first in {"scripts", "references", "assets"}:
            raise BuildError("Output must not be nested inside canonical scripts, references, or assets")
    if output.exists() and not output.is_dir():
        raise BuildError(f"Output exists and is not a directory: {output}")


def reject_symlink_components(output: Path, relative: str) -> None:
    current = output
    for part in PurePosixPath(relative).parts:
        current = current / part
        if current.is_symlink():
            raise BuildError(f"Refusing to follow a symlink in generated output: {relative}")


def write_plan(output: Path, plan: dict[str, bytes], force: bool) -> tuple[int, int, int]:
    output = output.expanduser().resolve()
    validate_output_location(output)
    conflicts: list[str] = []
    for relative, content in plan.items():
        reject_symlink_components(output, relative)
        path = output / relative
        if path.exists() and (not path.is_file() or path.read_bytes() != content):
            conflicts.append(relative)
    if conflicts and not force:
        preview = ", ".join(conflicts[:8])
        remainder = f" and {len(conflicts) - 8} more" if len(conflicts) > 8 else ""
        raise BuildError(
            f"Refusing to overwrite {len(conflicts)} differing file(s): {preview}{remainder}. "
            "Use a new --output directory or explicitly pass --force after reviewing them."
        )
    written = 0
    identical = 0
    replaced = 0
    for relative, content in plan.items():
        path = output / relative
        if path.is_file() and path.read_bytes() == content:
            identical += 1
            continue
        if path.exists():
            replaced += 1
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        written += 1
    return written, identical, replaced


def verify_plan(output: Path, plan: dict[str, bytes]) -> None:
    output = output.expanduser().resolve()
    validate_output_location(output)
    if not output.is_dir():
        raise BuildError(f"Output directory does not exist: {output}")
    errors: list[str] = []
    for relative, expected in plan.items():
        reject_symlink_components(output, relative)
        path = output / relative
        if not path.is_file():
            errors.append(f"missing: {relative}")
        elif path.read_bytes() != expected:
            errors.append(f"content differs: {relative}")
    archive_path = output / ARCHIVE_NAME
    if ARCHIVE_NAME in plan and archive_path.is_file():
        try:
            with zipfile.ZipFile(archive_path) as archive:
                corrupt = archive.testzip()
                if corrupt:
                    errors.append(f"corrupt archive member: {corrupt}")
                names = archive.namelist()
                if names != sorted(names):
                    errors.append("archive members are not sorted")
                for info in archive.infolist():
                    if info.date_time != (1980, 1, 1, 0, 0, 0):
                        errors.append(f"non-deterministic archive timestamp: {info.filename}")
                        break
        except zipfile.BadZipFile as exc:
            errors.append(f"invalid archive: {exc}")
    if errors:
        raise BuildError("Output verification failed:\n- " + "\n- ".join(errors[:50]))


def select_targets(config: dict[str, object], expression: str) -> list[str]:
    targets = list(config["targets"])
    available = [target["id"] for target in targets]
    if expression == "all":
        return available
    requested = {part.strip() for part in expression.split(",") if part.strip()}
    unknown = sorted(requested - set(available))
    if not requested or unknown:
        raise BuildError(
            f"Unknown or empty target selection: {expression!r}. Available: {', '.join(available)}"
        )
    return [target_id for target_id in available if target_id in requested]


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate validated, deterministic Agent Skill, plugin, prompt, and scenario distributions."
    )
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--check", action="store_true", help="Validate source and generated plan without writing")
    actions.add_argument("--list-targets", action="store_true", help="List registered targets and their paths")
    actions.add_argument("--verify", action="store_true", help="Byte-verify an existing output against a fresh plan")
    parser.add_argument(
        "--targets",
        default="all",
        help="Comma-separated target IDs or 'all' (default: all)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path.cwd() / "universal-frontier-research-dist",
        help="Output directory (default: ./universal-frontier-research-dist)",
    )
    parser.add_argument("--archive", action="store_true", help="Create or verify a reproducible distribution ZIP")
    parser.add_argument("--force", action="store_true", help="Overwrite differing generated files after preflight")
    parser.add_argument("--version", action="version", version="%(prog)s 2.0.0")
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        registries = load_registries()
        config = validate_source(*registries)
        selected = select_targets(config, args.targets)
        if args.list_targets:
            for target in config["targets"]:
                path = rendered_target_path(target, str(config["skill_name"])) or "prompt files"
                print(f"{target['id']:<14} {target['kind']:<17} {target['support']:<10} {path}")
            return 0
        if args.force and (args.check or args.verify):
            raise BuildError("--force is valid only for a build, not --check or --verify")
        plan = complete_plan(config, selected, registries, args.archive)
        if args.check:
            print(
                f"Build check passed: {len(selected)} target(s), "
                f"{len(config['scenarios'])} registered scenarios, {len(plan)} planned file(s)."
            )
            return 0
        if args.verify:
            verify_plan(args.output, plan)
            print(
                f"Verified {len(plan)} generated file(s) for {len(selected)} target(s) in "
                f"{args.output.expanduser().resolve()}"
            )
            return 0
        written, identical, replaced = write_plan(args.output, plan, args.force)
        output = args.output.expanduser().resolve()
        print(f"Built {len(selected)} target(s) in {output}")
        print(f"Files: {written} written, {identical} identical, {replaced} replaced")
        print(f"Manifest: {output / MANIFEST_NAME}")
        if args.archive:
            archive_path = output / ARCHIVE_NAME
            digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
            print(f"Archive: {archive_path}")
            print(f"Archive SHA-256: {digest}")
        return 0
    except (BuildError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
