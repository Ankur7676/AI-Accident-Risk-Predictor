# AI-Powered Accident Risk Predictor

Road-safety app that estimates accident risk for routes and driving conditions. It has a Streamlit interface, a FastAPI backend, and models built with scikit-learn and XGBoost.

## Modules

| Area | Modules in the Streamlit app |
|---|---|
| Routes | Route risk analysis, route analyzer, road condition map |
| Conditions | Weather hazard radar, combined weather and road risk |
| Driver and vehicle | Fatigue predictor, driver profile, vehicle telemetry |
| Incidents | Accident reporting, event impact, hotspot predictor, emergency response |
| Other | Safe parking, live analytics, model insights, system monitor, accessibility mode |

Some modules score risk with rules or fall back to simulated data when a model or external service is unavailable. Treat results as indicative, not as safety advice.

## Project layout

| Path | Contents |
|---|---|
| `streamlit_app.py` | Main web app |
| `Backend/` | FastAPI service, one router per feature |
| `api/` | Small Flask API for geocoding, routing and risk |
| `db/` | PostgreSQL schema and connection helper |
| `models/` | Training and prediction scripts |
| `utils/` | Geocoding, routing and spatial lookup |
| `train_all_datasets_pipeline.py` | Combined training pipeline |

## Setup

Requires Python 3.11.

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
pip install -r requirements.txt google-genai
```

Copy `.env.example` to `.env` and fill in your own values.

| Variable | Purpose |
|---|---|
| `DATABASE_URL` or `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` | PostgreSQL connection. The app has a SQLite fallback. |
| `OPENROUTE_KEY` | OpenRouteService routing |
| `TOMTOM_API_KEY` | TomTom services |
| `GEMINI_API_KEY` | In-app AI chat |

## Run

Web app:

```powershell
streamlit run streamlit_app.py
```

Backend (from the `Backend` folder, after `pip install -r requirements.txt` there):

```powershell
uvicorn app:app --reload --port 8000
```

API docs are then at `http://localhost:8000/docs`. The backend loads every model file at startup, including `breakpoints_model.pkl` and `parking_safety_model.pkl`. Add them to `Backend/models/` if they are missing.

## Data and models

Datasets and trained model files are not part of the repository because of their size. The training scripts expect CSV files in `data/`, including the US Accidents dataset (`US_Accidents_March23.csv`). Check the file names at the top of each script before running it.
