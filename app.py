from datetime import date
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st

from database import init_db
from auth import register_user, login_user
from expense import (
    INCOME_CATEGORIES, EXPENSE_CATEGORIES,
    create_transaction, load_transactions,
    edit_transaction, remove_transaction
)
from budget import (
    set_budget, load_budgets, remove_budget, calculate_budget_status
)
from analytics import get_summary, monthly_expense_data, category_expense_data
from prediction import predict_next_month, evaluate_with_mae

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

init_db()


st.markdown("""
<style>
    .main {
        background-color: var(--background-color);
    }

    div[data-testid="stMetric"] {
        background-color: var(--secondary-background-color);
        color: var(--text-color);
        border: 1px solid rgba(128, 128, 128, 0.25);
        padding: 16px;
        border-radius: 12px;
    }

    div[data-testid="stMetric"] label {
        color: var(--text-color) !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: var(--text-color) !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        color: var(--text-color) !important;
    }
</style>
""", unsafe_allow_html=True)



def show_authentication():
    st.title("💰 Smart Personal Expense Tracker")
    st.write("Track your money, manage budgets and understand your spending.")

    login_tab, register_tab = st.tabs(["Login", "Create account"])

    with login_tab:
        st.subheader("Welcome back")
        with st.form("login_form"):
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Login", use_container_width=True)
            if submitted:
                if login_user(username, password):
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Incorrect username or password.")

    with register_tab:
        st.subheader("Create your account")
        with st.form("register_form"):
            new_username = st.text_input("Choose a username", key="new_username")
            new_password = st.text_input("Choose a password", type="password", key="new_password")
            confirm_password = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Register", use_container_width=True)

            if submitted:
                if new_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success, message = register_user(new_username, new_password)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)


def format_rupees(value):
    return f"₹{value:,.2f}"


