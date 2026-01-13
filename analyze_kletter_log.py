import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
import numpy as np
from datetime import datetime

LOGFILE = "kletter_log.txt"
GRAPH_DIR = "graphs"

os.makedirs(GRAPH_DIR, exist_ok=True)

records = []

# -----------------------------
# Logfile einlesen
# -----------------------------
with open(LOGFILE, "r") as f:
    for line in f:
        try:
            datepart, rest = line.strip().split(" - ")
            weekday_str, date_str, time_str = datepart.split()

            ts = datetime.strptime(
                f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S"
            )

            seil_str, boulder_str = rest.split(" | ")

            records.append({
                "Stunde": ts.hour,
                "Wochentag": ts.strftime("%a"),
                "Seil": int(seil_str.split(":")[1].replace("%", "")),
                "Boulder": int(boulder_str.split(":")[1].replace("%", ""))
            })

        except Exception:
            continue

df = pd.DataFrame(records)
if df.empty:
    exit(0)

df = df[(df["Stunde"] >= 9) & (df["Stunde"] <= 22)]

# -----------------------------
# Aggregation
# -----------------------------
heatmap_seil = (
    df.groupby(["Wochentag", "Stunde"])["Seil"]
      .mean()
      .unstack()
)

heatmap_boulder = (
    df.groupby(["Wochentag", "Stunde"])["Boulder"]
      .mean()
      .unstack()
)

hours = list(range(9, 23))
days = ["Sun", "Sat", "Fri", "Thu", "Wed", "Tue", "Mon"]

heatmap_seil = heatmap_seil.reindex(index=days, columns=hours)
heatmap_boulder = heatmap_boulder.reindex(index=days, columns=hours)

# -----------------------------
# Plot-Funktion (KORREKT)
# -----------------------------
def save_heatmap(data, title, filename, label):
    plt.figure(figsize=(12, 6))

    plt.imshow(
        data.values,
        cmap="RdYlGn_r",
        aspect="auto",
        origin="upper"
    )

    plt.colorbar(label=label)

    # 🔑 Ticks auf ZELLENMITTEN
    plt.xticks(np.arange(len(hours)) + 0.5, hours)
    plt.yticks(np.arange(len(days)) + 0.5, days)

    plt.xlabel("Stunde")
    plt.ylabel("Wochentag")
    plt.title(f"{title}\nGeneriert: {datetime.now():%Y-%m-%d %H:%M}")

    plt.gca().set_facecolor("#eeeeee")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, filename))
    plt.close()

# -----------------------------
# Erzeugen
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

print("✅ Analyse abgeschlossen – korrekt ausgerichtet")
