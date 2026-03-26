import pandas as pd
import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def clean_cpi_data():
    print("Cleaning CPI data...")
    conn = get_connection()

    df = pd.read_sql("SELECT * FROM cpi_data", conn)
    conn.close()

    # Clean category names
    df["category"] = df["category"].str.strip().str.title()

    # Round percentages
    df["annual_change_pct"] = df["annual_change_pct"].round(2)

    # Add severity label
    def label_severity(pct):
        if pct >= 10:
            return "Critical"
        elif pct >= 5:
            return "High"
        elif pct >= 3:
            return "Moderate"
        else:
            return "Low"

    df["severity"] = df["annual_change_pct"].apply(label_severity)

    # Save cleaned version back to MySQL
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clean_cpi (
            id                INT AUTO_INCREMENT PRIMARY KEY,
            category          VARCHAR(100),
            annual_change_pct DECIMAL(5,2),
            period            VARCHAR(20),
            source            VARCHAR(50),
            severity          VARCHAR(20)
        )
    """)

    cursor.execute("TRUNCATE TABLE clean_cpi")

    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO clean_cpi
                (category, annual_change_pct, period, source, severity)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            row["category"],
            float(row["annual_change_pct"]),
            row["period"],
            row["source"],
            row["severity"]
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Cleaned {len(df)} CPI rows — saved to clean_cpi table")
    print(df[["category", "annual_change_pct", "severity"]].to_string(index=False))
    return df


def clean_inflation_history():
    print("\nCleaning inflation history...")
    conn = get_connection()

    df = pd.read_sql("SELECT * FROM inflation_history", conn)
    conn.close()

    # Round values
    df["food_inflation"] = df["food_inflation"].round(2)
    df["overall_cpi"]    = df["overall_cpi"].round(2)

    # Add difference column — is food inflation worse than overall?
    df["food_vs_overall"] = (df["food_inflation"] - df["overall_cpi"]).round(2)
    df["food_worse"]      = df["food_vs_overall"] > 0

    # Save back to MySQL
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clean_inflation (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            period         VARCHAR(20),
            food_inflation DECIMAL(5,2),
            overall_cpi    DECIMAL(5,2),
            food_vs_overall DECIMAL(5,2),
            food_worse     BOOLEAN,
            source         VARCHAR(50)
        )
    """)

    cursor.execute("TRUNCATE TABLE clean_inflation")

    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO clean_inflation
                (period, food_inflation, overall_cpi, food_vs_overall, food_worse, source)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            row["period"],
            float(row["food_inflation"]),
            float(row["overall_cpi"]),
            float(row["food_vs_overall"]),
            bool(row["food_worse"]),
            row["source"]
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Cleaned {len(df)} inflation rows — saved to clean_inflation table")
    print(df[["period", "food_inflation", "overall_cpi", "food_vs_overall"]].to_string(index=False))
    return df


def run_cleaning():
    print("=" * 50)
    print("CLEANING PIPELINE")
    print("=" * 50)
    cpi_df      = clean_cpi_data()
    inflation_df = clean_inflation_history()
    print("\n" + "=" * 50)
    print("Cleaning complete!")
    print(f"Clean CPI rows:       {len(cpi_df)}")
    print(f"Clean inflation rows: {len(inflation_df)}")
    print("=" * 50)
    return cpi_df, inflation_df


if __name__ == "__main__":
    run_cleaning()