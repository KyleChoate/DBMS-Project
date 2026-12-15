
import psycopg as pg
import streamlit as st

from dbms_kyle.db_config import DB_CONFIG
from dbms_kyle.helpers import insert
from dbms_kyle.migrator import migrate


# Run a query statement, with a desired ttl, defaulting ttl=600
def query(
        query:str,
        params: list | None = None,
        ttl=600
    ):
    @st.cache_data(ttl=ttl)
    def query_run(query, params):
        with pg.connect(**DB_CONFIG) as cn:  # noqa: SIM117
            with cn.cursor() as cur:
                cur.execute(query, params)
                if cur.description is not None:
                    rows = cur.fetchall()
                    return rows
                return cur.rowcount # Return how many rows were affected
    return query_run(query, params)


def add_item(input: dict, match: str)->None:
    migrate.insert_items_to_db([input], str.lower(match))


def gen_contributor_dictionary(
        name: str, # Required
        role: str  # Required
        )->dict:
    dictionary = {
        "name": name,
        "role": role
    }
    return dictionary

def gen_work_dictionary(
        work_name: str, # Required
        work_contributors: dict | None = None
        )->dict:
    dictionary = {
        "work_name": work_name, # Required
        "work_contributors": work_contributors or []
    }
    return dictionary

def _clean_str(value):
    if isinstance(value, str):
        value = value.strip()
        return value if value != "" else None
    return value

def _clean_int(value) -> int | None:
    if isinstance(value, str):
        value = value.strip()
        return int(value) if value != "" else None
    return int(value) if value is not None else None

def gen_item_dictionary(
        # Publication values
        media_name, # Required
        isbn: str | None = None,
        publisher_city: str | None = None,
        publisher_name: str | None = None,
        publishing_year: int | None = None,
        primary_language: str | None = None,
        edition: int | None = None,
        media_type: str | None = None,
        page_count: int | None = None,
        # Item
        condition: str | None = None,
        location: str | None = None,
        notes: str | None = None,
        date_acquired: str | None = None,
        acquired_from: str | None = None,
        # Series
        series_name: str | None = None,
        volume: int | None = None,
        # Contributors and works
        publication_contributors: list | None = None,
        works: list | None = None,
        categories: list | None = None,
        ):
    dictionary = {
        "publication": {
            "media_name": _clean_str(media_name),
            "isbn": _clean_str(isbn),
            "publisher_city": _clean_str(publisher_city),
            "publisher_name": _clean_str(publisher_name),
            "publishing_year": _clean_int(publishing_year),
            "primary_language": _clean_str(primary_language),
            "edition": _clean_int(edition),
            "media_type": _clean_str(media_type),
            "page_count": _clean_int(page_count)
        },
        "item": {
            "condition": _clean_str(condition),
            "location": _clean_str(location),
            "notes": _clean_str(notes),
            "date_acquired": _clean_str(date_acquired),
            "acquired_from": _clean_str(acquired_from)
        },
        "series": {
            "series_name": _clean_str(series_name),
            "volume": _clean_int(volume)
        },
        "publication_contributors": publication_contributors or [],
        "works": works or [],
        "categories": categories or []
    }
    return dictionary



