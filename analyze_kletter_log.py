import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
from datetime import datetime
import numpy as np

LOGFILE = "kletter_log.txt"
GRAPH_DIR = "graphs"

# Meteorologisch: Mär–Aug = Sommer, Sep–Feb = Winter
SUMMER_MONTHS = {3, 4, 5, 6, 7, 8}

os.makedirs(GRAPH_DIR, exist_ok=True)

records = []

with open(LOGFILE, "r", encoding="utf-8") as f:
    for line in f:
        try:
            # Mon 2025-12-07 13:18:34 - Seil: 99% | Boulder: 80%
            datepart, rest = line.strip().split(" - ")
            weekday_str, date_str, time_str = datepart.split()

            ts = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S")
            half_hour = ts.hour + (0.5 if ts.minute >= 30 else 0.0)
            seil_str, boulder_str = rest.split(" | ")

            records.append({
                "Timestamp": ts,
                "Zeit": half_hour,
                "Wochentag": ts.strftime("%a"),
                "Saison": "sommer" if ts.month in SUMMER_MONTHS else "winter",
                "Seil": int(seil_str.split(":")[1].replace("%", "")),
                "Boulder": int(boulder_str.split(":")[1].replace("%", ""))
            })
        except Exception:
            continue

df = pd.DataFrame(records)

if df.empty:
    print("❌ Keine Daten")
    exit(1)

df = df[(df["Zeit"] >= 9.0) & (df["Zeit"] <= 22.0)]

days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
times = [h + m for h in range(9, 22) for m in (0.0, 0.5)]

df["Wochentag"] = pd.Categorical(df["Wochentag"], categories=days, ordered=True)


def build_heatmap(data, column):
    return (
        data.groupby(["Wochentag", "Zeit"], observed=False)[column]
            .mean()
            .unstack()
            .reindex(index=days, columns=times)
    )


def save_heatmap(data, title, filename, label):
    plt.figure(figsize=(16, 6))

    cmap = plt.cm.RdYlGn_r.copy()
    cmap.set_bad("#eeeeee")

    plt.imshow(data.values, aspect="auto", origin="upper", cmap=cmap, vmin=0, vmax=100)
    plt.colorbar(label=label)

    time_labels = [f"{int(t):02d}:{'30' if t % 1 else '00'}" for t in times]
    plt.xticks(np.arange(len(times)), time_labels, rotation=90)
    plt.yticks(np.arange(len(days)), days)

    plt.xlabel("Uhrzeit")
    plt.ylabel("Wochentag")
    plt.title(f"{title}\nGeneriert: {datetime.now():%Y-%m-%d %H:%M}")

    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, filename))
    plt.close()


SEASON_LABELS = {"sommer": "Frühling/Sommer", "winter": "Herbst/Winter"}
TYPES = {"Seil": "seil", "Boulder": "boulder"}

for season, season_label in SEASON_LABELS.items():
    season_df = df[df["Saison"] == season]

    if season_df.empty:
        print(f"⚠️ Keine Daten für {season_label} – übersprungen")
        continue

    for column, file_prefix in TYPES.items():
        save_heatmap(
            build_heatmap(season_df, column),
            f"Durchschnittliche {column}-Auslastung – {season_label} (30-Minuten)",
            f"{file_prefix}_{season}_heatmap.png",
            f"{column}-Auslastung (%)"
        )

print("✅ Analyse abgeschlossen – Sommer/Winter, 30-Minuten-Buckets")
