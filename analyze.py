
import json
import os
import time
import urllib.request
import urllib.parse
import urllib.error

API_KEY = os.environ.get("API_KEY")
BASE_URL = "https://v3.football.api-sports.io/fixtures"

if not API_KEY:
    raise SystemExit("API_KEY bulunamadi")

LEAGUES = {
    39: "Premier League",
    78: "Bundesliga",
    140: "La Liga",
    135: "Serie A",
    203: "Super Lig"
}

MAX_MATCHES = 10
SEASONS = [2024, 2023, 2022]
team_cache = {}

with open("data/fixtures.json", encoding="utf-8") as f:
    fixtures = json.load(f).get("response", [])


def get_last_matches(team_id):
    if team_id in team_cache:
        return team_cache[team_id]

    all_matches = []

    for season in SEASONS:
        params = urllib.parse.urlencode({
            "team": team_id,
            "season": season,
            "timezone": "Europe/Istanbul"
        })

        req = urllib.request.Request(
            BASE_URL + "?" + params,
            headers={"x-apisports-key": API_KEY}
        )

        time.sleep(7)

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))

            if data.get("errors"):
                print("API ERROR:", data["errors"])
                continue

            matches = data.get("response", [])

            for match in matches:
                status = match.get("fixture", {}).get(
                    "status", {}
                ).get("short")

                if status in ["FT", "AET", "PEN"]:
                    all_matches.append(match)

            print(
                "Team:", team_id,
                "Season:", season,
                "Matches:", len(matches)
            )

        except urllib.error.HTTPError as error:
            print("HTTP ERROR:", error.code, error.reason)

            if error.code == 429:
                raise SystemExit("API istek limiti doldu.")

        except Exception as error:
            print("Data error:", error)

    unique = {}

    for match in all_matches:
        fixture_id = match.get("fixture", {}).get("id")
        if fixture_id:
            unique[fixture_id] = match

    finished = list(unique.values())

    finished.sort(
        key=lambda m: m.get("fixture", {}).get("timestamp", 0),
        reverse=True
    )

    team_cache[team_id] = finished[:30]

    print("Team:", team_id, "Past matches:", len(team_cache[team_id]))

    return team_cache[team_id]


def first_half_rate(matches):
    valid = []

    for match in matches:
        halftime = match.get("score", {}).get("halftime", {})
        home = halftime.get("home")
        away = halftime.get("away")

        if home is not None and away is not None:
            valid.append(1 if home + away >= 1 else 0)

    if not valid:
        return None

    return sum(valid) / len(valid) * 100


# Sadece belirledigimiz 5 ligdeki oynanmamis maclar
selected = []

for match in fixtures:
    league_id = match.get("league", {}).get("id")
    status = match.get("fixture", {}).get(
        "status", {}
    ).get("short")

    if league_id in LEAGUES and status == "NS":
        selected.append(match)

selected.sort(
    key=lambda m: m.get("fixture", {}).get("timestamp", 0)
)

selected = selected[:MAX_MATCHES]

print("Selected matches:", len(selected))

print("TODAY'S LEAGUES:")
for match in fixtures:
    league = match.get("league", {})
    status = match.get("fixture", {}).get("status", {}).get("short")
    print(
        league.get("id"),
        league.get("name"),
        "|",
        status
    )
    
results = []

for match in selected:
    teams = match.get("teams", {})
    home = teams.get("home", {})
    away = teams.get("away", {})
    league_id = match.get("league", {}).get("id")

    try:
        home_matches = get_last_matches(home["id"])
        away_matches = get_last_matches(away["id"])

        home_rate = first_half_rate(home_matches)
        away_rate = first_half_rate(away_matches)

        if home_rate is None or away_rate is None:
            print("Missing halftime data:", home.get("name"), away.get("name"))
            continue

        combined_rate = (
            1 - (1 - home_rate / 100) *
            (1 - away_rate / 100)
        ) * 100

        results.append({
            "league": LEAGUES[league_id],
            "home": home.get("name"),
            "away": away.get("name"),
            "home_rate": round(home_rate, 1),
            "away_rate": round(away_rate, 1),
            "combined_rate": round(combined_rate, 1)
        })

    except SystemExit:
        raise
    except Exception as error:
        print("Data error:", error)


os.makedirs("data", exist_ok=True)

with open("data/analysis.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Analysis completed:", len(results))
print("Fixture count:", len(fixtures))
print("Selected match count:", len(selected))
print("Analysis result count:", len(results))