def find_items(
    # Important
    media_name: str | None = None,
    person_name: str | None = None,
    category: str | None = None,
    isbn: str | None = None,
    series_name: str | None = None,
    volume: str | None = None,
    # Publisher
    publisher_city: str | None = None,
    publisher_name: str | None = None,
    publishing_year: int | None = None,
    primary_language: str | None = None,
    edition: int | None = None,
    media_type: str | None = None,
    page_count: int | None = None,
    # Miscellaneous
    condition: str | None = None,
    location: str | None = None,
    notes: str | None = None,
    date_acquired: str | None = None,
    acquired_from: str | None = None,
):
    # Clean all inputs first
    c_media_name = _clean_str(media_name)
    c_person_name = _clean_str(person_name)
    c_category = _clean_str(category)
    c_isbn = _clean_str(isbn)
    c_series_name = _clean_str(series_name)
    c_volume = _clean_int(volume)

    c_publisher_city = _clean_str(publisher_city)
    c_publisher_name = _clean_str(publisher_name)
    c_publishing_year = _clean_int(publishing_year)
    c_primary_language = _clean_str(primary_language)
    c_edition = _clean_int(edition)
    c_media_type = _clean_str(media_type)
    c_page_count = _clean_int(page_count)

    c_condition = _clean_str(condition)
    c_location = _clean_str(location)
    c_notes = _clean_str(notes)
    c_date_acquired = _clean_str(date_acquired)
    c_acquired_from = _clean_str(acquired_from)

    # Wrap partial-search text fields in % wildcards only if not None
    media_pattern = f"%{c_media_name}%" if c_media_name is not None else None
    notes_pattern = f"%{c_notes}%" if c_notes is not None else None

    input = [
        # Important
        media_pattern, media_pattern,
        c_person_name, c_person_name,
        c_category, c_category,
        c_isbn, c_isbn,
        c_series_name, c_series_name,
        c_volume, c_volume,
        # Publisher
        c_publisher_city, c_publisher_city,
        c_publisher_name, c_publisher_name,
        c_publishing_year, c_publishing_year,
        c_primary_language, c_primary_language,
        c_edition, c_edition,
        c_media_type, c_media_type,
        c_page_count, c_page_count,
        # Miscellaneous
        c_condition, c_condition,
        c_location, c_location,
        notes_pattern, notes_pattern,
        c_date_acquired, c_date_acquired,
        c_acquired_from, c_acquired_from,
    ]

    s = """
    SELECT DISTINCT
        i.item_id,
        p.media_name, 
        i.location, 
        i.condition, 
        i.notes
    FROM item i
        JOIN publication p ON i.publication_id = p.publication_id
        LEFT JOIN installment inst ON p.publication_id = inst.publication_id
        LEFT JOIN series s ON inst.series_id = s.series_id
        LEFT JOIN print pr ON p.publication_id = pr.publication_id
        LEFT JOIN work w ON pr.work_id = w.work_id
        LEFT JOIN classification cl ON w.work_id = cl.work_id
        LEFT JOIN category cat ON cl.category_id = cat.category_id
        LEFT JOIN publication_contributor pc ON p.publication_id = pc.publication_id
        LEFT JOIN work_contributor wc ON w.work_id = wc.work_id
        LEFT JOIN person_names pn ON pn.person_id IN (pc.person_id, wc.person_id)
    WHERE (%s::TEXT IS NULL OR p.media_name ILIKE %s)
      AND (%s::TEXT IS NULL OR pn.name = %s)
      AND (%s::TEXT IS NULL OR cat.category_name = %s)
      AND (%s::TEXT IS NULL OR p.isbn = %s)
      AND (%s::TEXT IS NULL OR s.series_name = %s)
      AND (%s::INT IS NULL OR inst.volume = %s)
      AND (%s::TEXT IS NULL OR p.publisher_city = %s)
      AND (%s::TEXT IS NULL OR p.publisher_name = %s)
      AND (%s::INT IS NULL OR p.publishing_year = %s)
      AND (%s::TEXT IS NULL OR p.primary_language = %s)
      AND (%s::INT IS NULL OR p.edition = %s)
      AND (%s::TEXT IS NULL OR p.media_type = %s)
      AND (%s::INT IS NULL OR p.page_count = %s)
      AND (%s::TEXT IS NULL OR i.condition = %s)
      AND (%s::TEXT IS NULL OR i.location = %s)
      AND (%s::TEXT IS NULL OR i.notes ILIKE %s)
      AND (%s::DATE IS NULL OR i.date_acquired = %s)
      AND (%s::TEXT IS NULL OR i.acquired_from = %s)
    ORDER BY p.media_name ASC;
    """

    return query(s, input)

def list_series(series_name: str | None = None,
                volume: int | None = None):
    # Clean inputs
    c_series_name = _clean_str(series_name)
    c_volume = _clean_int(volume)
    input = [c_series_name, c_volume, c_volume]
    s = """
    SELECT media_name, volume, location, condition, notes
    FROM item 
        JOIN publication USING (publication_id) 
        JOIN installment USING (publication_id) 
        JOIN series USING (series_id) 
    WHERE series_name = %s
        AND (%s::INT IS NULL OR volume = %s)
    """
    return query(s, input)

def get_item_works(item_id: str):
    # Clean inputs
    c_item_id = _clean_int(item_id)
    input = [c_item_id]
    s = """
    SELECT work_id, work_name
    FROM item 
        JOIN publication USING (publication_id) 
        JOIN print USING (publication_id) 
        JOIN work USING (work_id) 
    WHERE item_id = %s
    """
    return query(s, input)



def get_work_categories(work_id: str):
    # Clean inputs
    c_work_id = _clean_int(work_id)
    input = [c_work_id]
    s = """
    SELECT category_id, category_name
    FROM work  
        JOIN classification USING (work_id) 
        JOIN category USING (category_id)
    WHERE work_id = %s
    """
    return query(s, input, 0)


def append_category(work_id: int,
                    category_name: str,
                    description: str) -> int:

    category_name = _clean_str(category_name)
    description = _clean_str(description)

    def category_part(cur, match):

        def insert_category():
            s = """
                SELECT insert_category(%s, %s)
            """
            params = [category_name, description]
            cur.execute(s, params)

            result = cur.fetchone()[0]
            return result

        # Check whether category already exists
        s = """
            SELECT fetch_category(%s::TEXT, %s::REAL)
        """
        input = [category_name, match]
        cur.execute(s, input)
        result = cur.fetchone()

        if result[0]:
            return result[0]

        return insert_category()

    with pg.connect(**DB_CONFIG) as cn:  # noqa: SIM117
        with cn.cursor() as cur:

            category_id = category_part(
                cur=cur,
                match=0.8
            )
            s = """
                CALL insert_classification(%s, %s)
            """
            input = [category_id, work_id]
            cur.execute(s, input)
            return category_id



def remove_category(work_id: int,
                    category_name: str
                    ) -> int:

    c_category_name = _clean_str(category_name)
    input = [c_category_name]
    s = """
    SELECT category_id
    FROM category
    WHERE category_name = %s
    """
    category_result = query(s, input, 0)
    category_id = category_result[0][0]
    c_work_id = _clean_int(work_id)
    input = [c_work_id, category_id]
    s = """
    DELETE FROM classification
    WHERE work_id = %s AND category_id = %s
    """
    return query(s, input, 0)
    