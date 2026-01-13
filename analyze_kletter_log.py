import pandas as pd
import matplotlib
matplotlib.use("Agg")  # wichtig für GitHub Actions
import matplotlib.pyplot as plt
import os
import numpy as np
from datetime import datetime

LOGFILE = "kletter_log2.txt"
GRAPH_DIR = "graphs"

# -----------------------------
# Setup
# -----------------------------
os.makedirs(GRAPH_DIR, exist_ok=True)

records = []

# -----------------------------
# Logfile einlesen
# -----------------------------
with open(LOGFILE, "r") as f:
    for line in f:
        try:
            # Beispiel:
            # Sun 2025-12-07 12:18:34 - Seil: 71% | Boulder: 53%
            datepart, rest = line.strip().split(" - ")

            weekday_str, date_str, time_str = datepart.split()
            timestamp = datetime.strptime(
                f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S"
            )

            seil_str, boulder_str = rest.split(" | ")
            seil = int(seil_str.split(":")[1].replace("%", "").strip())
            boulder = int(boulder_str.split(":")[1].replace("%", "").strip())

            records.append({
                "Timestamp": timestamp,
                "Seil": seil,
                "Boulder": boulder
            })

        except Exception:
            continue

# -----------------------------
# DataFrame bauen
# -----------------------------
df = pd.DataFrame(records)

if df.empty:
    print("⚠️ Keine Daten im Log gefunden – Abbruch")
    exit(0)

df["Stunde"] = df["Timestamp"].dt.hour
df["Wochentag"] = df["Timestamp"].dt.day_name().str[:3]

# Reihenfolge Montag → Sonntag
day_order = ["Sun", "Sat", "Fri", "Thu", "Wed", "Tue", "Mon"]
df["Wochentag"] = pd.Categorical(
    df["Wochentag"],
    categories=day_order,
    ordered=True
)

# -----------------------------
# Stundenfilter (9–22)
# -----------------------------
df = df[(df["Stunde"] >= 9) & (df["Stunde"] <= 22)]

if df.empty:
    print("⚠️ Alle Daten durch Stundenfilter entfernt – Abbruch")
    exit(0)

# -----------------------------
# Heatmap-Daten
# -----------------------------
heatmap_seil = (
    df.groupby(["Stunde", "Wochentag"])["Seil"]
      .mean()
      .unstack()
      .reindex(columns=day_order)
)

heatmap_boulder = (
    df.groupby(["Stunde", "Wochentag"])["Boulder"]
      .mean()
      .unstack()
      .reindex(columns=day_order)
)

heatmap_seil = heatmap_seil.reindex(range(9, 23))
heatmap_boulder = heatmap_boulder.reindex(range(9, 23))

# -----------------------------
# Plot-Funktion
# -----------------------------
def save_heatmap(data, title, filename, label):
    plt.figure(figsize=(12, 6))
    plt.imshow(
        data.T,
        aspect="auto",
        cmap="RdYlGn_r",
        origin="lower"
    )
    plt.colorbar(label=label)
    plt.xticks(range(len(data.index)), data.index)
    plt.yticks(range(len(data.columns)), data.columns)
    plt.xlabel("Stunde")
    plt.ylabel("Wochentag")
    plt.title(f"{title}\nGeneriert: {datetime.now():%Y-%m-%d %H:%M}")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, filename))
    plt.close()

# -----------------------------
# Graphen erzeugen
# -----------------------------
save_heatmap(
    heatmap_seil,
    "Durchschnittliche Seil-Auslastung",
    "seil_heatmap.png",
    "Seil-Auslastung (%)"
)

save_heatmap(
    heatmap_boulder,
    "Durchschnittliche Boulder-Auslastung",
    "boulder_heatmap.png",
    "Boulder-Auslastung (%)"
)

print("✅ Analyse abgeschlossen – Graphen aktualisiert")
