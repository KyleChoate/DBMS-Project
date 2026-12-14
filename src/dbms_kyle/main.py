import argparse
import logging
import sys
from pathlib import Path

from rich.logging import RichHandler

from dbms_kyle.gui import menu
from dbms_kyle.helpers import run_script
from dbms_kyle.migrator import clean, finalize, migrate

logger = logging.getLogger(__name__)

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

    parser.add_argument(
        "--debug", "-d", 
        action="store_true", 
        help="Enable debug output"
    )

    return parser.parse_args()


def call_migration():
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


def run_gui():
    try:
        menu.main(args)
    except Exception as e:  # noqa: BLE001
        print(f"Error with Menu:\n{e}")
        sys.exit(1)


def main(parsed_args: argparse.Namespace):
    global args
    args = parsed_args

    if args.mode == "default":
        run_gui()

    if args.mode == "migrate":
        call_migration()

if __name__ == "__main__":

    args = parse_args()

    log_level = logging.DEBUG if args.debug else logging.INFO

    logging.basicConfig(
        level=log_level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True)],
    )

    main(args)