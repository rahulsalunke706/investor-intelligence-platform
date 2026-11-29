from database.get_metrics import get_metrics


def main():

    rows = get_metrics()

    print(f"\nRetrieved {len(rows)} record(s)\n")

    for record in rows:
        print(record)
        print("-" * 80)


if __name__ == "__main__":
    main()