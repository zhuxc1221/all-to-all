"""Install this skill in one host's personal or project skill directory."""
import argparse
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
DIRS = {"claude": (".claude", ".claude"), "copilot": (".copilot", ".github"),
        "codex": (".agents", ".agents")}
FILES = ("SKILL.md", "LICENSE", "scripts/table_convert.py", "references/routes.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=sorted(DIRS))
    parser.add_argument("--project", type=Path, metavar="DIR",
                        help="install in an existing project instead of your home directory")
    args = parser.parse_args()
    personal, project = DIRS[args.host]
    base = args.project.expanduser().resolve() if args.project else Path.home()
    if not base.is_dir():
        parser.error("Project directory must already exist")
    target = base / (project if args.project else personal) / "skills" / "all-to-all"
    files = FILES + (("agents/openai.yaml",) if args.host == "codex" else ())
    for name in files:
        if not (ROOT / name).is_file():
            parser.error("Missing skill file: " + name)
    try:
        target.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.exit(1, "Already exists, left unchanged: " + os.fspath(target) + "\n")
    try:
        for name in files:
            dest = target / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dest)
    except OSError:
        shutil.rmtree(target)
        raise
    print(target)


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        sys.exit(str(error))
