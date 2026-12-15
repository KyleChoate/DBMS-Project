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
st.title("Author Statistics")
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
            st.success(f"Successfully updated the biography for {biography_name}.")
        else:
            st.warning(f"No person was found with the name {biography_name}.")
    else:
        st.warning("Enter both a name and a biography.")