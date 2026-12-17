"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

#Import libraries for dataframes and website creation
import pandas as pd
import streamlit as st
# Import functions from app_model
from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import session

# Sets the page configuration
st.set_page_config(page_title="Manage COVID-19 DATA", layout="wide")

# Customise the colours for background, sidebar, main headings and sidebar texts
st.markdown("""
    <style>
    /* Main page background */
    .stApp {
        background: linear-gradient(
            135deg,
            #F0EDE4,
            #C3CA92,
            #A4B17B,
            #859864,
            #ECF39E
        );
    }

    /* Sidebar background */
    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #FFEFB3,
            #F2E6B3,
            #BB9457,
            #AB7843
        );
    }

    /* Sidebar text */
    [data-testid="stSidebar"] * {
        color: #3D3528;
    }

    /* Main headings */
    h1, h2, h3 {
        color: #3D4A2F;
    }

    </style>
""", unsafe_allow_html=True)

session.require_login() # calls the function to check if user has logged in

st.title("Manage the data")
conn = connect_database()

df = get_all_records(conn) # retrieves the data from the database

# Interactive summary cards including the total records, total continents and total countries
total_records = len(df)
total_countries = df["country"].nunique()
total_continents = df["continent"].nunique()

# Customises the colour and content colour for the summary cards and the box appearance
st.markdown("""
<style>

/* Summary card design */
.summary-card {
    padding: 25px;
    border-radius: 18px;
    text-align: center;
    color: #FFFFFF;
    min-height: 145px;
    box-shadow: 0 5px 15px rgba(61, 74, 47, 0.2);
    transition: all 0.3s ease;
    cursor: pointer;
}

/* Hover animation */
.summary-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 12px 25px rgba(61, 74, 47, 0.3);
}

/* Green and olive gradients */
.card-one {
    background: linear-gradient(135deg, #3D5635, #71864B);
}

.card-two {
    background: linear-gradient(135deg, #75864A, #A4B17B);
}

.card-three {
    background: linear-gradient(135deg, #52643B, #879653);
}

/* Icons */
.card-icon {
    font-size: 32px;
    margin-bottom: 8px;
}

/* Titles */
.card-title {
    font-size: 15px;
}

/* Numbers */
.card-value {
    font-size: 32px;
    font-weight: bold;
    margin-top: 5px;
}

</style>
""", unsafe_allow_html=True)


col1, col2, col3 = st.columns(3)
# Creating the 3 columns to display the 3 summary cards
with col1:
    st.markdown(f"""
    <div class="summary-card card-one">
        <div class="card-icon">📊</div>
        <div class="card-title">Total Records</div>
        <div class="card-value">{total_records:,}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="summary-card card-two">
        <div class="card-icon">🌍</div>
        <div class="card-title">Total Countries</div>
        <div class="card-value">{total_countries:,}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="summary-card card-three">
        <div class="card-icon">🗺️</div>
        <div class="card-title">Total Continents</div>
        <div class="card-value">{total_continents:,}</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# Checks if the database is empty
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

columns = get_columns(conn)

# Search records
st.subheader("🔍 Search Records")

search_country = st.text_input(
    "Search by country",
    placeholder="Enter a country name..."
)
# filters the revord based on the country entered
if search_country:
    filtered_df = df[
        df["country"].astype(str).str.contains(
            search_country,
            case=False,
            na=False
        )
    ]
    # Checks if the search had any results
    if not filtered_df.empty:
        st.dataframe(filtered_df, use_container_width=True)
    else:
        st.warning("No matching country found.")


# Download records
st.subheader("📥 Export Records")

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV",
    data=csv,
    file_name="covid19_records.csv",
    mime="text/csv")


# Checks which of the database columns contain numerical values
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}
# Creates the 3 tabs to add, edit and delete rows
add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

# Create a form that allows users to add new records to the database
with add_tab:
    with st.form("add_form"):
        values = {}
        for column in columns:
            if is_number[column]:
                values[column] = st.number_input(column, min_value=0.0, value = 0.0)
            else:
                values[column] = st.text_input(column)
        if st.form_submit_button("Add row"):
            add_record(conn, values)
            st.session_state["row_added"] = True
            st.rerun()

        if st.session_state.pop("row_added", False):
            st.success("Row added successfully!")

# Allow users to select the record ID and database column they want to edit
with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
# Display current value
if row_id in df["row_id"].values:
    current_value = df.loc[df["row_id"] == row_id, column].iloc[0]
    st.info(f"Current value: {current_value}")

    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        if update_record(conn, int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

# Allow users to enter the ID of the record they want to delete
with delete_tab:
    
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
# Preview record before deletion
if delete_id in df["row_id"].values:
    record = df.loc[df["row_id"] == delete_id].iloc[0]

    st.warning(
        f"You are about to delete the record for: {record['country']}"
    )
    
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete row", disabled=not sure):
        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()