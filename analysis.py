import pandas as pd
import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def most_inflated_categories():
    print("\n--- Most Inflated Categories ---")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            category,
            annual_change_pct,
            severity,
            period
        FROM clean_cpi
        ORDER BY annual_change_pct DESC
    """, conn)
    conn.close()
    print(df.to_string(index=False))
    return df


def food_vs_overall_trend():
    print("\n--- Food Inflation vs Overall CPI Trend ---")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            period,
            food_inflation,
            overall_cpi,
            food_vs_overall,
            CASE
                WHEN food_worse = 1 THEN 'Food worse than CPI'
                ELSE 'Food better than CPI'
            END AS verdict
        FROM clean_inflation
        ORDER BY period
    """, conn)
    conn.close()
    print(df.to_string(index=False))
    return df


def worst_periods_for_food():
    print("\n--- Worst Periods for Food Inflation ---")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            period,
            food_inflation,
            overall_cpi,
            food_vs_overall
        FROM clean_inflation
        WHERE food_inflation = (
            SELECT MAX(food_inflation)
            FROM clean_inflation
        )
    """, conn)
    conn.close()
    print(df.to_string(index=False))
    return df


def average_inflation_by_year():
    print("\n--- Average Inflation by Year ---")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            LEFT(period, 4)            AS year,
            ROUND(AVG(food_inflation), 2) AS avg_food_inflation,
            ROUND(AVG(overall_cpi), 2)    AS avg_overall_cpi,
            COUNT(*)                   AS quarters_counted
        FROM clean_inflation
        GROUP BY LEFT(period, 4)
        ORDER BY year
    """, conn)
    conn.close()
    print(df.to_string(index=False))
    return df


def high_severity_categories():
    print("\n--- High + Critical Severity Categories ---")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT
            category,
            annual_change_pct,
            severity
        FROM clean_cpi
        WHERE severity IN ('High', 'Critical')
        ORDER BY annual_change_pct DESC
    """, conn)
    conn.close()
    print(df.to_string(index=False))
    return df


def summary_stats():
    print("\n--- Summary Statistics ---")
    conn = get_connection()

    # Overall averages
    df = pd.read_sql("""
        SELECT
            ROUND(AVG(food_inflation), 2)  AS avg_food_inflation,
            ROUND(MAX(food_inflation), 2)  AS max_food_inflation,
            ROUND(MIN(food_inflation), 2)  AS min_food_inflation,
            ROUND(AVG(overall_cpi), 2)     AS avg_overall_cpi,
            COUNT(*)                       AS total_periods
        FROM clean_inflation
    """, conn)
    conn.close()

    print(f"Average food inflation:  {df['avg_food_inflation'][0]}%")
    print(f"Peak food inflation:     {df['max_food_inflation'][0]}%")
    print(f"Lowest food inflation:   {df['min_food_inflation'][0]}%")
    print(f"Average overall CPI:     {df['avg_overall_cpi'][0]}%")
    print(f"Periods analysed:        {df['total_periods'][0]}")
    return df


def run_analysis():
    print("=" * 55)
    print("AUSTRALIAN COST OF LIVING — SQL ANALYSIS")
    print("=" * 55)

    inflated   = most_inflated_categories()
    trend      = food_vs_overall_trend()
    worst      = worst_periods_for_food()
    yearly     = average_inflation_by_year()
    high_sev   = high_severity_categories()
    stats      = summary_stats()

    print("\n" + "=" * 55)
    print("Analysis complete — all queries ran successfully!")
    print("These insights will power your Streamlit dashboard.")
    print("=" * 55)

    return {
        "inflated":  inflated,
        "trend":     trend,
        "worst":     worst,
        "yearly":    yearly,
        "high_sev":  high_sev,
        "stats":     stats
    }


if __name__ == "__main__":
    run_analysis()