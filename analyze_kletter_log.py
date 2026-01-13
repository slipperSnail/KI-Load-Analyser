import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
from datetime import datetime
import numpy as np

# =============================
# Konfiguration
# =============================
LOGFILE = "kletter_log.txt"
GRAPH_DIR = "graphs"

os.makedirs(GRAPH_DIR, exist_ok=True)

# =============================
# Logfile einlesen
# =============================
records = []

with open(LOGFILE, "r", encoding="utf-8") as f:
    for line in f:
        try:
            # Mon 2025-12-07 13:18:34 - Seil: 99% | Boulder: 80%
            datepart, rest = line.strip().split(" - ")
            weekday_str, date_str, time_str = datepart.split()

            ts = datetime.strptime(
                f"{date_str} {time_str}",
                "%Y-%m-%d %H:%M:%S"
            )

            # 🔴 Halbstunden-Bucket
            half_hour = ts.hour + (0.5 if ts.minute >= 30 else 0.0)

            seil_str, boulder_str = rest.split(" | ")

            records.append({
                "Timestamp": ts,
                "Zeit": half_hour,                      # 13.0 / 13.5
                "Wochentag": ts.strftime("%a"),
                "Seil": int(seil_str.split(":")[1].replace("%", "")),
                "Boulder": int(boulder_str.split(":")[1].replace("%", ""))
            })
        except Exception:
            continue

df = pd.DataFrame(records)

if df.empty:
    print("❌ Keine Daten")
    exit(1)

# =============================
# Zeitfenster 09:00–22:00
# =============================
df = df[(df["Zeit"] >= 9.0) & (df["Zeit"] <= 22.0)]

# =============================
# Feste Reihenfolge
# =============================
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
times = [h + m for h in range(9, 23) for m in (0.0, 0.5)]

df["Wochentag"] = pd.Categorical(
    df["Wochentag"],
    categories=days,
    ordered=True
)

# =============================
# Aggregation
# =============================
heatmap_seil = (
    df.groupby(["Wochentag", "Zeit"])["Seil"]
      .mean()
      .unstack()
      .reindex(index=days, columns=times)
)

heatmap_boulder = (
    df.groupby(["Wochentag", "Zeit"])["Boulder"]
      .mean()
      .unstack()
      .reindex(index=days, columns=times)
)

# =============================
# Plot-Funktion
# =============================
def save_heatmap(data, title, filename, label):
    plt.figure(figsize=(16, 6))

    cmap = plt.cm.RdYlGn_r
    cmap.set_bad("#eeeeee")

    plt.imshow(
        data.values,
        aspect="auto",
        origin="upper",
        cmap=cmap,
        vmin=0,
        vmax=100
    )

    plt.colorbar(label=label)

    # Achsenbeschriftung
    time_labels = [
        f"{int(t):02d}:{'30' if t % 1 else '00'}"
        for t in times
    ]

    plt.xticks(np.arange(len(times)), time_labels, rotation=90)
    plt.yticks(np.arange(len(days)), days)

    plt.xlabel("Uhrzeit")
    plt.ylabel("Wochentag")
    plt.title(f"{title}\nGeneriert: {datetime.now():%Y-%m-%d %H:%M}")

    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, filename))
    plt.close()

# =============================
# Heatmaps erzeugen
# =============================
save_heatmap(
    heatmap_seil,
    "Durchschnittliche Seil-Auslastung (30-Minuten)",
    "seil_heatmap_30min.png",
    "Seil-Auslastung (%)"
)

save_heatmap(
    heatmap_boulder,
    "Durchschnittliche Boulder-Auslastung (30-Minuten)",
    "boulder_heatmap_30min.png",
    "Boulder-Auslastung (%)"
)

print("✅ Analyse abgeschlossen – 30-Minuten-Buckets")
