import pandas as pd
import streamlit as st

from dbms_kyle.helpers.app.function import query

# Alternative Names
st.title("Alternative Names")
search_name = st.text_input("Get all the various names a person is credited as")
if search_name is not None:
    s = """
        WITH get_person_id AS
        (
            SELECT person_id
            FROM person_names
            WHERE name = %s
            LIMIT 1
        )
        SELECT name
        FROM person_names
            JOIN get_person_id USING (person_id)
    """
    input = [search_name]
    rows = query(s, input)
    if rows:
        st.dataframe(rows)
else:
    st.write("Enter a name to search.")

# Person Statistics
st.subheader("Author Statistics")
search_name = st.text_input("Get statistics on an author (must have 'Author' as a role to count)")
if search_name is not None:
    s = """
    -- Get the person_id of whoever we're searching
    WITH selected_person AS (
        SELECT DISTINCT person_id
        FROM person_names
        WHERE name = %s
    ),
    -- Get info about person's statistics
    work_stats AS (
        SELECT
            COUNT(DISTINCT work_id) AS total_works
        FROM work_contributor
        JOIN selected_person USING (person_id)
        WHERE role = 'Author'
    )
    SELECT
        primary_name,
        biography,
        total_works
    FROM selected_person
    JOIN person USING (person_id)
    CROSS JOIN work_stats
    """
    input = [search_name]
    data = query(s, input, 0)
    if data:
        df = pd.DataFrame(
            data, 
            columns=["Author Name", "Biography", "Total Works"]
        )
        st.dataframe(df)
else:
    st.write("Enter a name to search.")

# Biography stuff
st.divider()
st.subheader("Set Biography")

biography_name = st.text_input(
    "Update the biography of a person",
    key="bio_name"
)

biography = st.text_area("Type a biography")

if st.button("Update Biography"):

    if biography_name.strip() and biography.strip():

        s = """
            UPDATE person
            SET biography = %s
            WHERE person_id IN (
                SELECT person_id
                FROM person_names
                WHERE name = %s
            )
        """

        bio_input = [biography, biography_name]
        bio_data = query(s, bio_input, 0)

        if bio_data > 0:
            st.session_state["success_message"] = (
                f"Successfully updated the biography for {biography_name}."
            )
            st.rerun()

        else:
            st.warning(
                f"No person was found with the name {biography_name}."
            )

    else:
        st.warning("Enter both a name and a biography.")


# Display success message underneath the button
if "success_message" in st.session_state:
    st.success(st.session_state["success_message"])
    del st.session_state["success_message"]




st.divider()
# Search Authors by Category
st.subheader("Search Authors by Category")

col1, col2 = st.columns(2)

with col1:
    search_category = st.text_input("Enter a Category")

with col2:
    minimum_works = st.number_input(
        "Minimum Number of Works",
        min_value=1,
        value=3
    )

if st.button("Search Authors", use_container_width=True):
    if search_category.strip():
        s = """
            WITH genre_authors AS (
                SELECT
                    person_id,
                    primary_name,
                    COUNT(DISTINCT work_id) AS num_works
                FROM category
                JOIN classification USING (category_id)
                JOIN work USING (work_id)
                JOIN work_contributor USING (work_id)
                JOIN person USING (person_id)
                WHERE
                    LOWER(category_name) = LOWER(%s)
                    AND LOWER(role) = 'author'
                GROUP BY person_id, primary_name
                HAVING COUNT(DISTINCT work_id) >= %s
            )
            SELECT
                primary_name,
                num_works
            FROM genre_authors
            ORDER BY
                num_works DESC,
                primary_name ASC;
        """
        input = [
            search_category.strip(),
            minimum_works
        ]
        data = query(s, input)
        if data:
            df = pd.DataFrame(
                data,
                columns=["Author Name", "Number of Works"]
            )
            st.metric("Authors Found", len(df))
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info(
                f"No authors found for category '{search_category}' "
                f"with at least {minimum_works} works."
            )
    else:
        st.warning("Please enter a category.")