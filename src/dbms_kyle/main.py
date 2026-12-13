import argparse
import sys
from pathlib import Path

from dbms_kyle.helpers import run_script
from dbms_kyle.migrator import clean, finalize, migrate


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Thing"
    )

    parser.add_argument(
        "--mode",
        "-m",
        type=str,
        default="default",
        choices=["default", "migrate"], 
        help="Determines the mode (default: default)",
    )

    parser.add_argument(
        "--contributor_match",
        "-cm",
        type=str,
        default="balanced",
        choices=["lenient", "balanced", "strict"],
        help=(
            "Matches a contributor's name to existing persons "
            "based on how closely it matches with existing names "
            "a person is attributed with (default: lenient)"
        )
    )
    
    parser.add_argument(
        "--path",
        "-p",
        type=Path,
        default=".",
        help="Path to the input file or folder (default: .)"
    )

    return parser.parse_args()

def main():
    args = parse_args()

    if args.mode == "migrate":
        # Python is magical
        steps = [
            ("initializing SQL", run_script.main, "db_init.sql"),
            ("cleaning JSON", clean.main, args),
            ("finalizing JSON", finalize.main, args),
            ("inserting data", migrate.main, args),
        ]

        for step, program, arg in steps:
            try:
                program(arg)
            except Exception as e:  # noqa: BLE001
                print(f"Error in Step '{step}':\n{e}")
                sys.exit(1)

if __name__ == "__main__":
    main()