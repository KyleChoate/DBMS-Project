
import argparse
import sys
from pathlib import Path

import psycopg as pg

from dbms_kyle.db_config import DB_CONFIG

importer_dir = Path(__file__).resolve().parent.parent
scripts_dir = importer_dir.parent.parent / "scripts"




# Generate a path to store the new JSONs. Name of the folder is the JSON's filename
# Creates a JSON in the table for each table I have in the DB
# This is an intermediate step used to help with creating the insert statements
def run_sql_file(file_path: str) -> None:
    # The output directory
    relative_path = file_path.relative_to(scripts_dir)

    try:
        with pg.connect(**DB_CONFIG) as cn:
            with cn.cursor() as cur:
                with open(file_path, "r", encoding="utf-8") as f:
                    sql_script = f.read()
                cur.execute(sql_script)
                if cur.description is not None:
                    for row in cur.fetchall():
                        print(row)
                else:
                    print(f"Executed successfully: {cur.statusmessage}")
            print(f"Successfully executed {relative_path}")
    except Exception as e:  # noqa: BLE001
        print(f"Error executing {relative_path}: {e}")
        raise

def main(target_path: Path):

    import_path = scripts_dir / target_path
    print(import_path)

    if not import_path.exists():
        print(f"Error: '{target_path}' does not exist.", file=sys.stderr)
        sys.exit(1)

    if import_path.is_file():
        print(f"Processing File: {target_path}")
        file_path = scripts_dir / target_path
        run_sql_file(file_path)

    elif import_path.is_dir():
        print(f"Processing directory: {target_path}")
        # Recursively iterate over all files in the directory
        for item in import_path.rglob("*"): # rglob allows recursuon
            if item.is_file():
                print(f"  - Found file: {item.name}")
                run_sql_file(item)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Runs a sql script in scripts/"
    )
    
    parser.add_argument(
        "input_path",
        type=Path,
        help="Path to the input file or folder",
    )

    args = parser.parse_args()
    main(args.input_path)