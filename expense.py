import pandas as pd
from database import (
    add_transaction, get_transactions, update_transaction, delete_transaction
)

INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Gift", "Other Income"]
EXPENSE_CATEGORIES = [
    "Food", "Travel", "Shopping", "Rent", "Education",
    "Medical", "Entertainment", "Bills", "Other"
]


def create_transaction(user_id, transaction_type, amount, category, description, transaction_date):
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    add_transaction(
        user_id, transaction_type, float(amount), category,
        description.strip(), transaction_date.isoformat()
    )


def load_transactions(user_id):
    rows = get_transactions(user_id)
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=[
            "id", "transaction_type", "amount", "category",
            "description", "transaction_date"
        ])
    df["transaction_date"] = pd.to_datetime(df["transaction_date"])
    df["amount"] = pd.to_numeric(df["amount"])
    return df


def edit_transaction(user_id, transaction_id, transaction_type, amount, category, description, transaction_date):
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    update_transaction(
        user_id, int(transaction_id), transaction_type, float(amount),
        category, description.strip(), transaction_date.isoformat()
    )


def remove_transaction(user_id, transaction_id):
    delete_transaction(user_id, int(transaction_id))
