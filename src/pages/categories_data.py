import pandas as pd
import streamlit as st

from dbms_kyle.helpers.app import function

st.title("Categories Data")

# Most Common Categories
st.subheader("Most Common Categories")
minimum_authors = st.number_input(
    "Minimum Number of Authors",
    min_value=1,
    value=1
)
s = """
    SELECT
        c.category_name,
        COUNT(DISTINCT cl.work_id) AS work_count,
        COUNT(DISTINCT wc.person_id) AS author_count
    FROM classification cl
    JOIN category c
        ON cl.category_id = c.category_id
    LEFT JOIN work_contributor wc
        ON cl.work_id = wc.work_id
        AND LOWER(wc.role) = 'author'
    GROUP BY c.category_id, c.category_name
    HAVING COUNT(DISTINCT wc.person_id) >= %s
    ORDER BY
        work_count DESC,
        author_count DESC,
        c.category_name ASC;
"""
top_data = function.query(s, [minimum_authors])
if top_data:
    df = pd.DataFrame(
        top_data,
        columns=[
            "Category",
            "Number of Works",
            "Number of Authors"
        ]
    )
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No categories found matching the minimum author count.")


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
        works_list = function.query(s, input)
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