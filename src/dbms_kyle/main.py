import argparse
from pathlib import Path
import sys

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
            ("cleaning JSON", clean.main, args.path),
            ("finalizing JSON", finalize.main, args.path),
            ("inserting data", insert.main, args.path),
        ]

        for step, program, arg in steps:
            try:
                program(arg)
            except Exception as e:  # noqa: BLE001
                print(f"Error {step}:\n{e}")
                sys.exit(1)

if __name__ == "__main__":
    main()