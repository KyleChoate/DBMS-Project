import argparse
import logging
from pathlib import Path

from dbms_kyle.helpers import run_script
from dbms_kyle.migrator import clean, finalize, migrate

logger = logging.getLogger(__name__)

def main(parsed_args: argparse.Namespace):
    global args
    args = parsed_args
    
    logger.debug("Debug mode is active!")
    logger.info("This is the GUI")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generates the main menu for the UI"
    )

    args = parser.parse_args()

    main(args)