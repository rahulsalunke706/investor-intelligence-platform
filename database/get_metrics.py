from database.db_connection import get_db_connection


def get_metrics() -> list:

    connection = get_db_connection()

    cursor = connection.cursor()

    query = """
    SELECT *
    FROM (
        SELECT *,
               ROW_NUMBER() OVER (
                   PARTITION BY company, year
                   ORDER BY created_at DESC
               ) AS rn
        FROM financial_metrics
    ) t
    WHERE rn = 1
    ORDER BY company
    """

    cursor.execute(query)

    columns = [desc[0] for desc in cursor.description]
    rows = [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]

    cursor.close()
    connection.close()

    return rows