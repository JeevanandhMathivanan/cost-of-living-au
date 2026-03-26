import mysql.connector
import pandas as pd
from datetime import datetime
from config import DB_CONFIG


def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as e:
        print(f"Connection failed: {e}")
        raise


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cpi_data (
            id                INT AUTO_INCREMENT PRIMARY KEY,
            category          VARCHAR(100) NOT NULL,
            annual_change_pct DECIMAL(5,2) NOT NULL,
            period            VARCHAR(20)  NOT NULL,
            source            VARCHAR(50),
            date_fetched      DATE
        )
    """)
    print("Table cpi_data ready")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inflation_history (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            period         VARCHAR(20)  NOT NULL,
            food_inflation DECIMAL(5,2),
            overall_cpi    DECIMAL(5,2),
            source         VARCHAR(50)
        )
    """)
    print("Table inflation_history ready")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id           INT AUTO_INCREMENT PRIMARY KEY,
            store        VARCHAR(50),
            name         VARCHAR(200) NOT NULL,
            price        DECIMAL(10,2),
            was_price    DECIMAL(10,2),
            unit         VARCHAR(50),
            category     VARCHAR(100),
            date_scraped DATE
        )
    """)
    print("Table products ready")

    conn.commit()
    cursor.close()
    conn.close()
    print("\nAll tables created successfully in MySQL")


def load_cpi_data():
    print("\nLoading CPI data...")
    try:
        df = pd.read_csv("cpi_data.csv")
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("TRUNCATE TABLE cpi_data")

        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO cpi_data
                    (category, annual_change_pct, period, source, date_fetched)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                str(row["category"]),
                float(row["annual_change_pct"]),
                str(row["period"]),
                str(row.get("source", "ABS")),
                str(row.get("date_fetched", datetime.today().strftime("%Y-%m-%d")))
            ))

        conn.commit()
        cursor.close()
        conn.close()
        print(f"Loaded {len(df)} CPI rows into MySQL")

    except FileNotFoundError:
        print("cpi_data.csv not found — run scraper.py first")
    except Exception as e:
        print(f"CPI load error: {e}")


def load_inflation_history():
    print("\nLoading inflation history...")
    try:
        df = pd.read_csv("inflation_history.csv")
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("TRUNCATE TABLE inflation_history")

        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO inflation_history
                    (period, food_inflation, overall_cpi, source)
                VALUES (%s, %s, %s, %s)
            """, (
                str(row["period"]),
                float(row["food_inflation"]),
                float(row["overall_cpi"]),
                str(row.get("source", "ABS/RBA"))
            ))

        conn.commit()
        cursor.close()
        conn.close()
        print(f"Loaded {len(df)} inflation history rows into MySQL")

    except FileNotFoundError:
        print("inflation_history.csv not found — run scraper.py first")
    except Exception as e:
        print(f"Inflation history load error: {e}")


def load_products():
    print("\nLoading products...")
    try:
        df = pd.read_csv("raw_prices.csv")

        if len(df) == 0:
            print("No products found in raw_prices.csv")
            return

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("TRUNCATE TABLE products")

        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO products
                    (store, name, price, was_price, unit, category, date_scraped)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                str(row.get("store", "")),
                str(row.get("name", "")),
                float(row["price"])     if pd.notna(row.get("price"))     else None,
                float(row["was_price"]) if pd.notna(row.get("was_price")) else None,
                str(row.get("unit", "")),
                str(row.get("category", "")),
                str(row.get("date_scraped",
                    datetime.today().strftime("%Y-%m-%d")))
            ))

        conn.commit()
        cursor.close()
        conn.close()
        print(f"Loaded {len(df)} products into MySQL")

    except FileNotFoundError:
        print("raw_prices.csv not found — run scraper.py first")
    except Exception as e:
        print(f"Products load error: {e}")


def verify_database():
    print("\n" + "="*50)
    print("DATABASE VERIFICATION")
    print("="*50)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM cpi_data")
    print(f"CPI categories:    {cursor.fetchone()[0]} rows")

    cursor.execute("SELECT COUNT(*) FROM inflation_history")
    print(f"Inflation history: {cursor.fetchone()[0]} rows")

    cursor.execute("SELECT COUNT(*) FROM products")
    print(f"Products:          {cursor.fetchone()[0]} rows")

    print("\nTop inflated categories (real ABS data):")
    cursor.execute("""
        SELECT category, annual_change_pct, period
        FROM cpi_data
        ORDER BY annual_change_pct DESC
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]:<40} {row[1]:>6}%   ({row[2]})")

    print("\nInflation trend (food vs overall CPI):")
    cursor.execute("""
        SELECT period, food_inflation, overall_cpi
        FROM inflation_history
        ORDER BY period
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]}   Food: {row[1]}%   Overall CPI: {row[2]}%")

    cursor.close()
    conn.close()
    print("="*50)


def get_cpi_data():
    conn = get_connection()
    df = pd.read_sql(
        "SELECT * FROM cpi_data ORDER BY annual_change_pct DESC",
        conn
    )
    conn.close()
    return df


def get_inflation_history():
    conn = get_connection()
    df = pd.read_sql(
        "SELECT * FROM inflation_history ORDER BY period",
        conn
    )
    conn.close()
    return df


def get_products():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()
    return df


if __name__ == "__main__":
    print("Starting database setup...")
    print(f"Connecting to MySQL at {DB_CONFIG['host']}...")

    create_tables()
    load_cpi_data()
    load_inflation_history()
    load_products()
    verify_database()

    print("\nDone! Your MySQL database is ready.")