# ⚽ Football Player Performance Analytics Dashboard

A portfolio-quality, interactive football (soccer) analytics dashboard built with **Python**, **Streamlit**, and **Plotly**.

> ⚠️ **Synthetic Data Disclaimer**
> All player names, club names and statistics in this project are **artificially generated**.
> They do not represent, approximate, or imply the performance of any real footballer, club, or season.
> This dataset was created solely for demonstration and educational purposes.

---

## Features

| # | Feature |
|---|---------|
| 1 | **Overview Page** — KPI cards for total players, goals, assists, minutes played and avg rating |
| 2 | **Player Analysis** — Goals vs Assists scatter, Shots vs Goals efficiency scatter, 2-player comparison, searchable stats table, CSV download |
| 3 | **Team Analysis** — Goals, assists, player count and avg rating per team |
| 4 | **Position Analysis** — Benchmarks for GK / DEF / MID / FWD with dynamic insights |
| 5 | **Sidebar Filters** — Season, Team, Position, Player multiselects |
| 6 | **Dark Green UI** — Football-inspired pitch theme throughout |

---

## Project Structure

```
.
├── app.py                   # Main Streamlit application
├── football_players.csv     # Synthetic dataset (auto-generated on first run)
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

---

## Dataset Schema

The synthetic dataset contains **120 rows** (40 unique players × 3 seasons).

| Column | Type | Description |
|--------|------|-------------|
| `player_id` | int | Unique row identifier |
| `player_name` | str | Synthetic full name |
| `team` | str | One of 8 synthetic clubs |
| `position` | str | GK / DEF / MID / FWD |
| `season` | str | 2021-22 / 2022-23 / 2023-24 |
| `age` | int | Player age that season |
| `matches_played` | int | Matches played (15–38) |
| `minutes_played` | int | Total minutes on pitch |
| `goals` | int | Goals scored (position-weighted) |
| `assists` | int | Assists (position-weighted) |
| `shots` | int | Total shots |
| `shots_on_target` | int | Shots on target |
| `pass_accuracy` | float | Pass accuracy % |
| `dribbles` | int | Successful dribbles |
| `yellow_cards` | int | Yellow cards |
| `red_cards` | int | Red cards |
| `rating` | float | Composite rating 5.0 – 9.5 |

---

## Installation & Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/football-analytics-dashboard.git
cd football-analytics-dashboard
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

The app will open automatically at **http://localhost:8501**.
The `football_players.csv` file is generated automatically on the first run if it does not already exist.

---

## Deploying to Streamlit Cloud

1. Push this repository to GitHub (ensure `app.py`, `requirements.txt`, and `README.md` are at the root).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account.
3. Click **New app** → select your repository → set **Main file path** to `app.py`.
4. Click **Deploy**. Streamlit Cloud installs dependencies from `requirements.txt` automatically.

> No secrets or environment variables are required.

---

## Screenshots

> _(Add screenshots here after running the app locally)_

---

## Tech Stack

- [Streamlit](https://streamlit.io/) — web app framework
- [Pandas](https://pandas.pydata.org/) — data manipulation
- [NumPy](https://numpy.org/) — numerical generation
- [Plotly Express & Graph Objects](https://plotly.com/python/) — interactive charts
- [statsmodels](https://www.statsmodels.org/) — OLS trendline in scatter plots

---

## License

MIT License — free to use, modify and distribute.
