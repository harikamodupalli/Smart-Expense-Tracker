import pandas as pd
from database import save_budget, get_budgets, delete_budget


def set_budget(user_id, month, category, amount):
    if amount <= 0:
        raise ValueError("Budget must be greater than zero.")
    save_budget(user_id, month, category, float(amount))


def load_budgets(user_id, month=None):
    return pd.DataFrame(get_budgets(user_id, month))


def remove_budget(user_id, budget_id):
    delete_budget(user_id, int(budget_id))


def calculate_budget_status(budgets_df, transactions_df, month):
    if budgets_df.empty:
        return pd.DataFrame()

    month_expenses = transactions_df[
        (transactions_df["transaction_type"] == "Expense") &
        (transactions_df["transaction_date"].dt.strftime("%Y-%m") == month)
    ] if not transactions_df.empty else pd.DataFrame()

    results = []
    for _, budget in budgets_df.iterrows():
        spent = 0.0
        if not month_expenses.empty:
            spent = month_expenses.loc[
                month_expenses["category"] == budget["category"], "amount"
            ].sum()

        limit_amount = float(budget["amount"])
        percent = (spent / limit_amount * 100) if limit_amount else 0
        results.append({
            "Category": budget["category"],
            "Budget": limit_amount,
            "Spent": float(spent),
            "Remaining": limit_amount - float(spent),
            "Used (%)": round(percent, 1)
        })

    return pd.DataFrame(results)
