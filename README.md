# LNCT AI Digital Twin for Smart Campus — Starter

This is a 7-day prototype starter. It currently uses illustrative sample data, not verified live LNCT occupancy.

## Run on Mac
1. Open Terminal and move into this folder:
   `cd ~/Downloads/LNCT_Digital_Twin` (adjust if you extracted elsewhere)
2. Create and activate a virtual environment:
   `python3 -m venv .venv`
   `source .venv/bin/activate`
3. Install packages:
   `pip install -r requirements.txt`
4. Start the app:
   `streamlit run app.py`

## Included
- Campus area sample CSV
- Streamlit occupancy dashboard
- Occupancy status/alert logic
- SQLite database initialization module

## Important
Replace sample values with authorized, measured campus data before presenting occupancy as real.
