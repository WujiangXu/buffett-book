"""Export final books to a specified directory."""
import argparse
import shutil
from pathlib import Path

from .config import FINAL_DIR


def main():
    parser = argparse.ArgumentParser(description="Export generated books")
    parser.add_argument("dest", nargs="?", default=".", help="Destination directory")
    args = parser.parse_args()

    dest = Path(args.dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    for f in FINAL_DIR.glob("*.md"):
        target = dest / f.name
        shutil.copy2(f, target)
        print(f"Copied {f.name} → {target}")


if __name__ == "__main__":
    main()
