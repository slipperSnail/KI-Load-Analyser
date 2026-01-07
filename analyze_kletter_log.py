import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np

LOGFILE = "kletter_log.txt"
GRAPH_DIR = "graphs"

# 1️⃣ Ordner für Graphen erstellen
os.makedirs(GRAPH_DIR, exist_ok=True)

# 2️⃣ Daten einlesen
data = []
with open(LOGFILE, "r") as f:
    for line in f:
        try:
            datepart, rest = line.split(" - ")
            weekday, date, time = datepart.split()
            seil_str, boulder_str = rest.split(" | ")
            seil = int(seil_str.split(":")[1].strip().replace("%",""))
            boulder = int(boulder_str.split(":")[1].strip().replace("%",""))
            data.append([weekday, date, time, seil, boulder])
        except Exception:
            continue

df = pd.DataFrame(data, columns=["Wochentag", "Datum", "Uhrzeit", "Seil", "Boulder"])
df["Stunde"] = df["Uhrzeit"].apply(lambda x: int(x.split(":")[0]))

# 3️⃣ Stunden auf 9-22 beschränken
df = df[(df["Stunde"] >= 9) & (df["Stunde"] <= 22)]

# 4️⃣ Durchschnittliche Auslastung
heatmap_seil = df.groupby(["Stunde", "Wochentag"])["Seil"].mean().unstack()
heatmap_boulder = df.groupby(["Stunde", "Wochentag"])["Boulder"].mean().unstack()

# 5️⃣ Leere Stunden auffüllen (falls keine Daten)
heatmap_seil = heatmap_seil.reindex(range(9,23), fill_value=np.nan)
heatmap_boulder = heatmap_boulder.reindex(range(9,23), fill_value=np.nan)

# 6️⃣ Heatmap Seil (Grün→Rot)
plt.figure(figsize=(12,6))
plt.title("Durchschnittliche Seil-Auslastung")
plt.imshow(heatmap_seil.T, aspect='auto', cmap="RdYlGn_r", origin="lower")
plt.colorbar(label="Seil-Auslastung (%)")
plt.xticks(range(len(heatmap_seil.index)), heatmap_seil.index)
plt.yticks(range(len(heatmap_seil.columns)), heatmap_seil.columns)
plt.xlabel("Stunde")
plt.ylabel("Wochentag")
plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "seil_heatmap.png"))
plt.close()

# 7️⃣ Heatmap Boulder (Grün→Rot)
plt.figure(figsize=(12,6))
plt.title("Durchschnittliche Boulder-Auslastung")
plt.imshow(heatmap_boulder.T, aspect='auto', cmap="RdYlGn_r", origin="lower")
plt.colorbar(label="Boulder-Auslastung (%)")
plt.xticks(range(len(heatmap_boulder.index)), heatmap_boulder.index)
plt.yticks(range(len(heatmap_boulder.columns)), heatmap_boulder.columns)
plt.xlabel("Stunde")
plt.ylabel("Wochentag")
plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "boulder_heatmap.png"))
plt.close()

# 8️⃣ Beste Zeiten pro Wochentag
best_times = []

for day in df["Wochentag"].unique():
    day_data = df[df["Wochentag"] == day]
    
    pivot_seil = day_data.groupby("Stunde")["Seil"].mean()
    pivot_boulder = day_data.groupby("Stunde")["Boulder"].mean()
    
    best_seil_hour = pivot_seil.idxmin()
    best_boulder_hour = pivot_boulder.idxmin()
    
    best_times.append({
        "Wochentag": day,
        "Seil_best_hour": best_seil_hour,
        "Seil_val": pivot_seil.loc[best_seil_hour],
        "Boulder_best_hour": best_boulder_hour,
        "Boulder_val": pivot_boulder.loc[best_boulder_hour]
    })

# Custom order for days (starting with Monday)
day_order = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]

# Sort the best_times list by the custom day order
best_times_sorted = sorted(best_times, key=lambda x: day_order.index(x['Wochentag']))

# Terminal-Ausgabe (now sorted by the custom day order)
for entry in best_times_sorted:
    print(f"{entry['Wochentag']}: Beste Seil-Zeit: {entry['Seil_best_hour']} Uhr ({entry['Seil_val']}%), "
          f"Beste Boulder-Zeit: {entry['Boulder_best_hour']} Uhr ({entry['Boulder_val']}%)")

# In Datei speichern (now sorted by the custom day order)
output_file = os.path.join(GRAPH_DIR, "best_times_per_day_sorted.txt")
with open(output_file, "w") as f:
    for entry in best_times_sorted:
        f.write(f"{entry['Wochentag']}: Beste Seil-Zeit: {entry['Seil_best_hour']} Uhr ({entry['Seil_val']}%), "
                f"Beste Boulder-Zeit: {entry['Boulder_best_hour']} Uhr ({entry['Boulder_val']}%)\n")
