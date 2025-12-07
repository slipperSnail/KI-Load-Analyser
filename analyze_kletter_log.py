import pandas as pd
import matplotlib.pyplot as plt
import os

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

# 3️⃣ Durchschnittliche Auslastung
heatmap_seil = df.groupby(["Stunde", "Wochentag"])["Seil"].mean().unstack()
heatmap_boulder = df.groupby(["Stunde", "Wochentag"])["Boulder"].mean().unstack()

# 4️⃣ Heatmap Seil
plt.figure(figsize=(12,6))
plt.title("Durchschnittliche Seil-Auslastung")
plt.imshow(heatmap_seil.T, aspect='auto', cmap="YlGnBu", origin="lower")
plt.colorbar(label="Seil-Auslastung (%)")
plt.xticks(range(24), range(24))
plt.yticks(range(len(heatmap_seil.columns)), heatmap_seil.columns)
plt.xlabel("Stunde")
plt.ylabel("Wochentag")
plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "seil_heatmap.png"))
plt.close()

# 5️⃣ Heatmap Boulder
plt.figure(figsize=(12,6))
plt.title("Durchschnittliche Boulder-Auslastung")
plt.imshow(heatmap_boulder.T, aspect='auto', cmap="YlGnBu", origin="lower")
plt.colorbar(label="Boulder-Auslastung (%)")
plt.xticks(range(24), range(24))
plt.yticks(range(len(heatmap_boulder.columns)), heatmap_boulder.columns)
plt.xlabel("Stunde")
plt.ylabel("Wochentag")
plt.tight_layout()
plt.savefig(os.path.join(GRAPH_DIR, "boulder_heatmap.png"))
plt.close()

# 6️⃣ Beste Zeiten
min_seil = heatmap_seil.stack().idxmin()
min_boulder = heatmap_boulder.stack().idxmin()
print(f"Beste Zeit für Seil: Stunde {min_seil[0]}, Wochentag {min_seil[1]}")
print(f"Beste Zeit für Boulder: Stunde {min_boulder[0]}, Wochentag {min_boulder[1]}")


# 8️⃣ Beste Zeiten ausgeben und in Datei schreiben
# Gruppieren nach Wochentag, dann Stunde mit minimaler Seil-/Boulder-Auslastung
best_times = []

for day in df["Wochentag"].unique():
    day_data = df[df["Wochentag"] == day]
    
    # Heatmap-ähnliche Pivot-Tabelle für die Stunde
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

# Ausgabe in Terminal
for entry in best_times:
    print(f"{entry['Wochentag']}: Beste Seil-Zeit: {entry['Seil_best_hour']} Uhr ({entry['Seil_val']}%), "
          f"Beste Boulder-Zeit: {entry['Boulder_best_hour']} Uhr ({entry['Boulder_val']}%)")

# Optional in Datei speichern
with open("best_times_per_day.txt", "w") as f:
    for entry in best_times:
        f.write(f"{entry['Wochentag']}: Beste Seil-Zeit: {entry['Seil_best_hour']} Uhr ({entry['Seil_val']}%), "
                f"Beste Boulder-Zeit: {entry['Boulder_best_hour']} Uhr ({entry['Boulder_val']}%)\n")
