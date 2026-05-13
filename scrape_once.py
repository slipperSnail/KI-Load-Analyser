import requests
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo

URL = "https://www.kletterzentrum-innsbruck.at/"
LOGFILE = "kletter_log.txt"

def read_percentages():
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "de-AT,de;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        response = requests.get(URL, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        seil = soup.select_one(".bar-one .bar[data-percentage]")
        boulder = soup.select_one(".bar-two .bar[data-percentage]")

        if seil is None or boulder is None:
            return None, None

        return seil.get("data-percentage"), boulder.get("data-percentage")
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
