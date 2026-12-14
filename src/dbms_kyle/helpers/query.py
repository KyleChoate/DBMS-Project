import psycopg as pg
import streamlit as st

from dbms_kyle.db_config import DB_CONFIG


@st.cache_data(ttl=600)
def run(query, params=None):
    with pg.connect(**DB_CONFIG) as cn:  # noqa: SIM117
        with cn.cursor() as cur:
            cur.execute(query, params)

            rows = cur.fetchall()

            return rows