from database.db_connection import get_db_connection


def main():

    connection = get_db_connection()

    print("✅ PostgreSQL Connected Successfully")

    connection.close()

    print("✅ Connection Closed")


if __name__ == "__main__":
    main()