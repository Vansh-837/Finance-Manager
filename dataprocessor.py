import pymysql
from config import engine


def store_transactions(user_id: str, extracted_data: dict, original_message: str):
    connection = engine.raw_connection()
    cursor = connection.cursor()

    def insert_transaction(tx_type, tx):
        amount = tx["amount"]
        category = tx["category"]
        subcategory = tx.get("subcategory") or tx.get("sub_category")
        transaction_date = tx.get("transaction_date")
        current_date = tx.get("current_date")

        sql = '''
            INSERT INTO Transactions (UserId, Type, amount, Category, Subcategory, TransactionDate, CreatedAt, Message)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        '''
        values = (
            user_id,
            tx["type"],  # Either 'credit' or 'debit'
            amount,
            category,
            subcategory,
            transaction_date,
            current_date,
            original_message
        )
        cursor.execute(sql, values)

    for tx in extracted_data.get("Data of expenses", []):
        insert_transaction("debit", tx)

    for tx in extracted_data.get("Data of earnings", []):
        insert_transaction("credit", tx)

    connection.commit()
    cursor.close()
    connection.close()
    print("[DB] Transactions successfully stored.")
