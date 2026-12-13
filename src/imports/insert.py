
import argparse
import json
import sys
import psycopg as pg
from db_config import DB_CONFIG
from pathlib import Path

importer_dir = Path(__file__).resolve().parent
data_dir = importer_dir.parent.parent / "data"
scripts_dir = importer_dir.parent.parent / "scripts"

# Generate a path to store the new JSONs. Name of the folder is the JSON's filename
# Creates a JSON in the table for each table I have in the DB
# This is an intermediate step used to help with creating the insert statements
def create_script(file_path: Path):
    # The output directory
    relative_path = file_path.relative_to(data_dir / "finalize")
    output_path = scripts_dir / "inserts" / relative_path
    output_path = output_path.with_suffix(".sql") # Change from JSON to SQL
    print(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Get data from JSON and then generate insert statements using that data
    # Note that inserts are actually calls to stored procedures
    data = get_json(file_path)
    insert_to_db(data)


# Inserts a thing into a DB
def insert_to_db(data: dict)->None:
    with pg.connect(**DB_CONFIG) as cn:  # noqa: SIM117
        # Iterate through each item and insert something
        for item in data.values():
            with pg.cursor() as cur: #
                publication_data = scan_publication(item)
                publication_id = insert_publication(publication_data, cur)
    



def insert_publication(publication_data: dict, cur)->int:
    s = """
    CALL insert_publication (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cur.execute(s, 
        [
            publication_data["media_name"],
            publication_data["isbn"],
            publication_data["publisher_name"],
            publication_data["publisher_city"],
            publication_data["edition"],
            publication_data["publishing_date"],
            publication_data["primary_language"],
            publication_data["media_type"],
            publication_data["page_count"],
        ]
        )
    return cur.fetchone()[0]

def scan_publication(item: dict)->dict:
    publisher_schema = {
        "media_name": None,
        "isbn": None,
        "publisher_name": None,
        "publisher_city": None,
        "edition": None,
        "publishing_date": None,
        "primary_language": None,
        "media_type": None,
        "page_count": None,
    }
    publication_info = item["publication"]
    for key, value in publication_info.items():
        publisher_schema[key] = value
    return publisher_schema




# Gets a JSON's data from a given file
def get_json(file_path: Path) -> dict:
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
        return data



def main(target_path: Path):

    import_path = data_dir / "finalize" / target_path

    print(import_path)

    if not import_path.exists():
        print(f"Error: '{target_path}' does not exist.", file=sys.stderr)
        sys.exit(1)

    if import_path.is_file():
        print(f"Processing File: {target_path}")
        file_path = data_dir / "finalize" / target_path
        create_script(file_path)

    elif import_path.is_dir():
        print(f"Processing directory: {target_path}")
        # Recursively iterate over all files in the directory
        for item in import_path.rglob("*"): # rglob allows recursuon
            if item.is_file():
                print(f"  - Found file: {item.name}")
                create_script(item)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert a cleaned JSON into JSONs for each schema"
    )
    
    parser.add_argument(
        "input_path",
        type=Path,
        help="Path to the input file or folder",
    )

    args = parser.parse_args()
    main(args.input_path)