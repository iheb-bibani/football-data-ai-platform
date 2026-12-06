import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import pandas as pd
import requests
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

BASE_URL = "https://api.football-data.org/v4"


class ScoreDetail(BaseModel):
    home: Optional[int] = None
    away: Optional[int] = None


class FullTimeScore(BaseModel):
    fullTime: ScoreDetail


class TeamRef(BaseModel):
    id: int
    name: str


class CompetitionRef(BaseModel):
    code: str
    name: str


class MatchRecord(BaseModel):
    id: int
    utcDate: str
    status: str
    matchday: Optional[int] = None
    homeTeam: TeamRef
    awayTeam: TeamRef
    score: FullTimeScore


def fetch_matches_payload(competition_code: str, api_key: str) -> dict:
    url = f"{BASE_URL}/competitions/{competition_code}/matches"
    headers = {"X-Auth-Token": api_key}
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()


def save_raw_json(payload: dict, competition_code: str, raw_dir: Path) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    file_path = raw_dir / f"matches_{competition_code}_{timestamp}.json"
    file_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return file_path


def validate_and_normalize(payload: dict, competition_code: str) -> pd.DataFrame:
    raw_matches = payload.get("matches", [])
    valid_rows: list[dict] = []
    invalid_count = 0

    for item in raw_matches:
        try:
            m = MatchRecord.model_validate(item)
            valid_rows.append(
                {
                    "match_id": m.id,
                    "competition_code": competition_code,
                    "utc_date": m.utcDate,
                    "status": m.status,
                    "matchday": m.matchday,
                    "home_team_id": m.homeTeam.id,
                    "home_team_name": m.homeTeam.name,
                    "away_team_id": m.awayTeam.id,
                    "away_team_name": m.awayTeam.name,
                    "home_goals": m.score.fullTime.home,
                    "away_goals": m.score.fullTime.away,
                }
            )
        except ValidationError:
            invalid_count += 1

    print(f"[{competition_code}] Validés: {len(valid_rows)} | Rejetés: {invalid_count}")
    return pd.DataFrame(valid_rows)


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    load_dotenv(project_root / ".env")

    api_key = os.getenv("FOOTBALL_API_KEY", "").strip()
    if not api_key or api_key == "ta_cle_api_ici":
        raise RuntimeError(
            "Clé API manquante. Renseigne FOOTBALL_API_KEY dans le fichier .env avant de lancer le script."
        )

    competition_code = os.getenv("COMPETITION_CODE", "FL1")
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    payload = fetch_matches_payload(competition_code, api_key)
    raw_file = save_raw_json(payload, competition_code, raw_dir)
    df = validate_and_normalize(payload, competition_code)

    parquet_path = processed_dir / f"matches_{competition_code}.parquet"
    df.to_parquet(parquet_path, index=False)
    print(f"JSON brut enregistré : {raw_file}")
    print(f"Parquet enregistré : {parquet_path} ({len(df)} lignes)")


if __name__ == "__main__":
    main()
