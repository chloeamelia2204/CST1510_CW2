"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

#Import libraries for creation of website, interactive graphs and import functions from app_model folder
import streamlit as st
import plotly.express as px
from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import session

# Set the page configuration with a title and the page use the full page width
st.set_page_config(page_title="COVID- 19 Data", layout="wide")

#Customising appearance using CSS to style the background, headings and sidebar 
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(
            135deg,
            #C7E5F2,
            #4E8EA2,
            #EEF3F8,
            #65A7C2,
            #216A85,
            #093F52,
            #65A7C2);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #DCEAF5,
            #0F8C8C,
            #A6D6C9,
            #46DFB1);
        color: white;
    }

    h1, h2, h3 {
        color: #17324D;
    }
    </style>
""", unsafe_allow_html=True)


session.require_login() # calls the function to prevent those who are not logged in from accessing the data page
# Displays the page title and description
st.title("Covid-19 Data")
st.write( " This page allows you to explore the COVID-19 records of different countries."
         " You can search, filter and sort data to find the specific information.")
conn = connect_database()

# Retrieves the data and handles the errors
try:
    df = get_all_records(conn)
    map_df = df.copy() # Creates a separate copy for the map
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# Search and Filters

st.subheader("Search and Filters")

#Creates a section that can expand to show the search and filter options
with st.expander("Open Search and Filter Options", expanded=True):

    col1, col2 = st.columns(2)
    #User can select which column they want to search
    with col1:
        search_column = st.selectbox(
            "Search in column",
            get_columns(conn)
        )
    # User can enter the value they want to search for
    with col2:
        search_text = st.text_input(
            "Search for a country or value"
        )
    # Search the column that has been selected
    if search_text:
        df = search_records(conn, search_column, search_text)

    st.markdown("#### Filter Records") # the subheading of the filter records

    #Checks if the search returned any records
    if df.empty:
        st.warning("No records found. Try changing your search or filters.")
        st.stop()

    col1, col2 = st.columns(2)
    # Create two columns for the continent and country filters.
    with col1:
        continents = ["All"] + sorted(df["continent"].dropna().unique().tolist())

        selected_continent = st.selectbox(
            "Select Continent",
            continents
        )

    with col2:
        countries = ["All"] + sorted(df["country"].dropna().unique().tolist())

        selected_country = st.selectbox(
            "Select Country",
            countries
        )
    # Filters the records according to the selected continent
    if selected_continent != "All":
        df = df[df["continent"] == selected_continent]
    # Checks whether any of the records match the selecetd continent
    if df.empty:
        st.warning("No records match your selected filters.")
        st.stop()
    # If selection is not all, only the selected country will remain
    if selected_country != "All":
        df = df[df["country"] == selected_country]

    col1, col2 = st.columns(2)
    # Creating 2 columns to get the min and max value for total cases and deaths
    with col1:
        min_cases = int(df["totalCases"].min())
        max_cases = int(df["totalCases"].max())
        # Allow users to select a range of total COVID-19 cases.
        if min_cases < max_cases:
            cases_range = st.slider(
              "Total Cases",
               min_value=min_cases,
               max_value=max_cases,
               value=(min_cases, max_cases)
            )
        else:
            cases_range = (min_cases, max_cases)
            st.caption("Only one case value available.") #  Handles the situation when min and max value are equal

    with col2:
        min_deaths = int(df["deaths"].min())
        max_deaths = int(df["deaths"].max())
        # Allow users to select a range of deaths using a slidebar
        if min_deaths < max_deaths:
            deaths_range = st.slider(
                "Deaths",
                min_value=min_deaths,
                max_value=max_deaths,
                value=(min_deaths, max_deaths)
            )
        else:
            deaths_range = (min_deaths, max_deaths)
            st.caption("Only one death value available.")

    # Filters the records based on the ranges that have been selected for cases and deaths
    df = df[
        df["totalCases"].between(*cases_range) &
        df["deaths"].between(*deaths_range)
    ]
    # Checks if any records remained after applying the filters
    if df.empty:
        st.warning("No records available after applying filters.")
        st.stop()


# Sorting
# Create two columns for sorting options
col1, col2 = st.columns(2)
# Allow users to select which column they want to sort
with col1:
    sort_column = st.selectbox("Sort by", df.columns)
# Allow users to choose the sorting order
with col2:
    sort_order = st.selectbox(
        "Sort order",
        ["Largest first", "Smallest first"]
    )

df = df.sort_values(
    sort_column,
    ascending=(sort_order == "Smallest first")
)

# Data Overview

st.subheader("Data Overview")
# Creates 4 columns that each display a different statistics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Records", len(df))

with col2:
    st.metric("Countries", df["country"].nunique())

with col3:
    st.metric("Continents", df["continent"].nunique())

with col4:
    st.metric("Data Columns", len(df.columns))

# Data Records

st.subheader("COVID-19 Data Records")
#Displays the number of filtered records
st.caption(f"Displaying {len(df):,} of {count_records(conn):,} records")
# Displays the dataframe in an interactive table
st.dataframe(
    df,
    hide_index=True,
    use_container_width=True,
    height=450
)

# Download Data
#converts the dataframe to a CSV file
csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Data as CSV",
    data=csv,
    file_name="covid19_data.csv",
    mime="text/csv"
)

# World Map of covid 19 cases
st.subheader("COVID-19 Cases Around the World")

map_df = map_df[map_df["totalCases"] > 0]
#Creates the map and displays the statistics as well
fig_map = px.scatter_geo(
    map_df,
    locations="country",
    locationmode="country names",
    size="totalCases",
    color="totalCases",
    hover_name="country",
    hover_data=[
        "totalCases",
        "deaths",
        "recoveredPatient",
        "activeCases"
    ],
    projection="natural earth",
    color_continuous_scale=[
        "#F9E37A",
        "#F6E073",
        "#F0D96C",
        "#E0AA3E"
    ],
    size_max=30
)

# Customising the land ocenan and country colours
fig_map.update_layout(
    geo=dict(
        showland=True,
        landcolor="#FFF8E7",
        showocean=True,
        oceancolor="#F2E8E3",
        showcountries=True,
        countrycolor="#D8C7B5"
    ),
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#17324D"),
    margin=dict(l=0, r=0, t=30, b=0)
)

st.plotly_chart(fig_map, use_container_width=True)

conn.close()
