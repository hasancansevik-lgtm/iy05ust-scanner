import json
import os
import time
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime
from zoneinfo import ZoneInfo

API_KEY = os.environ.get("API_KEY")
BASE_URL = "https://v3.football.api-sports.io"

LEAGUES = {
    39: "Premier League",
    78: "Bundesliga",
    140: "La Liga",
    135: "Serie A",
    203: "Super Lig"
}

SEASONS = [2024, 2023, 2022]
MAX_MATCHES = 10
MIN_RATE = 85

if not API_KEY:
    raise SystemExit("API_KEY bulunamadi")

def api_get(endpoint, params):
    query = urllib.parse.urlencode(params)
    url = BASE_URL + endpoint + "?" + query

    request = urllib.request.Request(
        url,
        headers={"x-apisports-key": API_KEY}
    )

    time.sleep(7)

    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))

    if data.get("errors"):
        print("API ERROR:", data["errors"])
        return []

    return data.get("response", [])


def load_today_fixtures():
    today = datetime.now(
        ZoneInfo("Europe/Istanbul")
    ).date().isoformat()

    return api_get("/fixtures", {
        "date": today,
        "timezone": "Europe/Istanbul"
    })


def get_team_history(team_id):
    all_matches = {}

    for season in SEASONS:
        matches = api_get("/fixtures", {
            "team": team_id,
            "season": season,
            "timezone": "Europe/Istanbul"
        })

        for match in matches:
            status = match.get(
                "fixture", {}
            ).get("status", {}).get("short")

            fixture_id = match.get(
                "fixture", {}
            ).get("id")

            if status in ["FT", "AET", "PEN"] and fixture_id:
                all_matches[fixture_id] = match

    ordered = sorted(
        all_matches.values(),
        key=lambda m: m.get(
            "fixture", {}
        ).get("timestamp", 0),
        reverse=True
    )

    return ordered[:30]


def first_half_rate(matches):
    valid = []

    for match in matches:
        halftime = match.get(
            "score", {}
        ).get("halftime", {})

        home = halftime.get("home")
        away = halftime.get("away")

        if home is not None and away is not None:
            valid.append(
                1 if home + away >= 1 else 0
            )

    if len(valid) < 15:
        return None

    return sum(valid) / len(valid) * 100


def main():
    fixtures = load_today_fixtures()

    print("Total fixtures:", len(fixtures))

    selected = []

    for match in fixtures:
        league_id = match.get(
            "league", {}
        ).get("id")

        status = match.get(
            "fixture", {}
        ).get("status", {}).get("short")

        if league_id in LEAGUES and status == "NS":
            selected.append(match)

    selected.sort(
        key=lambda m: m.get(
            "fixture", {}
        ).get("timestamp", 0)
    )

    selected = selected[:MAX_MATCHES]

    print("Selected matches:", len(selected))

    cache = {}
    results = []

    for match in selected:
        teams = match.get("teams", {})
        home = teams.get("home", {})
        away = teams.get("away", {})

        home_id = home.get("id")
        away_id = away.get("id")

        try:
            for team_id in [home_id, away_id]:
                if team_id not in cache:
                    cache[team_id] = get_team_history(team_id)

            home_rate = first_half_rate(cache[home_id])
            away_rate = first_half_rate(cache[away_id])

            if home_rate is None or away_rate is None:
                print("Insufficient history:", home.get("name"))
                continue

            # Bu deger istatistiksel bir on gostergedir,
            # kalibre edilmis tahmin olasiligi degildir.
            combined = (
                home_rate + away_rate
            ) / 2

            if combined < MIN_RATE:
                continue

            results.append({
                "league": LEAGUES[
                    match["league"]["id"]
                ],
                "home": home.get("name"),
                "away": away.get("name"),
                "home_rate": round(home_rate, 1),
                "away_rate": round(away_rate, 1),
                "combined_rate": round(combined, 1)
            })

        except urllib.error.HTTPError as error:
            print("HTTP ERROR:", error.code)
            if error.code == 429:
                print("Daily or minute API limit reached.")
                break

        except Exception as error:
            print("MATCH ERROR:", error)

    os.makedirs("data", exist_ok=True)

    with open(
        "data/analysis.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("Analysis completed:", len(results))
    print("Fixture count:", len(fixtures))
    print("Selected match count:", len(selected))
    print("Analysis result count:", len(results))


if __name__ == "__main__":
    main()

