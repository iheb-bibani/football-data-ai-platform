from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window


def build_team_match_log(df_matches):
    finished = df_matches.filter(F.col("status") == "FINISHED")

    home_df = finished.select(
        F.col("match_id"),
        F.col("competition_code"),
        F.to_timestamp("utc_date").alias("match_ts"),
        F.col("matchday"),
        F.col("home_team_id").alias("team_id"),
        F.col("home_team_name").alias("team_name"),
        F.lit("HOME").alias("venue"),
        F.col("home_goals").alias("goals_for"),
        F.col("away_goals").alias("goals_against"),
        F.when(F.col("home_goals") > F.col("away_goals"), F.lit(3))
        .when(F.col("home_goals") == F.col("away_goals"), F.lit(1))
        .otherwise(F.lit(0))
        .alias("points"),
    )

    away_df = finished.select(
        F.col("match_id"),
        F.col("competition_code"),
        F.to_timestamp("utc_date").alias("match_ts"),
        F.col("matchday"),
        F.col("away_team_id").alias("team_id"),
        F.col("away_team_name").alias("team_name"),
        F.lit("AWAY").alias("venue"),
        F.col("away_goals").alias("goals_for"),
        F.col("home_goals").alias("goals_against"),
        F.when(F.col("away_goals") > F.col("home_goals"), F.lit(3))
        .when(F.col("away_goals") == F.col("home_goals"), F.lit(1))
        .otherwise(F.lit(0))
        .alias("points"),
    )

    return home_df.unionByName(away_df)


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    input_pattern = str(project_root / "data" / "processed" / "matches_*.parquet")
    output_dir = str(project_root / "data" / "processed" / "spark_team_features")

    spark = (
        SparkSession.builder.appName("FootballTeamFeaturesSpark")
        .master("local[*]")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    df_matches = spark.read.parquet(input_pattern)
    team_log = build_team_match_log(df_matches)

    w_ordered = Window.partitionBy("competition_code", "team_id").orderBy("match_ts")
    w_last_3 = (
        Window.partitionBy("competition_code", "team_id")
        .orderBy("match_ts")
        .rowsBetween(-2, 0)
    )

    features_df = (
        team_log.withColumn(
            "prev_match_ts", F.lag("match_ts").over(w_ordered)
        )
        .withColumn(
            "days_since_prev_match",
            F.round(
                (F.col("match_ts").cast("long") - F.col("prev_match_ts").cast("long"))
                / 86400.0,
                1,
            ),
        )
        .withColumn("cumulative_points", F.sum("points").over(w_ordered))
        .withColumn("cumulative_goals_for", F.sum("goals_for").over(w_ordered))
        .withColumn("rolling_3_points", F.sum("points").over(w_last_3))
        .withColumn("rolling_3_goals_for", F.sum("goals_for").over(w_last_3))
        .drop("prev_match_ts")
    )

    features_df.write.mode("overwrite").parquet(output_dir)
    print(f"Features PySpark écrites dans : {output_dir}")
    features_df.orderBy(F.col("match_ts").desc()).select(
        "team_name",
        "venue",
        "goals_for",
        "goals_against",
        "days_since_prev_match",
        "rolling_3_points",
        "cumulative_points",
    ).show(10, truncate=False)

    spark.stop()


if __name__ == "__main__":
    main()
