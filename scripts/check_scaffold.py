"""Validate task examples and their canonical role/skill discovery references."""

from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.contracts.tasks import TaskSpec  # noqa: E402


def metadata(path: Path) -> dict[str, str]:
    """Read minimal skill frontmatter and reject incomplete discovery metadata."""
    content = path.read_text(encoding="utf-8")
    if not content.startswith("---\n"):
        raise ValueError(f"Missing skill frontmatter: {path}")
    data = yaml.safe_load(content.split("---", 2)[1])
    if not isinstance(data, dict) or any(
        not isinstance(data.get(key), str) or not data[key].strip()
        for key in ["name", "description"]
    ):
        raise ValueError(f"Skill requires name and description: {path}")
    return {key: data[key] for key in ["name", "description"]}


def main() -> None:
    """Check every maintained task example without executing it or its commands."""
    tasks = sorted((ROOT / ".engineering/tasks").glob("*.json"))
    if not tasks:
        raise ValueError("At least one typed task template is required")
    for path in tasks:
        task = TaskSpec.model_validate_json(path.read_text())
        canonical = ROOT / ".agents/skills" / task.skill / "SKILL.md"
        if metadata(canonical)["name"] != task.skill:
            raise ValueError(f"Task/skill discovery mismatch: {path.name}")
        if not (ROOT / ".engineering/roles" / f"{task.role}.md").is_file():
            raise ValueError(f"Task role does not exist: {task.role}")
        adapter = ROOT / ".claude/skills" / task.skill / "SKILL.md"
        if metadata(adapter)["name"] != task.skill:
            raise ValueError(f"Claude adapter mismatch: {task.skill}")
        if (
            "../../../.agents/skills/" + task.skill + "/SKILL.md"
            not in adapter.read_text()
        ):
            raise ValueError(
                f"Claude adapter must point to canonical skill: {task.skill}"
            )
    print(
        f"Validated {len(tasks)} task examples and their role/skill adapters; no tasks executed."
    )


if __name__ == "__main__":
    main()
