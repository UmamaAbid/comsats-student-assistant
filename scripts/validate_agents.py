"""Static checks for .opencode/agents and .opencode/skills (diagnostic D0).

Checks
  - frontmatter exists and parses as YAML
  - agents: description present; mode is primary|subagent|all
  - permission values are only allow|ask|deny
  - in every pattern map, a "*" rule (if present) comes FIRST (last match wins)
  - every agent named in permission.task exists; every skill in permission.skill exists
  - only the primary agent may have question: allow
  - skills: folder name is lowercase-hyphenated, <=64 chars, matches `name`; description present
  - AGENTS.md exists

Usage: python scripts/validate_agents.py
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
AGENTS_DIR = ROOT / ".opencode" / "agents"
SKILLS_DIR = ROOT / ".opencode" / "skills"
VALID_EFFECTS = {"allow", "ask", "deny"}
VALID_MODES = {"primary", "subagent", "all"}
SKILL_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

errors: list[str] = []
warnings: list[str] = []


def frontmatter(path: Path) -> dict | None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        errors.append(f"{path.relative_to(ROOT)}: missing frontmatter")
        return None
    try:
        _, fm, _ = text.split("---", 2)
        data = yaml.safe_load(fm)
    except (ValueError, yaml.YAMLError) as e:
        errors.append(f"{path.relative_to(ROOT)}: invalid YAML ({e})")
        return None
    if not isinstance(data, dict):
        errors.append(f"{path.relative_to(ROOT)}: frontmatter is not a mapping")
        return None
    return data


def check_permission(rel: str, perm: dict) -> None:
    for key, value in perm.items():
        if isinstance(value, str):
            if value not in VALID_EFFECTS:
                errors.append(f"{rel}: permission.{key} = '{value}' (must be allow/ask/deny)")
        elif isinstance(value, dict):
            keys = list(value)
            if "*" in keys and keys[0] != "*":
                errors.append(f"{rel}: permission.{key} has '*' after narrower rules (last match wins)")
            for pattern, effect in value.items():
                if effect not in VALID_EFFECTS:
                    errors.append(f"{rel}: permission.{key}['{pattern}'] = '{effect}'")
        else:
            errors.append(f"{rel}: permission.{key} has unsupported type {type(value).__name__}")


def main() -> int:
    if not (ROOT / "AGENTS.md").exists():
        errors.append("AGENTS.md missing")

    skills = {}
    for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        folder = skill_md.parent.name
        rel = str(skill_md.relative_to(ROOT))
        fm = frontmatter(skill_md)
        if fm is None:
            continue
        skills[folder] = fm
        if not SKILL_NAME.match(folder) or len(folder) > 64:
            errors.append(f"{rel}: folder '{folder}' must be lowercase-hyphenated, <=64 chars")
        if fm.get("name") != folder:
            errors.append(f"{rel}: name '{fm.get('name')}' != folder '{folder}'")
        if not fm.get("description"):
            errors.append(f"{rel}: description missing (skill will not be advertised)")

    agents = {}
    for agent_md in sorted(AGENTS_DIR.glob("*.md")):
        fm = frontmatter(agent_md)
        if fm is not None:
            agents[agent_md.stem] = fm

    primaries = [n for n, fm in agents.items() if fm.get("mode") == "primary"]
    for name, fm in agents.items():
        rel = f".opencode/agents/{name}.md"
        if not fm.get("description"):
            errors.append(f"{rel}: description missing")
        if fm.get("mode") not in VALID_MODES:
            errors.append(f"{rel}: mode '{fm.get('mode')}' invalid")
        for legacy in ("tools", "maxSteps", "prompt"):
            if legacy in fm:
                warnings.append(f"{rel}: '{legacy}' is deprecated")
        perm = fm.get("permission") or {}
        if not isinstance(perm, dict):
            errors.append(f"{rel}: permission must be a mapping")
            continue
        check_permission(rel, perm)
        for target, effect in (perm.get("task") or {}).items() if isinstance(perm.get("task"), dict) else []:
            if target != "*" and "*" not in target and target not in agents:
                errors.append(f"{rel}: task allows unknown agent '{target}'")
        for target, effect in (perm.get("skill") or {}).items() if isinstance(perm.get("skill"), dict) else []:
            if target != "*" and target not in skills:
                errors.append(f"{rel}: skill allows unknown skill '{target}'")
        if perm.get("question") == "allow" and name not in primaries:
            errors.append(f"{rel}: only the primary agent may ask the Architect (question: allow)")
        if fm.get("mode") == "subagent" and perm.get("question") != "deny":
            warnings.append(f"{rel}: subagent should set question: deny")

    print(f"Agents: {len(agents)} | Skills: {len(skills)}")
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"\n{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
