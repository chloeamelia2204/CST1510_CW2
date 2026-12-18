<div align="center">

# COVID-19 Data Explorer

**An interactive web application that emphasises data analysis and visualisation, allowing users to search, filter and manage COVID-19 data.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Live App](https://cst1510cw2git-zjgdpsd6ytutxs6ur8izkh.streamlit.app/Ask_AI) · [Demo Video](https://drive.google.com/file/d/1vBMNYkk1IasMzj5f4AzY0ukdesmyRXxY/view?usp=drive_link) · [Report a Bug](https://github.com/chloeamelia2204/CST1510_CW2/issues)

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

The app allows students or anyone interested in the pandemic data to interpret and compare the statistics about COVID-19 worldwide, which otherwise they could struggle to understand.

The app uses data from COVID-19 dataset, available at : https://disease.sh/v3/covid-19/countries, providing information about the different countries, continents, active and recovered cases as well as deaths.


## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords
- **SQLite database** – full CRUD using parameterised queries
- **Data page** – filters, metrics and charts built with Streamlit
- **Dashboard page** - Visualisations and Interactive Charts of the statistics
- **Manage page** - allows users to add, edit and delete records.
- **AI chat page** – ask questions about the data using *(Groq API)*
- **External data** – fetched and loaded automatically from *(disease.sh API - https://disease.sh/v3/covid-19/countries)*

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11 |
| Web app | Streamlit |
| Database | SQLite |
| Security | bcrypt, Streamlit secrets |
| Data | pandas, requests, Plotly Express |
| AI | Groq API (GPT-OSS 120B) |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com/chloeamelia2204/CST1510_CW2.git
cd your-repo
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data
python load_data.py                # load it into the database
streamlit run main.py
```

### Configuration

API keys are stored in `.streamlit/secrets.toml`. **Never commit this file.**

```toml
AI_API_KEY = "your-key-here"
```

## Usage

1. **Register** a new account and **log in**.
2. Open the **Data** page to explore, filter and chart the data.
3. Add, edit or delete records in **Manage**.
4. Open the **Ask AI** page to ask questions about the data.

<img src="docs/screenshot-login.png" alt="Login page" width="400"> <img src="docs/screenshot-chat.png" alt="Chat AI page" width="400">

## Project Structure

```text
CST1510_CW2/
├── main.py              # Streamlit entry point (login / home)
├── pages/
│   ├── 1_Data.py        # Data dashboard and CRUD
│   └── 2_Chat_AI.py     # AI chat assistant
├── app_model/
│   ├── db.py            # Database connection
│   ├── schema.py        # Table definitions
│   ├── users.py         # User registration and login
│   └── records.py       # CRUD functions for records
├── DATA/                # Raw data and SQLite file
├── fetch_data.py        # Downloads data from the source
├── load_data.py         # Cleans data and loads it into SQLite
├── .streamlit/
│   └── secrets.toml     # API keys (not committed)
├── requirements.txt
├── .gitignore
└── README.md
|__ docs/               # Projects screenshots
```

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- All SQL uses **parameterised queries** to prevent SQL injection.
- API keys are kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`.
- Protected pages check `st.session_state` and redirect logged-out users to the login page.

## Deployment (optional)

To deploy on **Streamlit Community Cloud**:

1. Push the repository to GitHub.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and select `main.py`.
3. Paste the contents of `secrets.toml` under *Settings → Secrets*.


## Author

ALLAS Chloé Marie Amélia· M01126339 · [GitHub](https://github.com/chloeamelia2204/CST1510_CW2)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** *disease.sh COVID-19 API https://disease.sh/v3/covid-19/countries*
- **Libraries:** [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/), [Plotly](https://plotly.com/python/), [requests](https://requests.readthedocs.io/)
- **Generative AI:** *ChatGPT: To research websites that would guide my understanding on how to change background colour. To help me understand some bugs that I encountered*

## References
- **Documentations:** MDN Web Docs (n.d.) <hex-color>. Available at: https://developer.mozilla.org/en-US/docs/Web/CSS/hex-color (Accessed: December 12)
Plotly (n.d.) Map configuration and styling. Available at: https://plotly.com/python/map-configuration/ (Accessed: December 12)
 Streamlit (n.d.) st.plotly_chart. Available at: https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart  (Accessed: December 12)
  Streamlit (n.d.) ‘st.markdown’. Streamlit Documentation. Available at: https://docs.streamlit.io/develop/api-reference/text/st.markdown (Accessed: December 12)