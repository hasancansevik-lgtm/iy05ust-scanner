import json
import os
import urllib.request
import urllib.parse
import math
from datetime import datetime
from zoneinfo import ZoneInfo

API_KEY = os.environ.get("API_KEY")
BASE_URL = "https://v3.football.api-sports.io/fixtures"

with open("data/fixtures.json", encoding="utf-8") as f:
    fixtures = json.load(f).get("response", [])

def get_last_matches(team_id):
    params = urllib.parse.urlencode({
        "team": team_id,
        "last": 30,
        "timezone": "Europe/Istanbul"
    })

    req = urllib.request.Request(
        BASE_URL + "?" + params,
        headers={"x-apisports-key": API_KEY}
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))

    return data.get("response", [])

def first_half_average(matches):
    goals = []

    for match in matches:
        ht = match.get("score", {}).get("halftime", {})
        home = ht.get("home")
        away = ht.get("away")

        if home is not None and away is not None:
            goals.append(home + away)

    if not goals:
        return None

    return sum(goals) / len(goals)

team_ids = set()

for match in fixtures:
    teams = match.get("teams", {})
    home = teams.get("home", {}).get("id")
    away = teams.get("away", {}).get("id")

    if home and away:
        team_ids.add(home)
        team_ids.add(away)

averages = {}

for team_id in team_ids:
    try:
        matches = get_last_matches(team_id)
        averages[team_id] = first_half_average(matches)
    except Exception as e:
        print("Team data error:", team_id, str(e))

results = []

for match in fixtures:
    teams = match.get("teams", {})
    home = teams.get("home", {})
    away = teams.get("away", {})

    home_id = home.get("id")
    away_id = away.get("id")

    if home_id not in averages or away_id not in averages:
        continue

    h = averages[home_id]
    a = averages[away_id]

    if h is None or a is None:
        continue

    average_goals = (h + a) / 2
    probability = (1 - math.exp(-average_goals)) * 100

    if probability >= 85:
        results.append({
            "home": home.get("name"),
            "away": away.get("name"),
            "probability": round(probability, 1)
        })

results.sort(key=lambda x: x["probability"], reverse=True)
results = results[:5]

os.makedirs("data", exist_ok=True)

with open("data/predictions.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Analysis completed. Matches found:", len(results))
