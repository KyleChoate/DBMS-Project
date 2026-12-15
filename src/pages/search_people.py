import streamlit as st

from dbms_kyle.helpers import query

# Streamlit UI
st.title("Alternative Names")

search_name = st.text_input("Get all the various names a person is credited as")

if search_name is not None:
    q = """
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

    params = (search_name,)

    rows = query.run(q, params=params)

    st.dataframe(rows)
else:
    st.write("Enter a name to search.")