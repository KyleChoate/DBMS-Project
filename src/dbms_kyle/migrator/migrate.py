
import argparse
import json
import logging
import sys
from pathlib import Path

import psycopg as pg

from dbms_kyle.db_config import DB_CONFIG
from dbms_kyle.helpers import insert

logger = logging.getLogger(__name__)

importer_dir = Path(__file__).resolve().parent.parent
data_dir = importer_dir.parent.parent / "data"

# Globally accessible arguments
args = None

# Generate a path to store the new JSONs. Name of the folder is the JSON's filename
# Creates a JSON in the table for each table I have in the DB
# This is an intermediate step used to help with creating the insert statements
def create_script(file_path: Path):
    match = args.contributor_match
    # Get data from JSON and then generate insert statements using that data
    # Note that inserts are actually calls to stored procedures
    data = get_json(file_path)
    insert_items_to_db(data, match)


# Inserts a thing into a DB
def insert_items_to_db(items: list, match: str)->None:
    with pg.connect(**DB_CONFIG) as cn:  # noqa: SIM117
        with cn.cursor() as cur: 
            # Iterate through each item and insert something
            for item in items:
                save_item(item, match, cur)

# Inserts a dictionary into a DB with a given cursor
def save_item(item: dict, match: str, cur):
    publication_data = scan_publication(item)
    publication_id = insert.publication(
        publication_data.get("media_name"),
        publication_data.get("isbn"),
        publication_data.get("publisher_name"),
        publication_data.get("publisher_city"),
        publication_data.get("edition"),
        publication_data.get("publishing_year"),
        publication_data.get("primary_language"),
        publication_data.get("media_type"),
        publication_data.get("page_count"),
        cur
    )
    
    item_data = scan_item(item)
    item_id = insert.item(  # noqa: F841
            publication_id,
            item_data.get("condition"),
            item_data.get("location"),
            item_data.get("notes"),
            item_data.get("date_acquired"),
            item_data.get("acquired_from"),
            cur)

    series_schema = scan_series(item)
    if series_schema.get("series_name") is not None:
        series_name = series_schema["series_name"]
        volume = series_schema["volume"]
        series_id = insert.series(series_name, cur)
        insert.installment(publication_id, series_id, volume, cur)

    # Insert publication and work contributors
    publication_contributors = scan_publication_contributors(item)

    insert.contributors(
        article_type="publication",
        article_id=publication_id, 
        contributors=publication_contributors,
        match=match, 
        cur=cur
    )

    # work_list = scan_works(item)
    # Iterate through each work and do inserts
    for work in item.get("works"):
        work_name, description = scan_work(work)
        work_id = insert.work(work_name, description, cur)
        # Connect work to the collection
        insert.iprint(publication_id, work_id, cur)
        # Insert the contributors
        work_contributors = scan_work_contributors(work)
        insert.contributors(
                article_type="work",
                article_id=work_id, 
                contributors=work_contributors,
                match=match, 
                cur=cur
            )
        # Insert the categories
        categories_list = scan_categories(item)
        if categories_list is not None:
            for category_name, description in categories_list:
                category_id = insert.category(
                        category_name=category_name, 
                        description=description,
                        cur=cur,
                        match=0.8
                    )
                # Attach category to work
                insert.classification(category_id, work_id, cur)


# Scans read the JSON to prepare an insert
def scan_publication(item: dict)->dict:
    publisher_schema = {
        "media_name": None,
        "isbn": None,
        "publisher_name": None,
        "publisher_city": None,
        "edition": None,
        "publishing_year": None,
        "primary_language": None,
        "media_type": None,
        "page_count": None
    }
    publication_info = item["publication"]
    for key, value in publication_info.items():
        publisher_schema[key] = value
    return publisher_schema

def scan_item(item: dict)->dict:
    item_schema = {
        "condition": None,
        "location": None,
        "notes": None,
        "date_acquired": None,
        "acqruired_from": None
    }
    item_info = item["item"]
    for key, value in item_info.items():
        item_schema[key] = value
    return item_schema

def scan_works(item: dict) -> list[tuple[str, str]]:
    works_list = []
    for work in item.get("works"):
        tmp = scan_work(work)
        works_list.append(tmp)
    return works_list

def scan_work(work: dict) -> tuple[str, str]:
    name = work.get("work_name")
    description = work.get("description")
    return (name, description)

def scan_series(item: dict)->dict:
    series_schema = {
        "series": None,
        "volume": None
    }
    publication_info = item["series"]
    for key, value in publication_info.items():
        series_schema[key] = value
    return series_schema


# Receives a {{"name": str, "role": str},{...}} schema and turns it to a list of (str,str) tuples
def scan_publication_contributors(item: dict) -> list[tuple[str, str]]:
    contributors_list = []
    for credit in item.get("publication_contributors"):
        contribution = scan_contributor(credit)
        contributors_list.append(contribution)
    return contributors_list

# Receives a {{"name": str, "role": str},{...}} schema and turns it to a list of (str,str) tuples
def scan_work_contributors(item: dict) -> list[tuple[str, str]]:
    contributors_list = []
    for credit in item.get("work_contributors"):
        contribution = scan_contributor(credit)
        contributors_list.append(contribution)
    return contributors_list

def scan_contributor(credit: dict)->tuple[str, str]:
    name = credit.get("name")
    role = credit.get("role")
    return (name, role)


# Receives a {{"category_name": str, "description": str},{...}} schema and turns it to a list of (str,str) tuples
def scan_categories(item: dict) -> list[tuple[str, str]]:
    if item.get("categories"):
        category_list = []
        for category_name in item.get("categories"):
            contribution = scan_category(category_name)
            category_list.append(contribution)
        return category_list
    return None

def scan_category(category_name: str)->tuple[str, str]:
    description = None
    return (category_name, description)




# Gets a JSON's data from a given file
def get_json(file_path: Path) -> dict:
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
        return data



def main(parsed_args: argparse.Namespace):
    global args
    args = parsed_args
    target_path = args.path

    logger.info("***MIGRATING JSON***")

    import_path = data_dir / "finalize" / target_path

    if not import_path.exists():
        logger.error(f"'{target_path}' does not exist")
        sys.exit(1)

    if import_path.is_file():
        logger.info(f"Processing File: {target_path}")
        file_path = data_dir / "finalize" / target_path
        create_script(file_path)

    elif import_path.is_dir():
        logger.info(f"Processing directory: {target_path}")
        # Recursively iterate over all files in the directory
        for item in import_path.rglob("*"): # rglob allows recursuon
            if item.is_file():
                logger.info(f"  - Migrating file: {item.name}")
                create_script(item)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert a cleaned JSON into JSONs for each schema"
    )
    
    parser.add_argument(
        "--path",
        "-p",
        type=Path,
        default=".",
        help="Path to the input file or folder (default: .)"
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

    args = parser.parse_args()
    main(args)