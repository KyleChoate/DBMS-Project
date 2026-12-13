import argparse
import sys
from pathlib import Path

from dbms_kyle.helpers import run_script
from dbms_kyle.imports import clean, finalize, insert


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Thing"
    )

    parser.add_argument(
        "--mode",
        "-m",
        type=str,
        default="default",
        choices=["default", "import"],  # Optional: restricts valid inputs and auto-generates help text
        help="Determines the mode (default: default)",
    )

    parser.add_argument(
        "--contributor_match",
        "-cm",
        type=str,
        default="naive",
        choices=["naive", "picky", "none"],  # Optional: restricts valid inputs and auto-generates help text
        help="Attempts to match a contributor's name based on frequency of when other persons are named it",
    )
    
    parser.add_argument(
        "--path",
        "-p",
        type=Path,
        default=".",
        help="Path to the input file or folder"
    )

    return parser.parse_args()

def main():
    args = parse_args()

    if args.mode == "import":
        # Python is magical
        steps = [
            ("initializing SQL", run_script.main, "db_init.sql"),
            ("cleaning JSON", clean.main, args),
            ("finalizing JSON", finalize.main, args),
            ("inserting data", insert.main, args),
        ]

        for step, program, arg in steps:
            try:
                program(arg)
            except Exception as e:  # noqa: BLE001
                print(f"Error in Step '{step}':\n{e}")
                sys.exit(1)

if __name__ == "__main__":
    main()