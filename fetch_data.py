"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Run it:  python fetch_data.py
"""


from pathlib import Path # Imported for working with files and folder paths

import pandas as pd # Used to manipulate datas and analyse them
import requests # Used to send an HTTP request



URL = "https://disease.sh/v3/covid-19/countries" #The API endpoint
PARAMS = {} # Empty dict, No additional parameters
RECORDS_KEY = None                # the key that holds the list of records (None if the reply is already a list)

#Renaming API columns 
RENAME = {"cases":"totalCases", "recovered": "recoveredPatient", "active": "activeCases"}                       # ugly column name -> short column name
KEEP = ["country","continent", "totalCases", "deaths", "population", "recoveredPatient", "activeCases"]                         # the columns you want, e.g. ["country", "continent", "cases"]
MUST_HAVE = ["country","totalCases"]                    # drop any row that is empty in these columns

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv" # Shows us the location where the raw csv file is going to be saved




def get_data(url, params):
    """Ask the API for data. Returns the JSON reply, or None if something went wrong."""
    try: # Executes the code below and handle an error if it happens
        response = requests.get(url, params=params, timeout=15) # sends a request for data from an API with a timeout of 15s
        response.raise_for_status()          # turns 404, 500 ... into an error
        return response.json() # Returns the response in JSON format
    except requests.RequestException as error: #Handles the error instead of crashing
        print("Could not get the data:", error) # Displays the error message
        return None

def make_table(data, records_key): # function that converts our data retrieved from the API into a DATAFRAME
    """Turn the JSON reply into a pandas table."""
    records = data[records_key] if records_key else data
    return pd.json_normalize(records, sep="_")      # nested {"a": {"b": 1}} becomes column a_b


def tidy_data(df):
    """Rename, keep and clean the columns."""
    df = df.rename(columns=RENAME)
    # Extra cleaning for your own data can go here (the earthquake example in Step 5 shows two lines).
    df = df[KEEP]
    df = df.dropna(subset=MUST_HAVE) # Removes rows with missing values in the must have columns
    return df


def save_data(df, path):
    """Save the table as a CSV file."""
    path.parent.mkdir(exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")

# Checks if the python file being runned is being run directly or imported to other python files
if __name__ == "__main__": # Code will run if file is executed directly
    data = get_data(URL, PARAMS) # Retrieves data from API
    if data is not None: # Checks if request succeeded
        table = make_table(data, RECORDS_KEY)
        table = tidy_data(table)
        print(table.head())
        save_data(table, RAW_FILE)
