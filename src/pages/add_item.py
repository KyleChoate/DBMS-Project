import streamlit as st

from dbms_kyle.helpers import app_function, query


def get_series() -> list:
    series_name_insert, volume_insert, remove_button = st.columns([3, 2, 1])
    with series_name_insert:
        series = st.text_input(
            "Series Name"
        )
    with volume_insert:
        volume = st.text_input(
            "Series Volume (number)"
        )
    with remove_button:
        if st.button("Remove", key="remove_series"):
            st.session_state.series_enabled = False
            series, volume = None, None
            st.rerun()
    return series, volume



def get_contributors(contributors: list, key_prefix: str = "contrib") -> list:
    for key_index, contributor in enumerate(contributors):
        name_insert, role_insert, remove_button = st.columns([3, 2, 1])
        with name_insert:
            contributor["name"] = st.text_input(
                "Contributor Name",
                value=contributor["name"],
                key=f"{key_prefix}_name_{key_index}"
            )
        with role_insert:
            contributor["role"] = st.text_input(
                "Contributor Role",
                value=contributor["role"].title(),
                key=f"{key_prefix}_role_{key_index}"
            )
        with remove_button:
            if st.button("Remove", key=f"{key_prefix}_remove_{key_index}"):
                contributors.pop(key_index)
                st.rerun()

    if st.button("+ Add Contributor", key=f"{key_prefix}_add"):
        contributors.append({"name": "", "role": ""})
        st.rerun()
    return contributors


def get_works(single_work: bool = False) -> list:
    auto_media_name = st.session_state.get("media_name", "")
    if "works" not in st.session_state or not st.session_state.works:
        st.session_state.works = [
            {
                "work_name": auto_media_name,
                "work_contributors": []
            }
        ]
    if single_work:
        st.session_state.works = [st.session_state.works[0]]
        work = st.session_state.works[0]
        work["work_name"] = st.text_input(
            "Work Name",
            value=work["work_name"] or auto_media_name,
            key="single_work_name"
        )
        st.write("Work Contributors")
        st.caption("These are people affiliated with the creation of this work that aren't unique to publication (i.e. author)")
        work["work_contributors"] = get_contributors(
            work["work_contributors"],
            key_prefix="single_work_contrib"
        )
    else:
        for key_index, work in enumerate(st.session_state.works):
            work_name_insert, remove_button = st.columns([5, 1])
            with work_name_insert:
                work["work_name"] = st.text_input(
                    "Work Name",
                    value=work["work_name"],
                    key=f"work_name_{key_index}"
                )
            with remove_button:
                if st.button("Remove Work", key=f"remove_work_{key_index}"):
                    st.session_state.works.pop(key_index)
                    st.rerun()
            st.write("Work Contributors")
            work["work_contributors"] = get_contributors(
                work["work_contributors"],
                key_prefix=f"work_{key_index}_contrib"
            )
        if st.button("+ Add Work"):
            st.session_state.works.append(
                {"work_name": "", "work_contributors": []}
            )
            st.rerun()
    return list(st.session_state.works)


def get_categories(categories: list)->list:
    for key_index, category in enumerate(categories):
        category_name, remove_button = st.columns([4, 1])

        with category_name:
            category["name"] = st.text_input(
                "Category Name",
                value=category["name"].title(),
                key=f"category_{key_index}"
            )

        with remove_button:
            if st.button("Remove", key=f"remove_category_{key_index}"):
                categories.pop(key_index)
                st.rerun()

    if st.button("+ Add Category", key="category_add"):
        categories.append({"name": ""})
        st.rerun()

    return categories







# Streamlit UI
st.title("Add an Item to the Collection")
st.divider()
st.subheader("Specify Publication Info")


#
# Basic Info
#
basic_col1, basic_col2 = st.columns([1, 1])
with basic_col1:
    media_name = st.text_input("Item Name", key="media_name").title()
with basic_col2:
    isbn = st.text_input("ISBN (Optional)")

