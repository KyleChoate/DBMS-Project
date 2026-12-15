import pandas as pd
import streamlit as st

from dbms_kyle.helpers.app import function

# Streamlit UI
st.title("Search Series")
st.subheader("List of Series")
s = """
    SELECT series_name, COUNT(*)
    FROM series
        JOIN installment USING (series_id)
    GROUP BY series_id, series_name

"""
input = []
data = function.query(s, input)
## Display somehow
df = pd.DataFrame(
    data, 
    columns=["Series Name", "Number of Volumes"]
)
st.dataframe(df)

#
# Search for items using parameters
#

# Important Information
st.subheader("Search for Items in a Series")
st.caption("Type in series info below")
col1, col2 = st.columns([1, 1])
with col1:
    series_name = st.text_input("Series Name")
with col2:
    volume = st.text_input("Volume")


if st.button(   # noqa: SIM102
        "Search for Item", 
        use_container_width=True):  
    if series_name is not None:

        data = function.list_series(
            series_name=series_name,
            volume=volume
        )

        ## Display somehow
        df = pd.DataFrame(
            data, 
            columns=["Item Name", "Volume", "Location", "Condition", "Notes"]
        )
        st.dataframe(df)

