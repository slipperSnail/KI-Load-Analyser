import pandas as pd
import matplotlib
matplotlib.use("Agg")  # wichtig für GitHub Actions
import matplotlib.pyplot as plt
import os
import numpy as np
from datetime import datetime

LOGFILE = "kletter_log.txt"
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
                "Stunde": timestamp.hour,
                "Wochentag": timestamp.strftime("%a"),  # Mon Tue Wed ...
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

# -----------------------------
# Stundenfilter (9–22)
# -----------------------------
df = df[(df["Stunde"] >= 9) & (df["Stunde"] <= 22)]

if df.empty:
    print("⚠️ Alle Daten durch Stundenfilter entfernt – Abbruch")
    exit(0)

# -----------------------------
# Heatmap-Daten (logisch korrekt)
# -----------------------------
heatmap_seil = (
    df.groupby(["Stunde", "Wochentag"], sort=False)["Seil"]
      .mean()
      .unstack()
)

heatmap_boulder = (
    df.groupby(["Stunde", "Wochentag"], sort=False)["Boulder"]
      .mean()
      .unstack()
)

# Stunden vollständig machen
hours = list(range(9, 23))
heatmap_seil = heatmap_seil.reindex(hours)
heatmap_boulder = heatmap_boulder.reindex(hours)

# -----------------------------
# Anzeige-Reihenfolge (NUR visuell)
# -----------------------------
day_display_order = ["Sun", "Sat", "Fri", "Thu", "Wed", "Tue", "Mon"]

heatmap_seil = heatmap_seil[day_display_order]
heatmap_boulder = heatmap_boulder[day_display_order]

# -----------------------------
# Plot-Funktion (KEINE Inversion mehr)
# -----------------------------
def save_heatmap(data, title, filename, label):
    plt.figure(figsize=(12, 6))

    plt.imshow(
        data.T,
        aspect="auto",
        cmap="RdYlGn_r",
        origin="upper"   # 🔑 FIX: labels now match data
    )

    plt.colorbar(label=label)

    plt.xticks(range(len(data.index)), data.index)
    plt.yticks(range(len(data.columns)), data.columns)

    plt.xlabel("Stunde")
    plt.ylabel("Wochentag")
    plt.title(f"{title}\nGeneriert: {datetime.now():%Y-%m-%d %H:%M}")

    # Missing data clearly visible
    plt.gca().set_facecolor("#eeeeee")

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