#
# Series
#
if "series_enabled" not in st.session_state:
    st.session_state.series_enabled = False

if st.button("Select a Book Series", use_container_width=True):
    st.session_state.series_enabled = True

series_name,volume = None, None
if st.session_state.series_enabled:
    series_name, volume = get_series()
    


#
# Item info
#
st.subheader("Specify Item Info")
item_col1, item_col2 = st.columns([1, 1])
with item_col1:
    condition = st.text_input("Condition (Optional)")
    location = st.text_input("Location (Optional)")
    notes = st.text_input("Notes (Optional)")
with item_col2:
    date_acquired = st.text_input("Date Acquired: MM/DD/YYYY (Optional)")
    acquired_from = st.text_input("Name of Donor (Optional)")



#
# Inserts works
#
st.subheader("Specify Works")
if "work_mode" not in st.session_state:
    st.session_state.work_mode = None

publication_is_work_button, publication_stores_works_button = st.columns([1, 1])
with publication_is_work_button:
    if st.button("Publication is the Work", use_container_width=True):
        st.session_state.work_mode = "single"
with publication_stores_works_button:
    if st.button("Publication Contains Multiple Works", use_container_width=True):
        st.session_state.work_mode = "multiple"
works = []
if st.session_state.work_mode == "single":
    works = get_works(single_work=True)
elif st.session_state.work_mode == "multiple":
    works = get_works(single_work=False)



#
# Publication Contributors (persisted in session_state)
#
st.subheader("Publication Contributors")
st.caption("These are people affiliated with this item's particular publication (i.e. editor, translator)")
if "publication_contributors" not in st.session_state:
    st.session_state.publication_contributors = []
publication_contributors = get_contributors(
    st.session_state.publication_contributors,
    key_prefix="pub_contrib"
)



#
# Categories
#
st.subheader("Select Categories")
st.caption("Apply categories to this item")

if "categories" not in st.session_state:
    st.session_state.categories = []

categories_dict = get_categories(st.session_state.categories)
categories = []
for category in categories_dict:
    name = category["name"].strip()
    if name:
        categories.append(name)


#
# Additional Info
#
st.subheader("Additional Information")

col1, col2 = st.columns([1, 1])
with col1:
    publisher_name = st.text_input("Publisher Name (Optional)")
    publisher_city = st.text_input("Publisher City (Optional)")
    publishing_year = st.text_input("Publishing Year (Optional)")
    edition = st.text_input("Edition (Optional)")
with col2:
    media_type = st.text_input("Media Type (Optional)")
    page_count = st.text_input("Page Count (Optional)")
    primary_language = st.text_input("Primary Language (Optional)")

st.divider()
st.subheader("Insert the Item Here")
insert_col1, insert_col2 = st.columns([1, 1])
with insert_col1:
    match = st.text_input("Match Type")
with insert_col2:
    st.write("How closely a contributor's name matches an existing person. Options are:\n* Lenient: 50% \n* Balanced: 75%\n* Strict: 100%")


if "item_inserted" not in st.session_state:
    st.session_state.item_inserted = False

if st.button(   # noqa: SIM102
        "Insert Work", 
        use_container_width=True,
        disabled=st.session_state.item_inserted):  
    if media_name and match is not None:

        item = app_function.gen_item_dictionary(
            # Publication
            media_name=media_name,
            isbn=isbn,
            publisher_city=publisher_city,
            publisher_name=publisher_name,
            publishing_year=publishing_year,
            primary_language=primary_language,
            edition=edition,
            media_type=media_type,
            page_count=page_count,

            # Item
            condition=condition,
            location=location,
            notes=notes,
            date_acquired=date_acquired,
            acquired_from=acquired_from,

            # Contributors and Works
            publication_contributors=publication_contributors,
            works=works,
            categories=categories,

            # Series
            series_name=series_name,
            volume=volume
        )

        app_function.add_item(item, match)

        st.session_state.item_inserted = True
        st.rerun()

if st.session_state.item_inserted == True:
    st.success("Item added!")