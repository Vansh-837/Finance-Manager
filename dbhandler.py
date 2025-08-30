# dbhandler.py
from config import engine
from sqlalchemy import text
from datetime import datetime

def store_transaction(userid, transaction_type, amount, category, subcategory, transaction_date, message):
    query = text("""
        INSERT INTO TransactionData (userid, type, amt, category, subcategory, TransactionDate, entry_date, message)
        VALUES (:userid, :type, :amt, :category, :subcategory, :transaction_date, :entry_date, :message)
    """)

    with engine.connect() as conn:
        conn.execute(query, {
            "userid": userid,
            "type": transaction_type,
            "amt": amount,
            "category": category,
            "subcategory": subcategory,
            "TransactionDate": transaction_date,
            "entry_date": datetime.now(),
            "message": message
        })
        conn.commit()

def run_sql_and_get_result(query_str: str):
    query = text(query_str)
    with engine.connect() as conn:
        result = conn.execute(query)
        rows = result.fetchall()
        return [dict(row._mapping) for row in rows]
