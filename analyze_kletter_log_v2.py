import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np

LOGFILE = "kletter_log.txt"
GRAPH_DIR = "graphs"

# Ordner für Graphen erstellen
os.makedirs(GRAPH_DIR, exist_ok=True)

# 1️⃣ Daten einlesen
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

# 2️⃣ Durchschnittliche Auslastung
heatmap_seil = df.groupby(["Stunde", "Wochentag"])["Seil"].mean().unstack()
heatmap_boulder = df.groupby(["Stunde", "Wochentag"])["Boulder"].mean().unstack()

# 3️⃣ Funktion zum Plotten von Heatmap + Beste Zeiten
def plot_heatmap(data, title, filename):
    plt.figure(figsize=(12,6))
    plt.title(title)
    im = plt.imshow(data.T, aspect='auto', cmap="YlGnBu", origin="lower")
    plt.colorbar(im, label="Auslastung (%)")
    plt.xticks(range(24), range(24))
    plt.yticks(range(len(data.columns)), data.columns)
    plt.xlabel("Stunde")
    plt.ylabel("Wochentag")
    
    # Beste Zeit markieren
    best = data.stack().idxmin()  # (Stunde, Wochentag)
    plt.scatter(best[0], list(data.columns).index(best[1]), color='red', s=100, label="Beste Zeit")
    plt.legend()
    
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, filename))
    plt.close()

# 4️⃣ Heatmaps speichern
plot_heatmap(heatmap_seil, "Durchschnittliche Seil-Auslastung", "seil_heatmap.png")
plot_heatmap(heatmap_boulder, "Durchschnittliche Boulder-Auslastung", "boulder_heatmap.png")

# 5️⃣ Balkendiagramme pro Wochentag (optional)
def plot_bar(data, title, filename):
    avg_per_day = data.groupby("Wochentag").mean()[["Seil", "Boulder"]]
    avg_per_day.plot(kind='bar', figsize=(10,6))
    plt.title(title)
    plt.ylabel("Durchschnittliche Auslastung (%)")
    plt.xlabel("Wochentag")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPH_DIR, filename))
    plt.close()

plot_bar(df, "Durchschnittliche Auslastung pro Wochentag", "avg_per_day.png")

# 6️⃣ Beste Zeiten ausgeben
min_seil = heatmap_seil.stack().idxmin()
min_boulder = heatmap_boulder.stack().idxmin()
print(f"Beste Zeit für Seil: Stunde {min_seil[0]}, Wochentag {min_seil[1]}")
print(f"Beste Zeit für Boulder: Stunde {min_boulder[0]}, Wochentag {min_boulder[1]}")
