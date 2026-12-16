import pandas as pd


def get_summary(transactions_df):
    if transactions_df.empty:
        return {"income": 0.0, "expenses": 0.0, "savings": 0.0}

    income = transactions_df.loc[
        transactions_df["transaction_type"] == "Income", "amount"
    ].sum()
    expenses = transactions_df.loc[
        transactions_df["transaction_type"] == "Expense", "amount"
    ].sum()

    return {
        "income": float(income),
        "expenses": float(expenses),
        "savings": float(income - expenses)
    }


def monthly_expense_data(transactions_df):
    if transactions_df.empty:
        return pd.DataFrame(columns=["Month", "Expenses"])

    expenses = transactions_df[
        transactions_df["transaction_type"] == "Expense"
    ].copy()

    if expenses.empty:
        return pd.DataFrame(columns=["Month", "Expenses"])

    expenses["Month"] = expenses["transaction_date"].dt.to_period("M").astype(str)
    return (
        expenses.groupby("Month", as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "Expenses"})
        .sort_values("Month")
    )


def category_expense_data(transactions_df, month=None):
    if transactions_df.empty:
        return pd.DataFrame(columns=["Category", "Expenses"])

    expenses = transactions_df[
        transactions_df["transaction_type"] == "Expense"
    ].copy()

    if month:
        expenses = expenses[
            expenses["transaction_date"].dt.strftime("%Y-%m") == month
        ]

    if expenses.empty:
        return pd.DataFrame(columns=["Category", "Expenses"])

    return (
        expenses.groupby("category", as_index=False)["amount"]
        .sum()
        .rename(columns={"category": "Category", "amount": "Expenses"})
        .sort_values("Expenses", ascending=False)
    )
