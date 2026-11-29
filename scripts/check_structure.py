"""Check folder guide coverage and the canonical root repository tree."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.folder_docs import ROOT, maintained_directories  # noqa: E402


def main() -> None:
    """Fail when a maintained folder lacks guidance or the root tree drifts."""
    directories = maintained_directories()
    missing = [
        str(folder / "README.md")
        for folder in directories
        if not (ROOT / folder / "README.md").is_file()
    ]
    if missing:
        raise SystemExit(f"Missing folder READMEs: {missing}")
    readme = (ROOT / "README.md").read_text()
    tree = readme.split("<!-- repository-tree -->", 1)[1].split(
        "<!-- /repository-tree -->", 1
    )[0]
    stack: list[str] = []
    documented: set[Path] = {Path(".")}
    for line in tree.splitlines():
        if "── " not in line:
            continue
        prefix, entry = line.split("── ", 1)
        depth = (len(prefix) - 1) // 4
        name = entry.split("/", 1)[0]
        stack[depth:] = [name]
        documented.add(Path(*stack))
    if documented != set(directories):
        raise SystemExit(
            f"Root tree mismatch: missing={set(directories)-documented}, stale={documented-set(directories)}"
        )
    print(
        f"Folder guides and root tree cover {len(directories)} maintained directories."
    )


if __name__ == "__main__":
    main()
