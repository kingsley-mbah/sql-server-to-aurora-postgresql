"""Export synthetic MigrationLab tables using a preconfigured secure ODBC DSN.

Requires pyodbc and an installed SQL Server ODBC driver. Credentials and TLS
are managed outside the script by the approved DSN/authentication mechanism.
Run only after source writers have been fenced and transactions drained.
"""
import argparse
import csv
from pathlib import Path

QUERIES = {
    "customers": """SELECT customer_id, customer_name,
                         CASE WHEN notes IS NULL THEN 1 ELSE 0 END AS notes_is_null,
                         COALESCE(notes,N'') AS notes,
                         CONVERT(varchar(19),created_at,120) AS created_at
                  FROM miglab.customers ORDER BY customer_id""",
    "orders": """SELECT order_id, customer_id, amount, status,
                      CONVERT(varchar(19),created_at,120) AS created_at
                 FROM miglab.orders ORDER BY order_id""",
    "migration_marker": """SELECT marker_id,label
                          FROM miglab.migration_marker ORDER BY marker_id""",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dsn", required=True, help="Approved SQL Server ODBC DSN name")
    parser.add_argument("--output", type=Path, default=Path("exports/sqlserver"))
    args = parser.parse_args()
    if not args.dsn or any(ch in args.dsn for ch in ";{}"):
        parser.error("Provide only a DSN name, not a connection string")
    import pyodbc  # optional live-lab dependency
    args.output.mkdir(parents=True, exist_ok=True)
    connection = pyodbc.connect("DSN=" + args.dsn, autocommit=True)
    try:
        cursor = connection.cursor()
        if cursor.execute("SELECT DB_NAME()").fetchone()[0] != "MigrationLab":
            raise RuntimeError("The DSN must connect to the disposable MigrationLab database")
        for table, query in QUERIES.items():
            cursor.execute(query)
            dest = args.output / (table + ".csv")
            with dest.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow([x[0] for x in cursor.description])
                while batch := cursor.fetchmany(2000):
                    writer.writerows(batch)
            print(f"Exported {table}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
