"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

#Question: Which continent had the highest number of covid-19 cases?

# Import streamlit for website creation and plotly.express for interactive charts and functions from app_model
import streamlit as st
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import session
import plotly.express as px

# Sets the page configuration
st.set_page_config(page_title="Dashboard", layout="wide")
# set the style for background and sidebar colours
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(
            135deg,
            #F1DDE0,
            #A64C61,
            #D28B96,
            #702B40,
            #FFBB94,
            #DC586D,
            #F88F22);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #F59E51,
            #F28B2C,
            #FFD9A3);
        color: white;
    }

    h1, h2, h3 {
        color: #17324D;
    }
    </style>
""", unsafe_allow_html=True)

session.require_login() # calls the login function to check if user is logged in

st.title("Dashboard Insights")
# Displays the introduction to the page using markdown
st.markdown(
    "<p style='font-size:17px; color:#17324D;'>"
    "Explore COVID-19 statistics through interactive charts and data insights."
    "</p>",
    unsafe_allow_html=True
)

st.write("")

conn = connect_database()
df = get_all_records(conn) # retrieves all the records from the database
conn.close()

# Checks whether the database is empty
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what numerical column to visualise
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]
if not number_columns:
    st.error("No numerical columns available for visualisation.")
    st.stop()
# Allows the user to select a value and a category and to filter the records
category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
#Creates a multiple selection widget in the sidebar
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

# Check whether there are records left after applying the filters
if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
# Use the covid 19 data from the databse to display statistics on the dashboard
c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Total Rows", f"{len(df):,}")

with c2:
    st.metric(f"Total {value}", f"{df[value].sum():,.0f}")

with c3:
    st.metric(f"Highest {value}", f"{df[value].max():,.0f}")


# Top 5 Countries by total cases
# Checks if country and totalCases columns exist
if "country" in df.columns and "totalCases" in df.columns:

    st.subheader("Top 5 Countries by COVID-19 Cases")
    # Grouping the top 5 countries and their total cases
    top_countries = (
        df.groupby("country")["totalCases"]
        .sum()
        .nlargest(5)
        .reset_index()
    )
    # Creates the bar chart
    fig = px.bar(
        top_countries,
        x="country",
        y="totalCases",
        title="Top 5 Countries by Total Cases"
    )

    fig.update_traces(
        marker_color="#F9E37A",
        marker_line_color="#E0AA3E",
        marker_line_width=1
    )

    fig.update_layout(
        plot_bgcolor="#FFF8E7",
        font=dict(
    color="#222222"
),
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(tickfont=dict(color="#0E0D0D")),
        yaxis=dict(tickfont=dict(color="#090909"))
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("Country or totalCases column not found.")


# Continent comparison
st.subheader("COVID-19 Cases by Continent")
# Checks if the columns exist
if "continent" in df.columns and "totalCases" in df.columns:

    continent_data = (
        df.groupby("continent")["totalCases"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        continent_data,
        x="continent",
        y="totalCases",
        color="totalCases",
        color_continuous_scale=[
            "#F9E37A", "#F6E073", "#F0D96C", "#E0AA3E"
        ]
    )

    fig.update_layout(
        plot_bgcolor="#FFF8E7",
        paper_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("Sorry, required columns not found.")

# Highest and lowest statistics
st.subheader("Highest and Lowest COVID-19 Cases")

if "country" in df.columns and "totalCases" in df.columns:
    # Returns thw indexes of the countries with highest and lowest total cases
    highest = df.loc[df["totalCases"].idxmax()]
    lowest = df.loc[df["totalCases"].idxmin()]

    col1, col2 = st.columns(2)
    # Gives back the countries matching these indexes
    with col1:
        st.metric("Highest Cases", f"{highest['totalCases']:,.0f}")
        st.write(f"Country: {highest['country']}")

    with col2:
        st.metric("Lowest Cases", f"{lowest['totalCases']:,.0f}")
        st.write(f"Country: {lowest['country']}")

else:
    st.warning("Required columns not found.")

# INTERACTIVE VISUALISATION

st.subheader("Explore the Data")

# Colour palette
palette = [
    "#176B68",
    "#35A7A0",
    "#8CCFC1",
    "#F2C14E",
    "#E76F51"
]

# Graph controls
col1, col2 = st.columns(2)
# Allows the user to choose which graph type they want
with col1:
    chart_type = st.selectbox(
        "Choose graph type",
        [
            "Bar Chart",
            "Horizontal Bar Chart",
            "Pie Chart",
            "Donut Chart",
            "Line Chart",
            "Scatter Plot",
            "3D Scatter Plot"
        ]
    )
# Allows the user to choose the colour they want for their graph
with col2:
    chart_colour = st.selectbox(
        "Choose graph colour",
        ["Teal", "Sunset", "Ocean", "Earth"]
    )

# Colour options
colour_options = {
    "Teal": ["#176B68", "#35A7A0", "#8CCFC1", "#F2C14E"],
    "Sunset": ["#702B40", "#A64C61", "#DC586D", "#FFBB94"],
    "Ocean": ["#17324D", "#216A85", "#4E8EA2", "#A6D6E8"],
    "Earth": ["#3D4A2F", "#66845B", "#A4B17B", "#D6C58A"]
}

selected_palette = colour_options[chart_colour]

# AXIS SELECTION

#Checks the graph type
if chart_type in ["Scatter Plot", "3D Scatter Plot"]:

    available_x = number_columns
    available_y = number_columns

else:

    available_x = text_columns
    available_y = number_columns

col1, col2 = st.columns(2)

with col1:
    x_axis = st.selectbox(
        "Select X-axis",
        available_x,
        key="graph_x"
    )

with col2:
    y_axis = st.selectbox(
        "Select Y-axis",
        available_y,
        key="graph_y"
    )
# prepare GRAPH Data

graph_df = df.copy() # creates copy of filtered dataframe

# GRAPH GENERATION

if chart_type == "Bar Chart":

    fig = px.bar(
        graph_df,
        x=x_axis,
        y=y_axis,
        color=x_axis,
        color_discrete_sequence=selected_palette,
        title=f"{y_axis} by {x_axis}"
    )

elif chart_type == "Horizontal Bar Chart":

    fig = px.bar(
        graph_df,
        x=y_axis,
        y=x_axis,
        orientation="h",
        color=x_axis,
        color_discrete_sequence=selected_palette,
        title=f"{y_axis} by {x_axis}"
    )

elif chart_type in ["Pie Chart", "Donut Chart"]:

    pie_df = graph_df.groupby(x_axis)[y_axis].sum().reset_index()

    fig = px.pie(
        pie_df,
        names=x_axis,
        values=y_axis,
        hole=0.55 if chart_type == "Donut Chart" else 0,
        color_discrete_sequence=selected_palette,
        title=f"{y_axis} distribution by {x_axis}"
    )

elif chart_type == "Line Chart":

    fig = px.line(
        graph_df,
        x=x_axis,
        y=y_axis,
        markers=True,
        title=f"{y_axis} by {x_axis}"
    )

    fig.update_traces(
        line_color=selected_palette[0],
        line_width=3
    )

elif chart_type == "Scatter Plot":

    fig = px.scatter(
        graph_df,
        x=x_axis,
        y=y_axis,
        color=y_axis,
        color_continuous_scale=selected_palette,
        title=f"{y_axis} vs {x_axis}"
    )

elif chart_type == "3D Scatter Plot":

    available_z = [
        c for c in number_columns
        if c not in [x_axis, y_axis]
    ]

    if available_z:

        z_axis = st.selectbox(
            "Select Z-axis",
            available_z,
            key="graph_z"
        )

        fig = px.scatter_3d(
            graph_df,
            x=x_axis,
            y=y_axis,
            z=z_axis,
            color=z_axis,
            color_continuous_scale=selected_palette,
            title=f"3D comparison of {x_axis}, {y_axis} and {z_axis}"
        )

    else:
        st.warning("Choose three different numerical columns.")
        st.stop()

# GRAPH APPEARANCE

fig.update_layout(
    plot_bgcolor="#FFF8E7",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#702B40"),
    title_font=dict(size=20, color="#702B40"),
    margin=dict(l=30, r=30, t=60, b=30)
)

st.plotly_chart(fig, use_container_width=True)