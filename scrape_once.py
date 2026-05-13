import requests
from datetime import datetime
from zoneinfo import ZoneInfo
import time

URL = "https://www.kletterzentrum-innsbruck.at/wp-content/uploads/ki-auslastung.json"
LOGFILE = "kletter_log.txt"

def read_percentages():
    try:
        timestamp_ms = int(time.time() * 1000)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Referer": "https://www.kletterzentrum-innsbruck.at/",
        }
        response = requests.get(f"{URL}?t={timestamp_ms}", headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        seil = data.get("seil")
        boulder = data.get("boulder")
        if seil is None or boulder is None:
            return None, None
        return str(seil), str(boulder)
    except Exception as e:
        print(f"Fehler beim Abrufen: {e}")
        return None, None

seil, boulder = read_percentages()

if seil is not None and boulder is not None:
    now = datetime.now(ZoneInfo("Europe/Vienna"))
    weekday = now.strftime("%a")
    timestamp = now.strftime(f"{weekday} %Y-%m-%d %H:%M:%S")
    line = f"{timestamp} - Seil: {seil}% | Boulder: {boulder}%"
    with open(LOGFILE, "a") as f:
        f.write(line + "\n")
    print(line)
else:
    print("Keine Werte gefunden – übersprungen.")
