# Football Player Performance Analytics Dashboard — Implementation Plan

## Top-Level Overview

**Goal:** Build a portfolio-quality, interactive football (soccer) analytics dashboard using Python and Streamlit. The app ingests a synthetic CSV dataset of 100+ players, computes all KPIs dynamically, and presents them across four pages: Overview, Player Analysis, Team Analysis, and Position Analysis. The UI uses a dark, football-inspired green pitch theme throughout.

**Scope:**
- 4 deliverable files: `app.py`, `football_players.csv`, `requirements.txt`, `README.md`
- Synthetic data generated once via a seeded script embedded in `app.py` (auto-creates CSV on first run if missing)
- No external APIs, no real player data, clearly labelled as synthetic

**Approach:** Single-file Streamlit app (`app.py`) with clearly separated logical sections (data loading, sidebar filters, page renderers). All KPIs are derived from the filtered DataFrame at runtime.

---

## Dataset Schema

File: `football_players.csv` — 100+ rows, one row per player-season.

| Column | Type | Description |
|---|---|---|
| `player_id` | int | Unique identifier |
| `player_name` | str | Full name (synthetic) |
| `team` | str | Club name (8 synthetic teams) |
| `position` | str | GK / DEF / MID / FWD |
| `season` | str | e.g. 2021-22, 2022-23, 2023-24 |
| `age` | int | 17–36 |
| `matches_played` | int | 1–38 |
| `minutes_played` | int | derived from matches * ~80 with jitter |
| `goals` | int | position-weighted random |
| `assists` | int | position-weighted random |
| `shots` | int | goals * multiplier + noise |
| `shots_on_target` | int | subset of shots |
| `pass_accuracy` | float | 60–95 % |
| `dribbles` | int | 0–80 |
| `yellow_cards` | int | 0–10 |
| `red_cards` | int | 0–3 |
| `rating` | float | 5.0–9.5 composite score |

**Synthetic data generation rules:**
- Seeded with `numpy.random.seed(42)` for reproducibility
- Goals/assists skewed by position: FWD > MID > DEF > GK
- Rating is a weighted formula: `0.3*goals_norm + 0.2*assists_norm + 0.2*pass_acc_norm + 0.15*shots_on_target_norm + 0.15*dribbles_norm` scaled to 5–9.5
- Data spans 3 seasons so season filter is meaningful

---

## KPI Calculations

All KPIs are recomputed on the **filtered** DataFrame (after sidebar filters applied):

| KPI Card | Formula |
|---|---|
| Total Players | `df['player_id'].nunique()` |
| Total Goals | `df['goals'].sum()` |
| Total Assists | `df['assists'].sum()` |
| Total Minutes Played | `df['minutes_played'].sum()` |
| Average Player Rating | `df['rating'].mean()` rounded to 2 dp |

---

## Chart Choices

| Page | Chart | Library | Reason |
|---|---|---|---|
| Overview | 5 KPI metric cards | Streamlit `st.metric` | Fast glanceable summary |
| Overview | Top 10 scorers bar | Plotly Express bar | Ranked comparison |
| Overview | Goals distribution histogram | Plotly Express histogram | Data shape |
| Player Analysis | Goals vs Assists scatter | Plotly Express scatter | Correlation, hover detail |
| Player Analysis | Shots vs Goals scatter | Plotly Express scatter | Efficiency relationship |
| Player Analysis | Player radar / bar comparison | Plotly Graph Objects bar (grouped) | Multi-stat side-by-side |
| Team Analysis | Team goals bar | Plotly Express bar | Aggregated ranking |
| Team Analysis | Team assists bar | Plotly Express bar | Aggregated ranking |
| Team Analysis | Player count per team pie | Plotly Express pie | Composition |
| Position Analysis | Avg goals by position bar | Plotly Express bar | Role benchmark |
| Position Analysis | Avg rating by position bar | Plotly Express bar | Quality benchmark |
| Position Analysis | Position distribution pie | Plotly Express pie | Squad balance |

---

## Project Structure

```
FootBall Analysis Dashboard/
├── app.py                  # Single Streamlit application file
├── football_players.csv    # Synthetic dataset (auto-generated on first run)
├── requirements.txt        # Pinned dependencies
└── README.md               # Setup, run, deploy instructions
```

