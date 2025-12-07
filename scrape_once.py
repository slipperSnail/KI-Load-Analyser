import requests
from bs4 import BeautifulSoup
from datetime import datetime
import random

URL = "https://www.kletterzentrum-innsbruck.at/"
LOGFILE = "kletter_log.txt"


def read_percentages():
    try:
        # Zufälliger Parameter, um Cache zu umgehen
        random_url = f"{URL}?cache_bust={random.randint(100000, 999999)}"

        response = requests.get(random_url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        seil = soup.select_one(".bar-one .bar[data-percentage]")
        boulder = soup.select_one(".bar-two .bar[data-percentage]")

        # Nur Werte zurückgeben, wenn beide vorhanden sind
        if seil and boulder:
            return seil["data-percentage"], boulder["data-percentage"]

        # Wenn irgendwas fehlt → None zurückgeben
        return None, None

    except Exception:
        return None, None


# --- EINMALIGE AUSFÜHRUNG (für GitHub Actions ideal) ---
seil, boulder = read_percentages()

if seil and boulder:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(LOGFILE, "a") as f:
        f.write(f"{timestamp} - Seil: {seil}% | Boulder: {boulder}%\n")

    print(f"{timestamp} → Seil: {seil}%, Boulder: {boulder}%")
else:
    print("Keine Werte gefunden – übersprungen.")
