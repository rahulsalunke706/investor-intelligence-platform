import re
from database.db_connection import get_db_connection

def clean_number(value):

    if value is None:
        return None

    if isinstance(value, (int, float)):
        return int(value)

    cleaned = re.sub(
        r"[^0-9]",
        "",
        str(value)
    )

    return int(cleaned) if cleaned else None

def save_metrics(
    company: str,
    year: str,
    metrics: dict
) -> None: 
    
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO financial_metrics (
        company,
        year,
        revenue,
        net_income,
        operating_income,
        cash_flow,
        total_assets,
        total_liabilities,
        risk_factors,
        growth_drivers
    )
    VALUES (
        %s, %s, %s, %s, %s,
        %s, %s, %s, %s, %s
    )
    """
    values = (
        company,
        year,
        clean_number(metrics.get("revenue")),
        clean_number(metrics.get("net_income")),
        clean_number(metrics.get("operating_income")),
        clean_number(metrics.get("cash_flow")),
        clean_number(metrics.get("total_assets")),
        clean_number(metrics.get("total_liabilities")),
        metrics.get("risk_factors"),
        metrics.get("growth_drivers"),
    )
    cursor.execute(
        query,
        values
    )
    connection.commit()

    cursor.close()
    connection.close()
    
    print(
        f"Metrics saved for {company} ({year})"
    )

    

    