`app.py` internal layout:
1. Imports and page config
2. `generate_synthetic_data()` — creates and saves CSV if absent
3. `load_data()` — reads CSV, caches with `@st.cache_data`
4. `apply_sidebar_filters(df)` — season / team / position / player multiselects + returns filtered df
5. `render_overview(df)` — KPI cards + top scorers + distribution chart
6. `render_player_analysis(df)` — scatter plots + comparison widget + stats table + CSV download
7. `render_team_analysis(df)` — aggregated team charts
8. `render_position_analysis(df)` — position-level aggregations and charts
9. `main()` — page navigation, calls filter then appropriate renderer

---

## Sub-Tasks

---

### Sub-Task 1 — Synthetic Dataset Generation

**Intent:** Create `football_players.csv` with a reproducible, realistic synthetic dataset so every other sub-task has stable data to work with.

**Expected Outcomes:**
- `football_players.csv` exists in the workspace root
- 120 player-season rows (40 players × 3 seasons), all columns present
- Values are within the schema ranges defined above
- File is clearly annotated in README as synthetic

**Todo List:**
1. Write a standalone Python script (or section in `app.py`) using `numpy.random.seed(42)` and `pandas` to generate the DataFrame
2. Implement position-weighted goal/assist generation (FWD: 5–25 goals, MID: 2–12, DEF: 0–5, GK: 0–1)
3. Derive `shots` as `goals * random(3,8)`, `shots_on_target` as `goals * random(1.5,3)`
4. Compute `rating` via the weighted normalisation formula
5. Save to `football_players.csv` with all schema columns

**Relevant Context:** Schema table above. Seed = 42. 8 teams, 4 positions, 3 seasons.

**Status:** [ ] pending

---

### Sub-Task 2 — Project Scaffolding and Page Config

**Intent:** Set up `app.py` with the dark green theme, multi-page navigation, and the Streamlit page config so all subsequent sub-tasks can be dropped in.

**Expected Outcomes:**
- `app.py` runs with `streamlit run app.py` without errors
- Sidebar shows page navigation (Overview / Player Analysis / Team Analysis / Position Analysis)
- Dark green football-inspired CSS is injected via `st.markdown` with `unsafe_allow_html=True`
- `load_data()` reads and caches `football_players.csv`

**Todo List:**
1. Create `app.py` with `st.set_page_config` (title, icon, layout="wide", dark theme hint)
2. Inject custom CSS: dark background (`#0e1117`), green accent (`#00ff85`), card styling, sidebar styling
3. Implement `load_data()` with `@st.cache_data`, calls `generate_synthetic_data()` if CSV absent
4. Add sidebar navigation radio with four page names
5. Add sidebar filter section (season, team, position, player) returning filtered df
6. Wire `main()` to call the correct renderer based on selected page

**Relevant Context:** Sub-Task 1 must be complete (CSV exists). Streamlit version ≥ 1.28 for `@st.cache_data`.

**Status:** [ ] pending

---

### Sub-Task 3 — Overview Page

**Intent:** Deliver the KPI summary cards and high-level charts that give a quick snapshot of the filtered dataset.

**Expected Outcomes:**
- Five `st.metric` KPI cards render in a single row: Total Players, Total Goals, Total Assists, Total Minutes Played, Avg Rating
- Top 10 scorers horizontal bar chart (Plotly Express)
- Goals distribution histogram (Plotly Express)
- All values recalculate when sidebar filters change

**Todo List:**
1. Implement `render_overview(df)` function
2. Compute all 5 KPIs from the filtered `df`
3. Lay out KPIs in `st.columns(5)`
4. Build top-10 scorers bar chart with green colour scheme, clear axis labels, hover data
5. Build goals distribution histogram
6. Add empty-state guard: if `df` is empty after filtering, show `st.warning` with guidance

**Relevant Context:** KPI formulas in the KPI Calculations table above.

**Status:** [ ] pending

---

### Sub-Task 4 — Player Analysis Page

