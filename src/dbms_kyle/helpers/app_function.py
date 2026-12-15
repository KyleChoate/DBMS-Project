import sys

import psycopg as pg
import streamlit as st

from dbms_kyle.db_config import DB_CONFIG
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

                rows = cur.fetchall()

                return rows
    query_run(query, params)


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
