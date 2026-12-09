# Crop Rotation Memory Loss Detector

A beginner-friendly RMIPR project built with Python, Streamlit and SQLite.

## Features included

1. Farmer and field registration.
2. Duplicate farmer/field prevention.
3. Crop cultivation records by year and season.
4. Duplicate crop-record prevention for the same field, year and season.
5. Stored crop-history table and CSV export.
6. Missing calendar-year detection between the first and last recorded years for each field.
7. Farmer explanations for missing years:
   - Forgot to record the crop
   - Land was left fallow
   - Don't remember
8. Saved farmer explanations in SQLite, with the ability to update an explanation.
9. Dashboard metrics for total fields, crop records and unexplained missing records.
10. Basic rotation analysis, repeated-crop warning, crop-family suggestion and a crop-record chart.

## Requirements

- Windows 10/11
- Python 3.10 or newer
- Internet connection for the first installation (to install Python packages)

## Run on Windows

### Easiest method
Double-click `run_app.bat`. It creates a virtual environment, installs requirements and launches the app.

### Manual method
Open PowerShell in this folder and run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell blocks activation, use Command Prompt or run:

```powershell
venv\Scripts\activate.bat
```

Then run:

```powershell
python -m streamlit run app.py
```

The app opens in a browser, usually at `http://localhost:8501`.

## Database

The SQLite database file `crop_rotation.db` is created automatically the first time the app runs. It stores:

- `fields`
- `crop_records`
- `farmer_confirmations`

Do not delete this file if you want to keep the data entered in the application. Back it up before moving or replacing the project folder.

## How missing-year detection works

For each field, the app checks the calendar years between its earliest and latest recorded crop years. If a year has no crop record, it is displayed as a gap. The farmer can save an explanation for that year. The dashboard's Missing Records metric counts gaps that do not yet have an explanation.

A gap with a saved explanation remains visible in the gap report as an explained gap. For example, “Land was left fallow” is retained as the farmer's explanation rather than being treated as a crop record.

## Important project limitation

The crop suggestions are simple educational rules based on broad crop families. They are not a validated agricultural recommendation system. Actual crop planning depends on soil, rainfall, irrigation, climate, local varieties, pests, and regional agricultural guidance.

## Project files

- `app.py` — Streamlit interface and application flow
- `database.py` — SQLite setup and database operations
- `detection.py` — missing-year detection and repeated-crop checks
- `confirmation.py` — farmer response options
- `analytics.py` — chart data and basic rotation suggestions
- `requirements.txt` — Python dependencies
- `run_app.bat` — Windows setup and launch helper
