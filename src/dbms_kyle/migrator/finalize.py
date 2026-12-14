
import argparse
import json
import logging
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

importer_dir = Path(__file__).resolve().parent.parent
data_dir = importer_dir.parent.parent / "data"

# Generate a path to store the new JSONs. Name of the folder is the JSON's filename
# Creates a JSON in the table for each table I have in the DB
# This is an intermediate step used to help with creating the insert statements
def create_export(file_path: Path):
    # The output directory
    relative_path = file_path.relative_to(data_dir / "clean")
    output_path = data_dir / "finalize" / relative_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    data = get_json(file_path)

    json_table = generate_json_table(data)

    data = format_json(json_table)

        # Write the files
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(data)


# Gets a JSON's data from a given file
def get_json(file_path: Path) -> dict:
    with open(file_path, "r", encoding="utf-8") as file:
        
        data = json.load(file)
        return data


# Does the heavy lifting to format a cleaned JSON and
# make it capable of being converted to something that
# cleanly plugs into a database stored procedure
def generate_json_table(data: dict) -> dict:

    result = {}

    for item_id, attributes in data.items():

        # These are the tables that inserting a single item
        # will require possibly updating
        item_tables = {
            "publication": {},
            "item": {},
            "series": {},
            "publication_contributors": [],
            "works": [],
            "categories": []
        }

        authors = []
        tags = []

        # 1. Collectivize the publication attributes into one spot
        for key, value in attributes.items():
            match key:
                case "media_name":
                    item_tables["publication"]["media_name"] = value
                case "isbn":
                    item_tables["publication"]["isbn"] = value
                case "media_type":
                    item_tables["publication"]["media_type"] = value
                case "publisher_name":
                    item_tables["publication"]["publisher_name"] = value
                case "publishing_date":
                    item_tables["publication"]["publishing_date"] = value
                case "edition":
                    item_tables["publication"]["edition"] = value
                case "publishing_city":
                    item_tables["publication"]["publishing_city"] = value
                case "publishing_city":
                    item_tables["publication"]["publishing_city"] = value
                case "primary_language":
                    item_tables["publication"]["primary_language"] = value
                case "page_count":
                    item_tables["publication"]["page_count"] = value
                case "location":
                    item_tables["item"]["location"] = value
                case "condition":
                    item_tables["item"]["condition"] = value
                case "notes":
                    item_tables["item"]["notes"] = value
                case "date_acquired":
                    item_tables["item"]["date_acquired"] = value
                case "acquired_from":
                    item_tables["item"]["acquired_from"] = value
                case "series":
                    item_tables["series"]["series_name"] = value
                case "volume":
                    item_tables["series"]["volume"] = int(value)
                case "authors_list":
                    authors = value
                case "tags_list":
                    tags = value

        # 2. Read tags
        # Tags in the format author: work_name are individual works.
        # All other tags are general categories.
        work_tags = []
        general_tags = []

        for tag in tags:
            if ":" in tag:
                author_name, work_name = tag.split(":", 1)

                work_tags.append({
                    "work_name": work_name.strip(),
                    "author": author_name.strip()
                })
            else:
                if tag not in general_tags:
                    general_tags.append(tag)

        # 3. Split works from publications
        work_authors = set()

        for work in work_tags:
            work_contributors = []

            for author in authors:
                if author_name in (author["fl"], author["lf"]):
                    work_contributors.append({
                        "name": author["fl"],
                        "role": author["role"]
                    })

                    work_authors.add(author["fl"])
                    break

            work["work_contributors"] = work_contributors

        # 4. Add contributors who are not assigned to individual works
        for author in authors:
            if author:
                author_name = author.get("fl")
                author_role = author.get("role")
                if not author_role:
                    author_role = "Unknown"
                if author["fl"] not in work_authors:
                    contributor = {
                        "name": author_name,
                        "role": author_role
                    }

                    if contributor not in item_tables["publication_contributors"]:
                        item_tables["publication_contributors"].append(contributor)

        # 5. Insert works
        for work in work_tags:
            work_record = {
                "work_name": work["work_name"],
                "work_contributors": work["work_contributors"]
            }

            if work_record not in item_tables["works"]:
                item_tables["works"].append(work_record)

        # If no works were added, then the publication is the work itself
        if not item_tables.get("works"):
            work_record = {
                "work_name": item_tables.get("publication").get("media_name"),
                "work_contributors": item_tables.get("publication_contributors")
            }

            if work_record not in item_tables["works"]:
                item_tables["works"].append(work_record)

        # 6. Save general categories
        item_tables["categories"] = general_tags

        # Save completed item_tables
        result[item_id] = item_tables

    return result


def format_json(table: dict) -> str:
    formatted_output = json.dumps(table, indent=4)
    return formatted_output




def main(args: argparse.Namespace):
    target_path = args.path

    logger.info("***FINALIZING JSON***")

    import_path = data_dir / "clean" / target_path

    if not import_path.exists():
        logger.error(f"'{target_path}' does not exist.")
        sys.exit(1)

    if import_path.is_file():
        logger.info(f"Processing File: {target_path}")
        file_path = data_dir / "clean" / target_path
        create_export(file_path)

    elif import_path.is_dir():
        logger.info(f"Processing directory: {target_path}")
        # Recursively iterate over all files in the directory
        for item in import_path.rglob("*"): # rglob allows recursuon
            if item.is_file():
                logger.info(f"  - Reformatting file: {item.name}")
                create_export(item)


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