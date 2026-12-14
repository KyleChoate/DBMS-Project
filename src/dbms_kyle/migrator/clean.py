
import argparse
import json
import logging
import re
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

importer_dir = Path(__file__).resolve().parent.parent
data_dir = importer_dir.parent.parent / "data"

# Cleans a JSON to only include the data necessary for inserting items
# Assumes a JSON provided by a LibraryThing export
def clean_json(file_path: Path):
    data_dirty = get_json(file_path)
    data = format_json(data_dirty)

    # Solve for relative path: .../data/import/<relative_path>
    relative_path = file_path.relative_to(data_dir / "librarything")

    # Create full path to export to a folder of the modified file's stem
    # Since there is a JSON for each table, we make folder
    output_path = data_dir / "clean" / relative_path

    # Create any missing nested folders (like "example/example2")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Write the files
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(data)



# Gets a JSON's data from a given file
def get_json(file_path: Path):
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
        return data

# Does the heavy lifting to format a LibraryThing JSON 
# export to a clean version that then may be used elsewhere
def format_json(data: dict) -> str:
    result = []

    for item_id, attributes in data.items():
        attribute = {}

        for key, value in attributes.items():
            new_item = {}
            match key:
                case "title":
                    tmp = parse_title(value)
                    series = tmp['series_name']
                    volume = tmp['volume_num']
                    media_name = tmp['media_name']
                    if series: attribute['series'] = series
                    if volume: attribute['volume'] = volume
                    if media_name: attribute["media_name"] = media_name

                case "tags":
                    attribute["tags_list"] = value

                case "authors":
                    attribute["authors_list"] = value

                case "publication":
                    # Given data often merges city, publisher, and year in here
                    # Goal is to split it into:
                    # publisher_name
                    # remove publishing_date (often included in another field)
                    # publishing city
                    # edition
                    tmp = parse_publication(value)
                    pub_name = tmp['publisher_name']
                    pub_city = tmp['publisher_city']
                    edition = tmp['edition']
                    if pub_name: attribute['publisher_name'] = pub_name
                    if pub_city: attribute['publisher_city'] = pub_city
                    if edition: attribute['edition'] = edition
                case "originalisbn":
                    attribute["isbn"] = value
                case "pages":
                    page_count = re.sub(r'\D', '', value) # Removes non-numeric values (i.e. spaces and letters)
                    attribute["page_count"] = page_count

                case "date":
                    attribute["publishing_date"] = value
                
                case "format": # Only need format in text, drop numerical id
                    attribute["media_type"] = value[0]['text']

                case "language":
                    attribute["primary_language"] = value[0]

        # Runs after checking all keys for this item_id
        if attribute is not None:
            result.append(attribute)

    formatted_output = json.dumps(result, indent=4, ensure_ascii=False)
    return formatted_output


def parse_title(text):
    # Redundant empty check. This should only receive strings
    if not text:
        return {
            "title": None,
            "series": None,
            "volume": None
        }

    match = re.match(r"(.+?),\s*Vol\.?\s*(\d+)\s*:\s*(.+)", text)

    series = match.group(1).strip() if match else None
    volume = match.group(2).strip() if match else None
    title = match.group(3).strip() if match else text.strip()

    return {
        "series_name": series,
        "volume_num": volume,
        "media_name": title
    }


def parse_publication(publication):
    # Redundant empty check. This should only receive strings
    if not publication:
        return {
            "publisher_name": None,
            "publisher_city": None,
            "edition": None
        }

    text = publication.strip()
    city = None
    edition = None

    # Extract city from a "City: Publisher"
    city_match = re.match(r"^(.+?)\s+:\s+(.+)$", text)

    if city_match:
        city = city_match.group(1).strip()
        text = city_match.group(2).strip()

    # If an edition exists, get the edition
    edition_match = re.search(
        r"Edition\s*:\s*([^,]+)",
        text,
        flags=re.IGNORECASE
    )
    if edition_match:
        edition = edition_match.group(1).strip()
        text = re.sub(
            r",?\s*Edition\s*:\s*[^,]*",
            "",
            text,
            flags=re.IGNORECASE
        )
        # Remove non-numeric chars, like "1st" -> "1"
        edition = re.sub(r'\D', '', edition) 

    # Removes page counts
    text = re.sub(
        r",?\s*\d+\s+pages?",
        "",
        text,
        flags=re.IGNORECASE
    )

    # 4. Remove years in parentheses
    text = re.sub(r"\s*\(\s*\d{4}\s*\)", "", text)

    # 5. Remove years following a comma
    text = re.sub(r",\s*\d{4}\.?\s*$", "", text)

    # 6. Clean publisher name
    publisher = text.strip(" ,.")

    return {
        "publisher_name": publisher or None,
        "publisher_city": city or None,
        "edition": edition or None
    }




def main(args: argparse.Namespace):
    target_path = args.path

    logger.info("***CLEANING JSON***")

    import_path = data_dir / "librarything" / target_path

    if not import_path.exists():
        logger.error(f"'{target_path}' does not exist.")
        sys.exit(1)

    if import_path.is_file():
        logger.info(f"Processing File: {target_path}")
        file_path = data_dir / "librarything" / target_path
        clean_json(file_path)

    elif import_path.is_dir():
        logger.info(f"Processing directory: {target_path}")
        # Recursively iterate over all files in the directory
        for item in import_path.rglob("*"): # rglob allows recursuon
            if item.is_file():
                logger.info(f"  - Cleaning file: {item.name}")
                clean_json(item)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert a JSON exported from LibraryThing into a JSON usable for this project"
    )
    
    parser.add_argument(
        "input_path",
        type=Path,
        help="Path to the input file or folder",
    )

    args = parser.parse_args()
    main(args.input_path)