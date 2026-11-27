"""
Football Player Performance Analytics Dashboard
================================================
A portfolio-quality Streamlit app built with synthetic data.

⚠️  All player names, clubs and statistics are SYNTHETIC.
    They do not represent any real footballer or club.

Run:  streamlit run app.py
"""

import io
import os

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ──────────────────────────────────────────────
# 0. PAGE CONFIG  (must be first Streamlit call)
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="⚽ Football Analytics Dashboard",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# 1. CUSTOM CSS  – dark football / green pitch
# ──────────────────────────────────────────────
CUSTOM_CSS = """
<style>
/* ── Global background ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #0d1117;
    color: #e6edf3;
}
[data-testid="stSidebar"] {
    background-color: #161b22;
    border-right: 1px solid #21262d;
}

/* ── Sidebar text ── */
[data-testid="stSidebar"] * { color: #e6edf3 !important; }

/* ── Main header ── */
.dash-title {
    font-size: 2.2rem;
    font-weight: 800;
    color: #39d353;
    letter-spacing: 1px;
    margin-bottom: 0;
}
.dash-subtitle {
    font-size: 0.9rem;
    color: #8b949e;
    margin-top: 0;
    margin-bottom: 1.5rem;
}

/* ── KPI cards ── */
.kpi-card {
    background: #161b22;
    border: 1px solid #21262d;
    border-top: 3px solid #39d353;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    text-align: center;
}
.kpi-label {
    font-size: 0.75rem;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.3rem;
}
.kpi-value {
    font-size: 2rem;
    font-weight: 800;
    color: #39d353;
    line-height: 1.1;
}
.kpi-sub {
    font-size: 0.75rem;
    color: #8b949e;
    margin-top: 0.2rem;
}

/* ── Section headers ── */
.section-header {
    font-size: 1.15rem;
    font-weight: 700;
    color: #39d353;
    border-bottom: 1px solid #21262d;
    padding-bottom: 0.3rem;
    margin-top: 1.5rem;
    margin-bottom: 0.8rem;
}

/* ── Warning / info banners ── */
.info-banner {
    background: #1c2128;
    border-left: 4px solid #39d353;
    border-radius: 4px;
    padding: 0.6rem 1rem;
    font-size: 0.85rem;
    color: #8b949e;
    margin-bottom: 1rem;
}

/* ── Streamlit default overrides ── */
[data-testid="metric-container"] {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 8px;
    padding: 0.8rem 1rem;
}
div[data-testid="stMetricValue"] { color: #39d353 !important; }
div[data-testid="stMetricLabel"] { color: #8b949e !important; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ──────────────────────────────────────────────
# 2. SYNTHETIC DATA GENERATOR
# ──────────────────────────────────────────────
DATA_PATH = "football_players.csv"

TEAMS = [
    "Greenfield FC", "Ironside United", "Coastal Athletic",
    "Northgate City", "Riverside Rovers", "Eastwall SC",
    "Westbrook Town", "Hillcrest AFC",
]
SEASONS = ["2021-22", "2022-23", "2023-24"]
POSITION_ORDER = ["GK", "DEF", "MID", "FWD"]

FIRST_NAMES = [
    "Luca", "Marco", "James", "Ali", "Pedro", "Yusuf", "Kian", "Theo",
    "Emil", "Niko", "Rafa", "Sven", "Hugo", "Tomi", "Omar", "Diego",
    "Leon", "Axel", "Ivan", "Kyle", "Finn", "Mateo", "Dani", "Elias",
    "Javi", "Mika", "Samir", "Bram", "Toni", "Nico", "Sergio", "Bruno",
    "Carlos", "Paco", "Luis", "Erik", "Jan", "Arno", "Kev", "Ben",
]
LAST_NAMES = [
    "Silva", "Rossi", "Kane", "Hassan", "Gomez", "Diallo", "Walsh", "Bell",
    "Johansson", "Petrov", "Torres", "Muller", "Blanc", "Kovac", "Mensah",
    "Vega", "Bauer", "Dubois", "Novak", "Marsh", "Berg", "Reyes", "Cruz",
    "Vogel", "Moreno", "Sato", "Amara", "Visser", "Greco", "Ferreira",
    "Costa", "Lima", "Santos", "Nunes", "Dias", "Pereira", "Carvalho",
    "Alves", "Pinto", "Sousa",
]


def generate_synthetic_data(filepath: str = DATA_PATH) -> pd.DataFrame:
    """
    Build a reproducible synthetic dataset of football player statistics.
    40 unique players × 3 seasons = 120 rows.
    Seeded with numpy.random.seed(42).
    """
    rng = np.random.default_rng(42)

    # 40 players: 5 GK, 12 DEF, 13 MID, 10 FWD
    player_positions = ["GK"] * 5 + ["DEF"] * 12 + ["MID"] * 13 + ["FWD"] * 10

    fn = FIRST_NAMES.copy()
    ln = LAST_NAMES.copy()
    rng.shuffle(fn)
    rng.shuffle(ln)

    names, used = [], set()
    i = j = 0
    while len(names) < 40:
        candidate = f"{fn[i % len(fn)]} {ln[j % len(ln)]}"
        if candidate not in used:
            names.append(candidate)
            used.add(candidate)
        i += 1
        j += 2

    # 5 players per team
    player_teams = [t for t in TEAMS for _ in range(5)]

    records = []
    pid = 1
    for idx in range(40):
        name = names[idx]
        team = player_teams[idx]
        pos = player_positions[idx]
        age_base = int(rng.integers(18, 32))

        for s_idx, season in enumerate(SEASONS):
            age = age_base + s_idx
            matches = int(rng.integers(15, 38))
            minutes = int(matches * rng.uniform(60, 90))

            if pos == "FWD":
                goals = int(rng.integers(5, 26))
                assists = int(rng.integers(1, 11))
                shots = goals * int(rng.integers(3, 8)) + int(rng.integers(0, 10))
                dribbles = int(rng.integers(20, 80))
                pass_acc = round(float(rng.uniform(68, 85)), 1)
            elif pos == "MID":
                goals = int(rng.integers(2, 13))
                assists = int(rng.integers(3, 16))
                shots = goals * int(rng.integers(2, 6)) + int(rng.integers(0, 8))
                dribbles = int(rng.integers(15, 65))
                pass_acc = round(float(rng.uniform(75, 92)), 1)
            elif pos == "DEF":
                goals = int(rng.integers(0, 6))
                assists = int(rng.integers(0, 7))
                shots = goals * int(rng.integers(2, 5)) + int(rng.integers(0, 5))
                dribbles = int(rng.integers(5, 35))
                pass_acc = round(float(rng.uniform(78, 94)), 1)
            else:  # GK
                goals = int(rng.integers(0, 2))
                assists = int(rng.integers(0, 3))
                shots = int(rng.integers(0, 4))
                dribbles = int(rng.integers(0, 10))
                pass_acc = round(float(rng.uniform(60, 80)), 1)

            shots_on_target = max(goals, int(shots * rng.uniform(0.35, 0.65)))
            yellow_cards = int(rng.integers(0, 10))
            red_cards = int(rng.integers(0, 3))

            records.append(
                {
                    "player_id": pid,
                    "player_name": name,
                    "team": team,
                    "position": pos,
                    "season": season,
                    "age": age,
                    "matches_played": matches,
                    "minutes_played": minutes,
                    "goals": goals,
                    "assists": assists,
                    "shots": shots,
                    "shots_on_target": shots_on_target,
                    "pass_accuracy": pass_acc,
                    "dribbles": dribbles,
                    "yellow_cards": yellow_cards,
                    "red_cards": red_cards,
                }
            )
            pid += 1

    df = pd.DataFrame(records)

    # Composite rating 5.0 – 9.5
    def _norm(s: pd.Series) -> pd.Series:
        lo, hi = s.min(), s.max()
        if hi == lo:
            return pd.Series(0.5, index=s.index)
        return (s - lo) / (hi - lo)

    rating_raw = (
        0.30 * _norm(df["goals"])
        + 0.20 * _norm(df["assists"])
        + 0.20 * _norm(df["pass_accuracy"])
        + 0.15 * _norm(df["shots_on_target"])
        + 0.15 * _norm(df["dribbles"])
    )
    df["rating"] = (rating_raw * 4.5 + 5.0).round(2)

    df.to_csv(filepath, index=False)
    return df


# ──────────────────────────────────────────────
# 3. DATA LOADING
# ──────────────────────────────────────────────
@st.cache_data(show_spinner="Loading player data…")
def load_data() -> pd.DataFrame:
    if not os.path.exists(DATA_PATH):
        generate_synthetic_data(DATA_PATH)

    df = pd.read_csv(DATA_PATH)

    required_cols = {
        "player_id", "player_name", "team", "position", "season",
        "age", "matches_played", "minutes_played", "goals", "assists",
        "shots", "shots_on_target", "pass_accuracy", "dribbles",
        "yellow_cards", "red_cards", "rating",
    }
    missing = required_cols - set(df.columns)
    if missing:
        st.error(f"Dataset is missing columns: {missing}. Regenerating…")
        df = generate_synthetic_data(DATA_PATH)

    # Basic type coercion / NA handling
    numeric_cols = [
        "goals", "assists", "shots", "shots_on_target", "pass_accuracy",
        "dribbles", "yellow_cards", "red_cards", "rating",
        "matches_played", "minutes_played", "age",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df.dropna(subset=["player_name", "team", "position", "season"], inplace=True)
    df.fillna({c: 0 for c in numeric_cols}, inplace=True)

    return df


# ──────────────────────────────────────────────
# 4. CHART THEME HELPERS
# ──────────────────────────────────────────────
PLOT_BG = "#0d1117"
PAPER_BG = "#0d1117"
FONT_COLOR = "#e6edf3"
GRID_COLOR = "#21262d"
GREEN = "#39d353"
ACCENT_COLORS = ["#39d353", "#1f6feb", "#f78166", "#e3b341", "#a5d6ff", "#ffa198", "#7ee787", "#d2a8ff"]
POS_COLORS = {"GK": "#e3b341", "DEF": "#1f6feb", "MID": "#39d353", "FWD": "#f78166"}


def base_layout(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(color=FONT_COLOR, size=15)),
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(color=FONT_COLOR, family="Segoe UI, sans-serif"),
        xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=GRID_COLOR),
        margin=dict(l=40, r=20, t=50, b=40),
    )
    return fig


# ──────────────────────────────────────────────
# 5. SIDEBAR FILTERS
# ──────────────────────────────────────────────
def apply_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.markdown("## ⚽ Filters")

    # Season
    seasons_available = sorted(df["season"].unique().tolist())
    selected_seasons = st.sidebar.multiselect(
        "Season", seasons_available, default=seasons_available
    )

    # Team
    teams_available = sorted(df["team"].unique().tolist())
    selected_teams = st.sidebar.multiselect(
        "Team", teams_available, default=teams_available
    )

    # Position
    pos_available = [p for p in POSITION_ORDER if p in df["position"].unique()]
    selected_positions = st.sidebar.multiselect(
        "Position", pos_available, default=pos_available
    )

    # Apply coarse filters first
    mask = (
        df["season"].isin(selected_seasons)
        & df["team"].isin(selected_teams)
        & df["position"].isin(selected_positions)
    )
    filtered = df[mask].copy()

    # Player (depends on above)
    if not filtered.empty:
        players_available = sorted(filtered["player_name"].unique().tolist())
        selected_players = st.sidebar.multiselect(
            "Player (optional)", players_available, default=[]
        )
        if selected_players:
            filtered = filtered[filtered["player_name"].isin(selected_players)]
    else:
        st.sidebar.info("No players match the current filters.")

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        '<div style="font-size:0.72rem;color:#8b949e;">'
        "⚠️ <strong>Synthetic Data</strong><br>"
        "All statistics are artificially generated.<br>"
        "Not representative of real players or clubs."
        "</div>",
        unsafe_allow_html=True,
    )
    return filtered


# ──────────────────────────────────────────────
# 6. KPI CARD HELPER
# ──────────────────────────────────────────────
def kpi_card(label: str, value: str, sub: str = "") -> str:
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div>'
        f"</div>"
    )


def empty_state(msg: str = "No data matches the current filters. Adjust the sidebar filters."):
    st.warning(msg, icon="⚠️")


# ──────────────────────────────────────────────
# 7. PAGE — OVERVIEW
# ──────────────────────────────────────────────
def render_overview(df: pd.DataFrame):
    st.markdown('<p class="dash-title">⚽ Football Analytics Dashboard</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="dash-subtitle">Synthetic dataset · 40 players · 3 seasons · 8 teams</p>',
        unsafe_allow_html=True,
    )

    if df.empty:
        empty_state()
        return

    # ── KPI cards ──────────────────────────────
    total_players = df["player_name"].nunique()
    total_goals = int(df["goals"].sum())
    total_assists = int(df["assists"].sum())
    total_minutes = int(df["minutes_played"].sum())
    avg_rating = round(df["rating"].mean(), 2)

    st.markdown('<p class="section-header">Season at a Glance</p>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    for col, label, val, sub in [
        (c1, "Total Players", f"{total_players:,}", "unique players"),
        (c2, "Total Goals", f"{total_goals:,}", "across all seasons"),
        (c3, "Total Assists", f"{total_assists:,}", "across all seasons"),
        (c4, "Minutes Played", f"{total_minutes:,}", "total minutes"),
        (c5, "Avg Rating", f"{avg_rating}", "out of 9.5"),
    ]:
        col.markdown(kpi_card(label, val, sub), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Top 10 scorers ─────────────────────────
    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown('<p class="section-header">🥇 Top 10 Goal Scorers</p>', unsafe_allow_html=True)
        top_scorers = (
            df.groupby("player_name", as_index=False)["goals"]
            .sum()
            .sort_values("goals", ascending=False)
            .head(10)
        )
        fig_scorers = px.bar(
            top_scorers,
            x="goals",
            y="player_name",
            orientation="h",
            color="goals",
            color_continuous_scale=[[0, "#21262d"], [1, GREEN]],
            labels={"goals": "Goals", "player_name": "Player"},
        )
        fig_scorers.update_layout(
            yaxis={"categoryorder": "total ascending"},
            coloraxis_showscale=False,
        )
        base_layout(fig_scorers)
        st.plotly_chart(fig_scorers, use_container_width=True)

    with col_r:
        st.markdown('<p class="section-header">📊 Goals Distribution</p>', unsafe_allow_html=True)
        fig_hist = px.histogram(
            df,
            x="goals",
            nbins=20,
            color_discrete_sequence=[GREEN],
            labels={"goals": "Goals per Season", "count": "Players"},
        )
        fig_hist.update_traces(marker_line_color="#0d1117", marker_line_width=1)
        base_layout(fig_hist)
        st.plotly_chart(fig_hist, use_container_width=True)

    # ── Top 10 assist providers ────────────────
    col_ll, col_rr = st.columns(2)
    with col_ll:
        st.markdown('<p class="section-header">🎯 Top 10 Assist Providers</p>', unsafe_allow_html=True)
        top_assist = (
            df.groupby("player_name", as_index=False)["assists"]
            .sum()
            .sort_values("assists", ascending=False)
            .head(10)
        )
        fig_assist = px.bar(
            top_assist,
            x="assists",
            y="player_name",
            orientation="h",
            color="assists",
            color_continuous_scale=[[0, "#21262d"], [1, "#1f6feb"]],
            labels={"assists": "Assists", "player_name": "Player"},
        )
        fig_assist.update_layout(
            yaxis={"categoryorder": "total ascending"},
            coloraxis_showscale=False,
        )
        base_layout(fig_assist)
        st.plotly_chart(fig_assist, use_container_width=True)

    with col_rr:
        st.markdown('<p class="section-header">⭐ Rating Distribution</p>', unsafe_allow_html=True)
        fig_rating = px.histogram(
            df,
            x="rating",
            nbins=18,
            color_discrete_sequence=["#e3b341"],
            labels={"rating": "Player Rating", "count": "Players"},
        )
        fig_rating.update_traces(marker_line_color="#0d1117", marker_line_width=1)
        base_layout(fig_rating)
        st.plotly_chart(fig_rating, use_container_width=True)


# ──────────────────────────────────────────────
# 8. PAGE — PLAYER ANALYSIS
# ──────────────────────────────────────────────
def render_player_analysis(df: pd.DataFrame):
    st.markdown('<p class="dash-title">🔍 Player Analysis</p>', unsafe_allow_html=True)

    if df.empty:
        empty_state()
        return

    # ── Goals vs Assists scatter ───────────────
    st.markdown('<p class="section-header">Goals vs Assists</p>', unsafe_allow_html=True)
    fig_ga = px.scatter(
        df,
        x="goals",
        y="assists",
        color="position",
        color_discrete_map=POS_COLORS,
        hover_data={"player_name": True, "team": True, "rating": True, "season": True},
        labels={"goals": "Goals", "assists": "Assists", "position": "Position"},
        size="rating",
        size_max=18,
    )
    fig_ga.update_traces(marker=dict(opacity=0.85, line=dict(width=0.5, color="#0d1117")))
    base_layout(fig_ga)
    st.plotly_chart(fig_ga, use_container_width=True)

    # ── Shots vs Goals scatter ─────────────────
    st.markdown('<p class="section-header">Shots vs Goals (Efficiency)</p>', unsafe_allow_html=True)
    fig_sg = px.scatter(
        df,
        x="shots",
        y="goals",
        color="position",
        color_discrete_map=POS_COLORS,
        hover_data={"player_name": True, "team": True, "shots_on_target": True, "season": True},
        labels={"shots": "Shots", "goals": "Goals", "position": "Position"},
        trendline="ols",
        trendline_color_override=GREEN,
    )
    fig_sg.update_traces(
        selector=dict(mode="markers"),
        marker=dict(opacity=0.80, line=dict(width=0.5, color="#0d1117")),
    )
    base_layout(fig_sg)
    st.plotly_chart(fig_sg, use_container_width=True)

    # ── Player comparison ──────────────────────
    st.markdown('<p class="section-header">⚖️ Player Comparison</p>', unsafe_allow_html=True)
    all_players = sorted(df["player_name"].unique().tolist())

    if len(all_players) < 2:
        st.info("Need at least 2 players in the filtered data to compare.")
    else:
        selected = st.multiselect(
            "Select exactly 2 players to compare",
            all_players,
            default=all_players[:2],
            max_selections=2,
        )

        if len(selected) != 2:
            st.info("Please select exactly 2 players.")
        else:
            compare_stats = ["goals", "assists", "shots_on_target", "pass_accuracy", "dribbles", "rating"]
            compare_labels = ["Goals", "Assists", "Shots on Target", "Pass Acc %", "Dribbles", "Rating"]

            rows = []
            for player in selected:
                player_df = df[df["player_name"] == player]
                row = {"Player": player}
                for stat, label in zip(compare_stats, compare_labels):
                    row[label] = round(player_df[stat].mean(), 2)
                rows.append(row)

            compare_df = pd.DataFrame(rows)
            melted = compare_df.melt(id_vars="Player", var_name="Stat", value_name="Value")

            fig_cmp = px.bar(
                melted,
                x="Stat",
                y="Value",
                color="Player",
                barmode="group",
                color_discrete_sequence=[GREEN, "#1f6feb"],
                labels={"Value": "Average Value", "Stat": "Statistic"},
            )
            base_layout(fig_cmp)
            st.plotly_chart(fig_cmp, use_container_width=True)

    # ── Searchable stats table ─────────────────
    st.markdown('<p class="section-header">📋 Player Statistics Table</p>', unsafe_allow_html=True)
    search = st.text_input("🔎 Search by player name", placeholder="e.g. Luca Silva")

    display_cols = [
        "player_name", "team", "position", "season", "age",
        "matches_played", "goals", "assists", "shots",
        "shots_on_target", "pass_accuracy", "dribbles",
        "yellow_cards", "red_cards", "rating",
    ]
    table_df = df[display_cols].copy()
    if search.strip():
        table_df = table_df[
            table_df["player_name"].str.contains(search.strip(), case=False, na=False)
        ]

    if table_df.empty:
        st.info("No players found matching your search.")
    else:
        st.dataframe(
            table_df.rename(columns={
                "player_name": "Player", "team": "Team", "position": "Pos",
                "season": "Season", "age": "Age", "matches_played": "MP",
                "goals": "G", "assists": "A", "shots": "Shots",
                "shots_on_target": "SoT", "pass_accuracy": "Pass%",
                "dribbles": "Drib", "yellow_cards": "YC", "red_cards": "RC",
                "rating": "Rating",
            }),
            use_container_width=True,
            hide_index=True,
        )

    # ── CSV download ───────────────────────────
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=csv_bytes,
        file_name="football_players_filtered.csv",
        mime="text/csv",
    )


# ──────────────────────────────────────────────
# 9. PAGE — TEAM ANALYSIS
# ──────────────────────────────────────────────
def render_team_analysis(df: pd.DataFrame):
    st.markdown('<p class="dash-title">🏟️ Team Analysis</p>', unsafe_allow_html=True)

    if df.empty:
        empty_state()
        return

    team_agg = (
        df.groupby("team", as_index=False)
        .agg(
            Goals=("goals", "sum"),
            Assists=("assists", "sum"),
            Players=("player_name", "nunique"),
            Avg_Rating=("rating", "mean"),
        )
        .sort_values("Goals", ascending=False)
    )
    team_agg["Avg_Rating"] = team_agg["Avg_Rating"].round(2)

    # Goals per team
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<p class="section-header">⚽ Goals per Team</p>', unsafe_allow_html=True)
        fig_tg = px.bar(
            team_agg.sort_values("Goals"),
            x="Goals",
            y="team",
            orientation="h",
            color="Goals",
            color_continuous_scale=[[0, "#21262d"], [1, GREEN]],
            labels={"team": "Team"},
        )
        fig_tg.update_layout(coloraxis_showscale=False)
        base_layout(fig_tg)
        st.plotly_chart(fig_tg, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">🎯 Assists per Team</p>', unsafe_allow_html=True)
        fig_ta = px.bar(
            team_agg.sort_values("Assists"),
            x="Assists",
            y="team",
            orientation="h",
            color="Assists",
            color_continuous_scale=[[0, "#21262d"], [1, "#1f6feb"]],
            labels={"team": "Team"},
        )
        fig_ta.update_layout(coloraxis_showscale=False)
        base_layout(fig_ta)
        st.plotly_chart(fig_ta, use_container_width=True)

    # Players per team & avg rating
    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<p class="section-header">👥 Players per Team</p>', unsafe_allow_html=True)
        fig_tp = px.pie(
            team_agg,
            names="team",
            values="Players",
            color_discrete_sequence=ACCENT_COLORS,
            hole=0.4,
        )
        fig_tp.update_traces(textposition="outside", textinfo="label+percent")
        fig_tp.update_layout(paper_bgcolor=PAPER_BG, font=dict(color=FONT_COLOR))
        st.plotly_chart(fig_tp, use_container_width=True)

    with col4:
        st.markdown('<p class="section-header">⭐ Average Rating per Team</p>', unsafe_allow_html=True)
        fig_tr = px.bar(
            team_agg.sort_values("Avg_Rating"),
            x="Avg_Rating",
            y="team",
            orientation="h",
            color="Avg_Rating",
            color_continuous_scale=[[0, "#21262d"], [1, "#e3b341"]],
            labels={"team": "Team", "Avg_Rating": "Avg Rating"},
        )
        fig_tr.update_layout(coloraxis_showscale=False)
        base_layout(fig_tr)
        st.plotly_chart(fig_tr, use_container_width=True)

    # Summary table
    st.markdown('<p class="section-header">📋 Team Summary Table</p>', unsafe_allow_html=True)
    st.dataframe(
        team_agg.rename(columns={"team": "Team", "Avg_Rating": "Avg Rating"})
        .sort_values("Goals", ascending=False),
        use_container_width=True,
        hide_index=True,
    )


# ──────────────────────────────────────────────
# 10. PAGE — POSITION ANALYSIS
# ──────────────────────────────────────────────
def render_position_analysis(df: pd.DataFrame):
    st.markdown('<p class="dash-title">📐 Position Analysis</p>', unsafe_allow_html=True)

    if df.empty:
        empty_state()
        return

    pos_agg = (
        df.groupby("position", as_index=False)
        .agg(
            Avg_Goals=("goals", "mean"),
            Avg_Assists=("assists", "mean"),
            Avg_Rating=("rating", "mean"),
            Avg_Pass_Acc=("pass_accuracy", "mean"),
            Avg_Dribbles=("dribbles", "mean"),
            Player_Count=("player_name", "nunique"),
        )
    )
    for col in ["Avg_Goals", "Avg_Assists", "Avg_Rating", "Avg_Pass_Acc", "Avg_Dribbles"]:
        pos_agg[col] = pos_agg[col].round(2)

    # Enforce display order
    order_map = {p: i for i, p in enumerate(POSITION_ORDER)}
    pos_agg["_order"] = pos_agg["position"].map(order_map)
    pos_agg = pos_agg.sort_values("_order").drop(columns="_order")

    pos_color_list = [POS_COLORS.get(p, GREEN) for p in pos_agg["position"]]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<p class="section-header">⚽ Avg Goals by Position</p>', unsafe_allow_html=True)
        fig_pg = px.bar(
            pos_agg,
            x="position",
            y="Avg_Goals",
            color="position",
            color_discrete_map=POS_COLORS,
            labels={"position": "Position", "Avg_Goals": "Avg Goals per Season"},
            text="Avg_Goals",
        )
        fig_pg.update_traces(textposition="outside")
        base_layout(fig_pg)
        st.plotly_chart(fig_pg, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">⭐ Avg Rating by Position</p>', unsafe_allow_html=True)
        fig_pr = px.bar(
            pos_agg,
            x="position",
            y="Avg_Rating",
            color="position",
            color_discrete_map=POS_COLORS,
            labels={"position": "Position", "Avg_Rating": "Avg Rating"},
            text="Avg_Rating",
        )
        fig_pr.update_traces(textposition="outside")
        base_layout(fig_pr)
        st.plotly_chart(fig_pr, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<p class="section-header">👥 Position Distribution</p>', unsafe_allow_html=True)
        fig_pd = px.pie(
            pos_agg,
            names="position",
            values="Player_Count",
            color="position",
            color_discrete_map=POS_COLORS,
            hole=0.4,
        )
        fig_pd.update_traces(textposition="outside", textinfo="label+percent")
        fig_pd.update_layout(paper_bgcolor=PAPER_BG, font=dict(color=FONT_COLOR))
        st.plotly_chart(fig_pd, use_container_width=True)

    with col4:
        st.markdown('<p class="section-header">🎯 Avg Assists by Position</p>', unsafe_allow_html=True)
        fig_pa = px.bar(
            pos_agg,
            x="position",
            y="Avg_Assists",
            color="position",
            color_discrete_map=POS_COLORS,
            labels={"position": "Position", "Avg_Assists": "Avg Assists per Season"},
            text="Avg_Assists",
        )
        fig_pa.update_traces(textposition="outside")
        base_layout(fig_pa)
        st.plotly_chart(fig_pa, use_container_width=True)

    # Dynamic insights
    st.markdown('<p class="section-header">💡 Key Insights</p>', unsafe_allow_html=True)
    try:
        fwd = pos_agg[pos_agg["position"] == "FWD"].iloc[0]
        mid = pos_agg[pos_agg["position"] == "MID"].iloc[0]
        def_ = pos_agg[pos_agg["position"] == "DEF"].iloc[0]
        gk = pos_agg[pos_agg["position"] == "GK"].iloc[0]
        best_assist = pos_agg.loc[pos_agg["Avg_Assists"].idxmax()]
        best_rating = pos_agg.loc[pos_agg["Avg_Rating"].idxmax()]

        insights = [
            f"🥅 **Forwards** average **{fwd['Avg_Goals']} goals** and **{fwd['Avg_Assists']} assists** per season.",
            f"🎯 **Midfielders** lead creativity with **{mid['Avg_Assists']} avg assists** per season and "
            f"**{mid['Avg_Pass_Acc']}% pass accuracy**.",
            f"🛡️ **Defenders** average **{def_['Avg_Pass_Acc']}% pass accuracy** — the backbone of build-up play.",
            f"🧤 **Goalkeepers** maintain **{gk['Avg_Pass_Acc']}% pass accuracy** from the back.",
            f"📈 The position with the **highest average rating** is **{best_rating['position']}** "
            f"({best_rating['Avg_Rating']}).",
        ]
        for insight in insights:
            st.markdown(
                f'<div class="info-banner">{insight}</div>',
                unsafe_allow_html=True,
            )
    except (IndexError, KeyError):
        st.info("Filter includes too few positions to generate insights.")

    # Position stats table
    st.markdown('<p class="section-header">📋 Position Statistics Table</p>', unsafe_allow_html=True)
    st.dataframe(
        pos_agg.rename(columns={
            "position": "Position", "Avg_Goals": "Avg Goals",
            "Avg_Assists": "Avg Assists", "Avg_Rating": "Avg Rating",
            "Avg_Pass_Acc": "Avg Pass%", "Avg_Dribbles": "Avg Dribbles",
            "Player_Count": "Players",
        }).drop(columns=[], errors="ignore"),
        use_container_width=True,
        hide_index=True,
    )


# ──────────────────────────────────────────────
# 11. MAIN
# ──────────────────────────────────────────────
def main():
    # Ensure CSV exists before anything else
    if not os.path.exists(DATA_PATH):
        with st.spinner("Generating synthetic dataset…"):
            generate_synthetic_data(DATA_PATH)

    df = load_data()

    # ── Sidebar navigation ─────────────────────
    st.sidebar.markdown(
        '<div style="text-align:center;margin-bottom:1rem;">'
        '<span style="font-size:2rem;">⚽</span><br>'
        '<span style="font-weight:800;color:#39d353;font-size:1rem;">Football Analytics</span>'
        "</div>",
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio(
        "Navigate",
        ["🏠 Overview", "🔍 Player Analysis", "🏟️ Team Analysis", "📐 Position Analysis"],
        label_visibility="collapsed",
    )

    st.sidebar.markdown("---")

    filtered_df = apply_sidebar_filters(df)

    # ── Page routing ───────────────────────────
    if page == "🏠 Overview":
        render_overview(filtered_df)
    elif page == "🔍 Player Analysis":
        render_player_analysis(filtered_df)
    elif page == "🏟️ Team Analysis":
        render_team_analysis(filtered_df)
    elif page == "📐 Position Analysis":
        render_position_analysis(filtered_df)


if __name__ == "__main__":
    main()
