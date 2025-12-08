import requests
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo  # Python 3.9+
import random

URL = "https://www.kletterzentrum-innsbruck.at/"
LOGFILE = "kletter_log.txt"


def read_percentages():
    try:
        # Zufälliger Parameter, um Cache zu umgehen
        random_url = f"{URL}?cache_bust={random.randint(100000, 999999)}"

        response = requests.get(random_url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Selektoren der Webseite
        seil = soup.select_one(".bar-one .bar[data-percentage]")
        boulder = soup.select_one(".bar-two .bar[data-percentage]")

        # Falls Werte fehlen → None zurückgeben
        if seil is None or boulder is None:
            return None, None

        return seil.get("data-percentage"), boulder.get("data-percentage")

    except Exception as e:
        print(f"Fehler beim Abrufen: {e}")
        return None, None


# --- EINMALIGE AUSFÜHRUNG ---
seil, boulder = read_percentages()

# "0" ist ein gültiger Wert → nur None bedeutet Fehler
if seil is not None and boulder is not None:

    # Timestamp in europäischer Zeit
    now = datetime.now(ZoneInfo("Europe/Berlin"))
    weekday = now.strftime("%a")
    timestamp = now.strftime(f"{weekday} %Y-%m-%d %H:%M:%S")

    line = f"{timestamp} - Seil: {seil}% | Boulder: {boulder}%"

    with open(LOGFILE, "a") as f:
        f.write(line + "\n")

    print(line)

else:
    print("Keine Werte gefunden – übersprungen.")