**Intent:** Enable deep per-player exploration with scatter plots, a side-by-side comparison widget, a searchable stats table, and a CSV download.

**Expected Outcomes:**
- Goals vs Assists scatter (each dot = one player row, coloured by position, hover shows name/team/rating)
- Shots vs Goals scatter (efficiency view, same colouring)
- Player comparison: user picks 2 players via multiselect → grouped bar chart across 6 stats
- Searchable/sortable stats table via `st.dataframe` with column filter
- CSV download button exports the current filtered DataFrame

**Todo List:**
1. Implement `render_player_analysis(df)` function
2. Build Goals vs Assists scatter with Plotly Express, position colour map, hover_data
3. Build Shots vs Goals scatter with a diagonal "efficiency line" annotation
4. Add a two-player comparison multiselect; validate exactly 2 players selected before rendering grouped bar
5. Build stats table section with `st.dataframe` and a text-input search box that filters by player name
6. Add `st.download_button` that serialises filtered df to CSV bytes
7. Guard all charts with empty-state checks

**Relevant Context:** Player comparison uses `px.bar` with `barmode="group"` on melted df. Download uses `df.to_csv(index=False).encode('utf-8')`.

**Status:** [ ] pending

---

### Sub-Task 5 — Team Analysis Page

**Intent:** Show aggregated team-level performance so users can benchmark clubs against each other.

**Expected Outcomes:**
- Horizontal bar chart: total goals per team (sorted descending)
- Horizontal bar chart: total assists per team (sorted descending)
- Pie chart: number of players per team
- All charts respond to sidebar season/position/team filters

**Todo List:**
1. Implement `render_team_analysis(df)` function
2. Aggregate `df.groupby('team')[['goals','assists']].sum().reset_index()`
3. Count players per team with `df.groupby('team')['player_id'].nunique()`
4. Build three Plotly charts with consistent green colour scheme
5. Add empty-state guard

**Relevant Context:** Aggregation should happen inside the render function on the already-filtered df.

**Status:** [ ] pending

---

### Sub-Task 6 — Position Analysis Page

**Intent:** Let scouts and analysts understand how performance varies across playing positions.

**Expected Outcomes:**
- Bar chart: average goals by position (GK / DEF / MID / FWD)
- Bar chart: average rating by position
- Pie chart: player count distribution across positions
- A summary insights text block (dynamically generated, e.g. "FWDs average X goals per season")

**Todo List:**
1. Implement `render_position_analysis(df)` function
2. Aggregate by position: mean goals, mean assists, mean rating, mean pass_accuracy, count
3. Build average goals bar chart with position-specific colours
4. Build average rating bar chart
5. Build position distribution pie
6. Generate 2–3 dynamic insight strings using f-strings from the aggregated data
7. Add empty-state guard

**Relevant Context:** Position order for display: GK → DEF → MID → FWD.

**Status:** [ ] pending

---

### Sub-Task 7 — requirements.txt and README.md

**Intent:** Make the project immediately runnable by anyone who clones it and deployable to Streamlit Cloud.

**Expected Outcomes:**
- `requirements.txt` lists exact packages: `streamlit`, `pandas`, `numpy`, `plotly`
- `README.md` includes: project description, synthetic data disclaimer, local run instructions, Streamlit Cloud deploy instructions, and a feature list

**Todo List:**
1. Create `requirements.txt` with pinned versions compatible with Streamlit Cloud (Python 3.11)
2. Write `README.md` with sections: Overview, Dataset (synthetic disclaimer), Installation, Running Locally, Deploying to Streamlit Cloud, Features, Screenshots placeholder

**Relevant Context:** Streamlit Cloud expects `requirements.txt` at repo root. No `runtime.txt` needed for Python 3.11 default.

**Status:** [ ] pending

---

## Validation Checklist (pre-implementation sign-off)

- [ ] Schema covers all filter dimensions (season, team, position, player)
- [ ] KPIs are purely derived — no hardcoded numbers
- [ ] All 4 pages have empty-state guards for aggressive filtering
- [ ] CSV download reflects currently filtered data (not raw)
- [ ] Synthetic data is clearly labelled — no real-world player names or clubs
- [ ] Single `app.py` file, no additional modules required
