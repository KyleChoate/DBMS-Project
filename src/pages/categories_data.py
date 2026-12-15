import pandas as pd
import streamlit as st

from dbms_kyle.helpers.app import function

st.title("Categories Data")

# Most Common Categories
st.subheader("Most Common Categories")
s = """
    SELECT
        c.category_name,
        COUNT(*) AS work_count
    FROM classification cl
    JOIN category c
        ON cl.category_id = c.category_id
    GROUP BY c.category_name
    ORDER BY work_count DESC
    LIMIT 10
"""
top_data = function.query(s, [])
if top_data:
    df = pd.DataFrame(
        top_data,
        columns=["Category", "Number of Works"]
    )
    st.dataframe(df, use_container_width=True, hide_index=True)


# Search Works by Category
st.subheader("Search Works by Category")
category = st.text_input("Category Name")
if st.button("Search Category", use_container_width=True):
    if category.strip():
        st.subheader(f"Works: {category}")
        s = """
            SELECT
                work_id,
                work_name,
                media_name
            FROM classification
            JOIN category c USING (category_id)
            JOIN work w USING (work_id)
            JOIN print pr USING (work_id)
            JOIN publication p USING (publication_id)
            WHERE
                LOWER(c.category_name) = LOWER(%s) -- Not case-sensitive
            ORDER BY
                work_name,
                publishing_year;
        """
        input = [category.strip()]
        works_list = function.query(s)
        if works_list:
            df = pd.DataFrame(
                works_list,
                columns=[
                    "Work ID",
                    "Work",
                    "Publication"
                ]
            )
            st.dataframe(df)
        else:
            st.info("No works found with this category.")
    else:
        st.warning("Please enter a category name.")