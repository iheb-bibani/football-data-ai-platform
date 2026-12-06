from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report


def prepare_match_dataset(features_df: pd.DataFrame) -> pd.DataFrame:
    df = features_df.sort_values(["competition_code", "team_id", "match_ts"]).copy()

    # Décalage d'un match pour n'utiliser que l'historique AVANT le coup d'envoi (zéro data leakage)
    df["pre_rolling_3_points"] = df.groupby(["competition_code", "team_id"])[
        "rolling_3_points"
    ].shift(1)
    df["pre_rolling_3_goals_for"] = df.groupby(["competition_code", "team_id"])[
        "rolling_3_goals_for"
    ].shift(1)

    home = df[df["venue"] == "HOME"][
        [
            "match_id",
            "competition_code",
            "match_ts",
            "team_name",
            "goals_for",
            "goals_against",
            "days_since_prev_match",
            "pre_rolling_3_points",
            "pre_rolling_3_goals_for",
        ]
    ].rename(
        columns={
            "team_name": "home_team",
            "goals_for": "home_goals",
            "goals_against": "away_goals",
            "days_since_prev_match": "home_rest_days",
            "pre_rolling_3_points": "home_form_pts",
            "pre_rolling_3_goals_for": "home_form_gf",
        }
    )

    away = df[df["venue"] == "AWAY"][
        [
            "match_id",
            "team_name",
            "days_since_prev_match",
            "pre_rolling_3_points",
            "pre_rolling_3_goals_for",
        ]
    ].rename(
        columns={
            "team_name": "away_team",
            "days_since_prev_match": "away_rest_days",
            "pre_rolling_3_points": "away_form_pts",
            "pre_rolling_3_goals_for": "away_form_gf",
        }
    )

    merged = pd.merge(home, away, on="match_id").dropna()
    merged = merged.sort_values("match_ts").reset_index(drop=True)

    merged["form_pts_diff"] = merged["home_form_pts"] - merged["away_form_pts"]
    merged["form_gf_diff"] = merged["home_form_gf"] - merged["away_form_gf"]
    merged["rest_days_diff"] = merged["home_rest_days"] - merged["away_rest_days"]

    def get_target(row) -> str:
        if row["home_goals"] > row["away_goals"]:
            return "HOME_WIN"
        if row["home_goals"] < row["away_goals"]:
            return "AWAY_WIN"
        return "DRAW"

    merged["target"] = merged.apply(get_target, axis=1)
    return merged


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    features_path = project_root / "data" / "processed" / "spark_team_features"
    model_dir = project_root / "models"
    model_dir.mkdir(parents=True, exist_ok=True)

    raw_features = pd.read_parquet(features_path)
    dataset = prepare_match_dataset(raw_features)

    feature_cols = [
        "home_form_pts",
        "away_form_pts",
        "form_pts_diff",
        "home_form_gf",
        "away_form_gf",
        "form_gf_diff",
        "home_rest_days",
        "away_rest_days",
        "rest_days_diff",
    ]

    # Split chronologique (80% passé pour entraîner, 20% plus récent pour tester)
    split_idx = int(len(dataset) * 0.8)
    train_df = dataset.iloc[:split_idx]
    test_df = dataset.iloc[split_idx:]

    X_train, y_train = train_df[feature_cols], train_df["target"]
    X_test, y_test = test_df[feature_cols], test_df["target"]

    clf = RandomForestClassifier(
        n_estimators=200, max_depth=5, random_state=42, class_weight="balanced"
    )
    clf.fit(X_train, y_train)

    preds = clf.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"Matchs évalués (split temporel) : {len(test_df)} | Accuracy : {acc:.2%}")
    print(classification_report(y_test, preds, zero_division=0))

    artifact = {"model": clf, "features": feature_cols}
    model_path = model_dir / "match_outcome_rf.joblib"
    joblib.dump(artifact, model_path)
    print(f"Modèle sauvegardé dans : {model_path}")


if __name__ == "__main__":
    main()
