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
            seil = seil_str.split(":")[1].strip().replace("%","")
            boulder = boulder_str.split(":")[1].strip().replace("%","")
            data.append([weekday, date, time, seil, boulder])
        except Exception:
            continue

# 3️⃣ DataFrame erstellen
df = pd.DataFrame(data, columns=["Wochentag", "Datum", "Uhrzeit", "Seil", "Boulder"])
df["Stunde"] = df["Uhrzeit"].apply(lambda x: int(x.split(":")[0]))

# 4️⃣ Sicherstellen, dass Seil und Boulder numerisch sind
df["Seil"] = pd.to_numeric(df["Seil"], errors="coerce")
df["Boulder"] = pd.to_numeric(df["Boulder"], errors="coerce")
df = df.dropna(subset=["Seil"]()
