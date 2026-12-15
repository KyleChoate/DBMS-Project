import pandas as pd
import streamlit as st

from dbms_kyle.helpers.app import function

# Streamlit UI
st.title("Find Books")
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

if st.button(   # noqa: SIM102
        "Search for Item", 
        use_container_width=True):  
    if media_name is not None:

        data = function.find_items(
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

        ## Display somehow
        df = pd.DataFrame(
            data, 
            columns=["Item Name", "Location", "Condition", "Notes"]
        )
        st.dataframe(df)

