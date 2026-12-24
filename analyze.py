
import json
import os
import urllib.request
import urllib.parse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

API_KEY = os.environ.get("API_KEY")
BASE_URL = "https://v3.football.api-sports.io/fixtures"

if not API_KEY:
    raise SystemExit("API_KEY bulunamadi")

with open("data/fixtures.json", encoding="utf-8") as f:
    fixtures = json.load(f).get("response", [])


def get_last_matches(team_id):
    today = datetime.now(ZoneInfo("Europe/Istanbul")).date()
    start = today - timedelta(days=365)

    params = urllib.parse.urlencode({
        "team": team_id,
        "from": start.isoformat(),
        "to": today.isoformat(),
        "timezone": "Europe/Istanbul"
    })

    req = urllib.request.Request(
        BASE_URL + "?" + params,
        headers={"x-apisports-key": API_KEY}
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))

    if data.get("errors"):
        print("API ERROR:", data["errors"])

    matches = data.get("response", [])

    finished = [
        m for m in matches
        if m.get("fixture", {}).get("status", {}).get("short")
        in ["FT", "AET", "PEN"]
    ]

    finished.sort(
        key=lambda m: m.get("fixture", {}).get("timestamp", 0),
        reverse=True
    )

    print("Team:", team_id, "Past matches:", len(finished))

    return finished[:30]


def first_half_rate(matches):
    valid = []

    for match in matches:
        ht = match.get("score", {}).get("halftime", {})
        home = ht.get("home")
        away = ht.get("away")

        if home is not None and away is not None:
            valid.append(1 if home + away >= 1 else 0)

    if not valid:
        return None

    return sum(valid) / len(valid) * 100


results = []

# Simdilik ilk 5 maci kontrol et
for match in fixtures[:5]:
    teams = match.get("teams", {})
    home = teams.get("home", {})
    away = teams.get("away", {})

    try:
        home_matches = get_last_matches(home["id"])
        away_matches = get_last_matches(away["id"])

        home_rate = first_half_rate(home_matches)
        away_rate = first_half_rate(away_matches)

        if home_rate is None or away_rate is None:
            print(
                "Missing halftime data:",
                home.get("name"),
                away.get("name")
            )
            continue

        combined_rate = (
            1 - (1 - home_rate / 100) *
            (1 - away_rate / 100)
        ) * 100

        results.append({
            "home": home.get("name"),
            "away": away.get("name"),
            "home_rate": round(home_rate, 1),
            "away_rate": round(away_rate, 1),
            "combined_rate": round(combined_rate, 1)
        })

    except Exception as error:
        print("Data error:", error)


os.makedirs("data", exist_ok=True)

with open("data/analysis.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Analysis completed:", len(results))
print("Fixture count:", len(fixtures))
print("Analysis result count:", len(results))
