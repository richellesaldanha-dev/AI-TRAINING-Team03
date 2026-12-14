import os
import mysql.connector
from dotenv import load_dotenv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

config = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "deliveryiq")
}

def main():
    conn = mysql.connector.connect(**config)
    cur = conn.cursor()
    cur.execute("SHOW TABLES")
    tables = [row[0] for row in cur.fetchall()]
    print(f"Connected to database: {config['database']}")
    print("\nTable row counts:")
    for table in tables:
        # Table names come from SHOW TABLES, not from user input.
        cur.execute(f"SELECT COUNT(*) FROM `{table}`")
        print(f"- {table}: {cur.fetchone()[0]:,} rows")
    print("\nCancellation rate by city:")
    cur.execute("""
        SELECT city, total_orders, cancelled_orders, cancellation_rate_pct
        FROM city_performance
        ORDER BY cancellation_rate_pct DESC
    """)
    for row in cur.fetchall():
        print(row)
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
