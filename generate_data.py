"""
Synthetic Football Player Dataset Generator
--------------------------------------------
Generates football_players.csv with 120 rows (40 players x 3 seasons).
All data is SYNTHETIC and does not represent any real player or club.
Seeded with numpy.random.seed(42) for full reproducibility.
"""

import numpy as np
import pandas as pd

def generate_synthetic_data(filepath="football_players.csv"):
    np.random.seed(42)

    teams = [
        "Greenfield FC", "Ironside United", "Coastal Athletic",
        "Northgate City", "Riverside Rovers", "Eastwall SC",
        "Westbrook Town", "Hillcrest AFC"
    ]

    positions = ["GK", "DEF", "MID", "FWD"]
    seasons = ["2021-22", "2022-23", "2023-24"]

    # 40 unique players: 5 GK, 12 DEF, 13 MID, 10 FWD
    player_positions = (
        ["GK"] * 5 +
        ["DEF"] * 12 +
        ["MID"] * 13 +
        ["FWD"] * 10
    )

    first_names = [
        "Luca", "Marco", "James", "Ali", "Pedro", "Yusuf", "Kian", "Theo",
        "Emil", "Niko", "Rafa", "Sven", "Hugo", "Tomi", "Omar", "Diego",
        "Leon", "Axel", "Ivan", "Kyle", "Finn", "Mateo", "Dani", "Elias",
        "Javi", "Mika", "Samir", "Bram", "Toni", "Nico"
    ]
    last_names = [
        "Silva", "Rossi", "Kane", "Hassan", "Gomez", "Diallo", "Walsh", "Bell",
        "Johansson", "Petrov", "Torres", "Müller", "Blanc", "Kovac", "Salah",
        "Vega", "Bauer", "Dubois", "Novak", "Marsh", "Berg", "Reyes", "Cruz",
        "Vogel", "Moreno", "Sato", "Amara", "Visser", "Greco", "Ferreira"
    ]

    # Generate 40 unique player names
    np.random.shuffle(first_names)
    np.random.shuffle(last_names)
    player_names = []
    used = set()
    i, j = 0, 0
    while len(player_names) < 40:
        name = f"{first_names[i % len(first_names)]} {last_names[j % len(last_names)]}"
        if name not in used:
            player_names.append(name)
            used.add(name)
        i += 1
        j += 2

    # Assign teams evenly (5 players per team)
    player_teams = []
    for t in teams:
        player_teams.extend([t] * 5)

    records = []
    player_id_counter = 1

    for pid in range(40):
        name = player_names[pid]
        team = player_teams[pid]
        pos = player_positions[pid]
        age_base = np.random.randint(18, 32)

        for s_idx, season in enumerate(seasons):
            age = age_base + s_idx
            matches = np.random.randint(15, 38)
            minutes = int(matches * np.random.uniform(60, 90))

            # Position-weighted stats
            if pos == "FWD":
                goals = np.random.randint(5, 26)
                assists = np.random.randint(1, 11)
                shots = goals * np.random.randint(3, 8) + np.random.randint(0, 10)
                dribbles = np.random.randint(20, 80)
                pass_acc = round(np.random.uniform(68, 85), 1)
            elif pos == "MID":
                goals = np.random.randint(2, 13)
                assists = np.random.randint(3, 16)
                shots = goals * np.random.randint(2, 6) + np.random.randint(0, 8)
                dribbles = np.random.randint(15, 65)
                pass_acc = round(np.random.uniform(75, 92), 1)
            elif pos == "DEF":
                goals = np.random.randint(0, 6)
                assists = np.random.randint(0, 7)
                shots = goals * np.random.randint(2, 5) + np.random.randint(0, 5)
                dribbles = np.random.randint(5, 35)
                pass_acc = round(np.random.uniform(78, 94), 1)
            else:  # GK
                goals = np.random.randint(0, 2)
                assists = np.random.randint(0, 3)
                shots = np.random.randint(0, 4)
                dribbles = np.random.randint(0, 10)
                pass_acc = round(np.random.uniform(60, 80), 1)

            shots_on_target = max(goals, int(shots * np.random.uniform(0.35, 0.65)))
            yellow_cards = np.random.randint(0, 10)
            red_cards = np.random.randint(0, 3)

            records.append({
                "player_id": player_id_counter,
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
            })
            player_id_counter += 1

    df = pd.DataFrame(records)

    # Compute composite rating (5.0 – 9.5)
    def norm(series):
        mn, mx = series.min(), series.max()
        if mx == mn:
            return pd.Series([0.5] * len(series), index=series.index)
        return (series - mn) / (mx - mn)

    rating_raw = (
        0.30 * norm(df["goals"]) +
        0.20 * norm(df["assists"]) +
        0.20 * norm(df["pass_accuracy"]) +
        0.15 * norm(df["shots_on_target"]) +
        0.15 * norm(df["dribbles"])
    )
    df["rating"] = (rating_raw * 4.5 + 5.0).round(2)

    df.to_csv(filepath, index=False)
    print(f"[INFO] Synthetic dataset saved → {filepath}  ({len(df)} rows)")
    return df


if __name__ == "__main__":
    generate_synthetic_data()
