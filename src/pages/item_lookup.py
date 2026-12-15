import pandas as pd
import streamlit as st

from dbms_kyle.helpers.app import function

# Streamlit UI
st.title("Item Lookup")
st.write("Look up text, and modify certain data")
st.divider()

#
# Search for items using parameters
#

# Important Information
st.subheader("Search for an Item")
st.caption("Key Information")
col1, col2 = st.columns([1, 1])
with col1:
    media_name = st.text_input("Media Name or Work Name")
    category = st.text_input("Category")
    series_name = st.text_input("Series Name")
with col2:
    person_name = st.text_input("Person Name")
    isbn = st.text_input("ISBN")
    volume = st.text_input("Volume in Series")

# Publisher Information
st.caption("Publisher Information")
pub_col1, pub_col2 = st.columns([1, 1])
with pub_col1:
    publisher_name = st.text_input("Publisher Name (Optional)")
    publisher_city = st.text_input("Publisher City (Optional)")
    publishing_year = st.text_input("Publishing Year (Optional)")
    edition = st.text_input("Edition (Optional)")
with pub_col2:
    media_type = st.text_input("Media Type (Optional)")
    page_count = st.text_input("Page Count (Optional)")
    primary_language = st.text_input("Primary Language (Optional)")

# Miscellaneous / Useless Stuff
st.caption("Miscellaneous Information")
misc_col1, misc_col2 = st.columns([1, 1])
with misc_col1:
    condition = st.text_input("Condition (Optional)")
    location = st.text_input("Location (Optional)")
    notes = st.text_input("Notes (Optional)")
with misc_col2:
    date_acquired = st.text_input("Date Acquired: MM/DD/YYYY (Optional)")
    acquired_from = st.text_input("Name of Donor (Optional)")

st.divider()
st.subheader("Search Here")

if "lookup_data" not in st.session_state:
    st.session_state.lookup_data = []

if st.button(   # noqa: SIM102
        "Search for Item", 
        use_container_width=True):  
    st.session_state.lookup_data = function.find_items(
        # Important
        media_name=media_name,
        person_name=person_name,
        category=category,
        isbn=isbn,
        series_name=series_name,
        volume=volume,
        # Publisher
        publisher_city=publisher_city,
        publisher_name=publisher_name,
        publishing_year=publishing_year,
        primary_language=primary_language,
        edition=edition,
        media_type=media_type,
        page_count=page_count,
        # Miscellaneous
        condition=condition,
        location=location,
        notes=notes,
        date_acquired=date_acquired,
        acquired_from=acquired_from
    )

if "selected_item_id" not in st.session_state:
    st.session_state.selected_item_id = None

if "selected_work_id" not in st.session_state:
    st.session_state.selected_work_id = None

if "categories" not in st.session_state:
    st.session_state.categories = []

if st.session_state.lookup_data:

    data = st.session_state.lookup_data
    st.write("Lookup Result:")
    # Display search results without item_id
    df = pd.DataFrame(
        [row[1:] for row in data],
        columns=["Item Name", "Location", "Condition", "Notes"]
    )

    st.dataframe(df)

    st.subheader("Edit Items")

    table_index = st.text_input("Select index in the table above")

    if table_index.strip().isdigit():

        table_index = int(table_index)

        if 0 <= table_index < len(data):

            item_id = data[table_index][0]

            st.session_state.selected_item_id = item_id

        else:
            st.warning("Invalid item index.")


if st.session_state.selected_item_id is not None:
    item_id = st.session_state.selected_item_id
    works = function.get_item_works(item_id)

    if len(works) > 1:
        st.subheader("Select a Work")
        # Display works without work_id
        works_df = pd.DataFrame(
            [row[1:] for row in works],
            columns=["Work Name"]  # Adjust if your query returns more columns
        )
        st.dataframe(works_df)
        work_index = st.text_input("Select work index")
        if work_index.strip().isdigit():
            work_index = int(work_index)
            if 0 <= work_index < len(works):
                work_id = works[work_index][0]
                st.session_state.selected_work_id = work_id
            else:
                st.warning("Invalid work index.")

    elif len(works) == 1:
        work_id = works[0][0]
        st.session_state.selected_work_id = work_id
    elif len(works) == 0:

        st.warning("No works are associated with this item. There is an insert error somewhere...")

if st.session_state.selected_work_id is not None:

    item_id = st.session_state.selected_item_id
    work_id = st.session_state.selected_work_id
    categories = function.get_work_categories(work_id)
    st.session_state.categories = categories
    st.subheader("Existing Categories")
    if categories:
        categories_df = pd.DataFrame(
            [row[1:] for row in categories],
            columns=["Category Name"]
        )
        st.dataframe(categories_df)
    else:
        st.info("No categories are currently associated with this work.")

    # List existing categories
    st.subheader("Insert a Category:")
    inset_col1, inset_col2 = st.columns([1, 1])
    with inset_col1:
        category_name = st.text_input("Type a category name",key="add_category_name")
    with inset_col2:
        description = st.text_input("Type a description of the category")
    if st.button("Add Category", use_container_width=True):
        if category_name.strip():
            function.append_category(
                work_id,
                category_name,
                description
            )
            st.success(f"Successfully added category: {category_name}")
            # Refresh categories after insertion
            st.session_state.categories = function.get_work_categories(work_id)
            st.rerun()
        else:
            st.warning("Please enter a category name")

    st.subheader("Remove a Category:")
    remove_col1, remove_col2 = st.columns([1, 1])
    with remove_col1:
        category_to_remove = st.text_input(
            "Type a category name",
            key="remove_category_name"
        )
    with remove_col2:
        remove_button = st.button(
            "Remove Category",
            use_container_width=True
        )

    if remove_button:
        if category_to_remove.strip():
            function.remove_category(
                work_id,
                category_to_remove
            )
            st.success(f"Successfully removed category: {category_to_remove}")
            st.session_state.categories = function.get_work_categories(work_id)
            st.rerun()
        else:
            st.warning("Please enter a category name.")