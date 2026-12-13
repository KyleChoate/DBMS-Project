
import argparse
import json
import sys
from pathlib import Path

import psycopg as pg

from dbms_kyle.db_config import DB_CONFIG

importer_dir = Path(__file__).resolve().parent.parent
data_dir = importer_dir.parent.parent / "data"

# Generate a path to store the new JSONs. Name of the folder is the JSON's filename
# Creates a JSON in the table for each table I have in the DB
# This is an intermediate step used to help with creating the insert statements
def create_script(file_path: Path):

    # Get data from JSON and then generate insert statements using that data
    # Note that inserts are actually calls to stored procedures
    data = get_json(file_path)
    insert_to_db(data)


# Inserts a thing into a DB
def insert_to_db(data: dict)->None:
    with pg.connect(**DB_CONFIG) as cn:  # noqa: SIM117
        with cn.cursor() as cur: 
            # Iterate through each item and insert something
            for item in data.values():
                insert(item, cur)


def insert(item: dict, cur):
        
    publication_data = scan_publication(item)
    publication_id = insert_publication(publication_data, cur)

    item_id = insert_item(publication_id, cur)

    works = scan_works(item)
    work_ids = insert_works(works, cur)
    insert_prints(publication_id, work_ids, cur)

    series_schema = scan_series(item)
    if series_schema.get("series_name") is not None:
        series_name = series_schema["series_name"]
        volume = series_schema["volume"]
        series_id = insert_series(series_name, cur)
        insert_installment(publication_id, series_id, volume, cur)




# Scans read the JSON to prepare an insert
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
        "page_count": None
    }
    publication_info = item["publication"]
    for key, value in publication_info.items():
        publisher_schema[key] = value
    return publisher_schema

def scan_works(item: dict) -> list[dict]:
    work_schema = {
        "work_name": None,
        "description": None
    }
    works_list = []

    for work in item.get("works"):
        tmp = work_schema.copy()
        for key, value in work.items():
            if key in tmp:
                tmp[key] = value
        works_list.append(tmp)

    return works_list

def scan_series(item: dict)->dict:
    series_schema = {
        "series": None,
        "volume": None
    }
    publication_info = item["series"]
    for key, value in publication_info.items():
        series_schema[key] = value
    return series_schema


# Inserts add to the SQL database

def insert_publication(publication_data: dict, cur) -> int:
    s = """
        SELECT insert_publication(%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    input = [*publication_data.values()] # Convert to list
    cur.execute(s, input)
    return cur.fetchone()[0] # returns publication_id


def insert_item(publication_id: dict, cur) -> int:
    s = """
        SELECT insert_item (%s)
    """
    input = [publication_id]
    cur.execute(s, input)
    return cur.fetchone()[0] # returns item_id

def insert_works(work_list: list, cur) -> list:
    work_ids = []
    for work_data in work_list:
        s = """
            SELECT insert_work(%s, %s)
        """
        input = [*work_data.values()] # Convert to list
        cur.execute(s, input)
        work_ids.append(cur.fetchone()[0]) # add work_id to work_ids
    return work_ids

def insert_prints(publication_id, work_list: list, cur) -> bool:
    for work_id in work_list:
        s = """
            CALL insert_print(%s, %s)
        """
        input = [publication_id, work_id] 
        cur.execute(s, input)
    return True # returns true on success

def insert_series(series_name: dict, cur) -> int:
    # Check if series already exists, which is likely
    check = """
            SELECT series_id FROM series WHERE series_name = %s
    """
    input = [series_name]
    series_num = cur.execute(check, input).fetchone()
    if not series_num:
        s = """
            SELECT insert_series (%s)
        """
        cur.execute(s, input)
        return cur.fetchone()[0] # returns newly made series_id
    else:
        return series_num[0]# returns already existing series_id

def insert_installment(publication_id, series_id, volume: list, cur) -> bool:
    s = """
        CALL insert_installment(%s, %s, %s)
    """
    input = [publication_id, series_id, volume]
    cur.execute(s, input)
    return True # returns true on success




# Gets a JSON's data from a given file
def get_json(file_path: Path) -> dict:
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
        return data



def main(target_path: Path):

    print("***IMPORTING JSON***")

    import_path = data_dir / "finalize" / target_path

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
        help="Path to the input file or folder"
    )

    args = parser.parse_args()
    main(args.input_path)