def dashboard_page(user_id, df):
    st.title("📊 Financial Dashboard")
    st.caption("Your personal financial overview")

    summary = get_summary(df)
    today_month = date.today().strftime("%Y-%m")
    current_month_df = df[
        df["transaction_date"].dt.strftime("%Y-%m") == today_month
    ] if not df.empty else df
    current_summary = get_summary(current_month_df)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Income", format_rupees(summary["income"]))
    c2.metric("Total Expenses", format_rupees(summary["expenses"]))
    c3.metric("Net Savings", format_rupees(summary["savings"]))
    c4.metric("This Month Expenses", format_rupees(current_summary["expenses"]))

    st.subheader("💡 Saving suggestions")
    if summary["income"] == 0 and summary["expenses"] > 0:
        st.warning("You have recorded expenses but no income yet. Add your income entries to understand your savings accurately.")
    elif summary["expenses"] > summary["income"]:
        st.warning("Your recorded expenses are higher than your income. Review non-essential spending and your category-wise expenses.")
    else:
        st.success("Your recorded income covers your expenses. Keep tracking your spending and review your largest expense category each month.")

    current_categories = category_expense_data(df, today_month)
    if not current_categories.empty:
        top_category = current_categories.iloc[0]
        st.info(f"Your highest spending category this month is {top_category['Category']} ({format_rupees(top_category['Expenses'])}). Consider setting or reviewing its monthly budget.")

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("Monthly Expense Trend")
        monthly = monthly_expense_data(df)
        if not monthly.empty:
            fig = px.line(
                monthly, x="Month", y="Expenses", markers=True,
                title="Expenses by month"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Add expense transactions to see the monthly trend.")

    with right:
        st.subheader("Expense by Category")
        category_data = category_expense_data(df, today_month)
        if not category_data.empty:
            fig = px.pie(
                category_data, names="Category", values="Expenses",
                hole=0.55, title="Current month category split"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No expense data for this month yet.")

    st.subheader("Recent Transactions")
    if not df.empty:
        display_df = df.copy()
        display_df["transaction_date"] = display_df["transaction_date"].dt.strftime("%d %b %Y")
        display_df["amount"] = display_df["amount"].map(format_rupees)
        st.dataframe(
            display_df[["transaction_date", "transaction_type", "category", "description", "amount"]].head(8),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No transactions yet. Open Add Transaction to record your first entry.")


def transaction_page(user_id, df):
    st.title("💳 Transaction Management")
    add_tab, manage_tab = st.tabs(["Add transaction", "Edit / delete transaction"])

    with add_tab:
        with st.form("add_transaction_form", clear_on_submit=True):
            transaction_type = st.selectbox("Transaction type", ["Expense", "Income"])
            categories = EXPENSE_CATEGORIES if transaction_type == "Expense" else INCOME_CATEGORIES
            category = st.selectbox("Category", categories)
            amount = st.number_input("Amount (₹)", min_value=0.0, step=100.0, format="%.2f")
            transaction_date = st.date_input("Date", value=date.today())
            description = st.text_input("Description", placeholder="Example: Lunch with friends")
            submitted = st.form_submit_button("Save transaction", use_container_width=True)

            if submitted:
                if amount <= 0:
                    st.error("Enter an amount greater than zero.")
                else:
                    create_transaction(
                        user_id, transaction_type, amount, category,
                        description, transaction_date
                    )
                    st.success("Transaction saved.")
                    st.rerun()

    with manage_tab:
        if df.empty:
            st.info("There are no transactions to edit.")
        else:
            options = {
                f"#{int(row.id)} | {row.transaction_type} | {row.category} | ₹{row.amount:.2f} | {row.transaction_date.date()}": int(row.id)
                for row in df.itertuples()
            }
            selected_label = st.selectbox("Choose a transaction", list(options.keys()))
            selected_id = options[selected_label]
            selected = df[df["id"] == selected_id].iloc[0]

            with st.form("edit_transaction_form"):
                current_type = selected["transaction_type"]
                type_index = ["Expense", "Income"].index(current_type)
                new_type = st.selectbox("Type", ["Expense", "Income"], index=type_index)
                categories = EXPENSE_CATEGORIES if new_type == "Expense" else INCOME_CATEGORIES
                old_category = selected["category"]
                category_index = categories.index(old_category) if old_category in categories else 0
                new_category = st.selectbox("Category", categories, index=category_index)
                new_amount = st.number_input(
                    "Amount (₹)", min_value=0.01, value=float(selected["amount"]), step=100.0
                )
                new_date = st.date_input(
                    "Date", value=selected["transaction_date"].date()
                )
                new_description = st.text_input(
                    "Description", value=selected["description"] or ""
                )
                save = st.form_submit_button("Update transaction")
                if save:
                    edit_transaction(
                        user_id, selected_id, new_type, new_amount,
                        new_category, new_description, new_date
                    )
                    st.success("Transaction updated.")
                    st.rerun()

            if st.button("Delete selected transaction", type="secondary"):
                remove_transaction(user_id, selected_id)
                st.success("Transaction deleted.")
                st.rerun()


def budget_page(user_id, df):
    st.title("🎯 Monthly Budget Management")
    month = st.date_input("Select a month", value=date.today().replace(day=1))
    month_key = month.strftime("%Y-%m")

    with st.form("budget_form"):
        category = st.selectbox("Expense category", EXPENSE_CATEGORIES)
        amount = st.number_input("Monthly budget (₹)", min_value=0.0, step=500.0)
        submitted = st.form_submit_button("Save budget")
        if submitted:
            if amount <= 0:
                st.error("Budget must be greater than zero.")
            else:
                set_budget(user_id, month_key, category, amount)
                st.success("Budget saved.")
                st.rerun()

    budgets = load_budgets(user_id, month_key)
    status = calculate_budget_status(budgets, df, month_key)

    st.subheader(f"Budget status – {month_key}")
    if status.empty:
        st.info("No budgets created for this month.")
    else:
        for _, row in status.iterrows():
            used_percent = float(row["Used (%)"])
            st.write(f"**{row['Category']}** — spent {format_rupees(row['Spent'])} of {format_rupees(row['Budget'])}")
            progress = min(max(used_percent / 100, 0.0), 1.0)
            st.progress(progress)
            if used_percent >= 100:
                st.error(f"Budget exceeded for {row['Category']}.")
            elif used_percent >= 90:
                st.warning(f"You have used {used_percent}% of your {row['Category']} budget.")
            else:
                st.success(f"{used_percent}% used. Remaining: {format_rupees(row['Remaining'])}")

    all_budgets = load_budgets(user_id)
    if not all_budgets.empty:
        st.subheader("Saved budgets")
        st.dataframe(all_budgets, use_container_width=True, hide_index=True)
        budget_options = {
            f"{row['month']} | {row['category']} | ₹{row['amount']:.2f}": row["id"]
            for row in all_budgets.to_dict("records")
        }
        selected = st.selectbox("Select a budget to delete", list(budget_options.keys()))
        if st.button("Delete selected budget"):
            remove_budget(user_id, budget_options[selected])
            st.success("Budget deleted.")
            st.rerun()


def analytics_page(df):
    st.title("📈 Expense Analytics")
    if df.empty:
        st.info("Add transactions to view analytics.")
        return

    min_date = df["transaction_date"].min().date()
    max_date = df["transaction_date"].max().date()
    start_date, end_date = st.date_input(
        "Select date range", value=(min_date, max_date),
        min_value=min_date, max_value=max_date
    ) if min_date != max_date else (min_date, max_date)

    filtered = df[
        (df["transaction_date"].dt.date >= start_date) &
        (df["transaction_date"].dt.date <= end_date)
    ]

    summary = get_summary(filtered)
    c1, c2, c3 = st.columns(3)
    c1.metric("Income", format_rupees(summary["income"]))
    c2.metric("Expenses", format_rupees(summary["expenses"]))
    c3.metric("Savings", format_rupees(summary["savings"]))

    category_data = category_expense_data(filtered)
    if not category_data.empty:
        st.subheader("Category-wise expenses")
        st.bar_chart(category_data.set_index("Category"))

    monthly = monthly_expense_data(filtered)
    if not monthly.empty:
        st.subheader("Monthly expenses")
        st.line_chart(monthly.set_index("Month"))


def prediction_page(df):
    st.title("🤖 Future Expense Prediction")
    st.write(
        "This page uses your historical monthly expenses to estimate the next month's spending."
    )
    result = predict_next_month(df)

    if not result["available"]:
        st.warning(result["message"])
        st.info("Record expenses across at least three different calendar months.")
        if not result["history"].empty:
            st.dataframe(result["history"], use_container_width=True, hide_index=True)
        return

    next_month = (pd.Period(date.today(), freq="M") + 1).strftime("%B %Y")
    c1, c2 = st.columns(2)
    c1.metric(f"Linear Regression estimate – {next_month}", format_rupees(result["prediction"]))
    c2.metric("3-month Moving Average", format_rupees(result["moving_average"]))

    st.caption(
        "These are estimates based on past recorded expenses, not guaranteed future costs."
    )
    history = result["history"].copy()
    history["Type"] = "Actual"
    predicted_row = pd.DataFrame({
        "Month": [(
            pd.Period(history["Month"].iloc[-1], freq="M") + 1
        ).strftime("%Y-%m")],
        "Expenses": [result["prediction"]],
        "Type": ["Predicted"]
    })
    chart_data = pd.concat([history, predicted_row], ignore_index=True)
    st.subheader("Actual and predicted expenses")
    fig = px.line(
        chart_data, x="Month", y="Expenses", color="Type",
        markers=True, title="Monthly expense forecast"
    )
    st.plotly_chart(fig, use_container_width=True)

    mae = evaluate_with_mae(df)
    if mae is not None:
        st.metric("Historical test MAE", format_rupees(mae))
        st.caption("MAE is the average absolute prediction error in a simple walk-forward test.")
    else:
        st.info("Add at least four months of expense history to calculate a basic historical MAE.")


def main():
    if "user_id" not in st.session_state:
        show_authentication()
        return

    user_id = st.session_state.user_id
    username = st.session_state.username

    with st.sidebar:
        st.title("💰 Expense Tracker")
        st.write(f"Logged in as **{username}**")
        page = st.radio(
            "Navigation",
            ["Dashboard", "Transactions", "Budgets", "Analytics", "Prediction"]
        )
        st.divider()
        if st.button("Logout", use_container_width=True):
            st.session_state.pop("user_id", None)
            st.session_state.pop("username", None)
            st.rerun()

    df = load_transactions(user_id)

    if not df.empty:
        export_df = df.copy()
        export_df["transaction_date"] = export_df["transaction_date"].dt.strftime("%Y-%m-%d")
        csv_data = export_df.to_csv(index=False).encode("utf-8")
        st.sidebar.download_button(
            "Download transactions CSV",
            data=csv_data,
            file_name="my_transactions.csv",
            mime="text/csv",
            use_container_width=True
        )

        excel_buffer = BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            export_df.to_excel(writer, index=False, sheet_name="Transactions")
        st.sidebar.download_button(
            "Download transactions Excel",
            data=excel_buffer.getvalue(),
            file_name="my_transactions.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    if page == "Dashboard":
        dashboard_page(user_id, df)
    elif page == "Transactions":
        transaction_page(user_id, df)
    elif page == "Budgets":
        budget_page(user_id, df)
    elif page == "Analytics":
        analytics_page(df)
    elif page == "Prediction":
        prediction_page(df)

    st.sidebar.divider()
    st.sidebar.caption("Smart Personal Expense Tracking System")


if __name__ == "__main__":
    main()
