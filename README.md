# Smart Personal Expense Tracking and Future Expense Prediction System

A beginner-friendly BTech final-year project built with Python, Streamlit, SQLite, Pandas, Plotly and Scikit-learn.

## Features
- User registration, login and logout
- Password hashing using PBKDF2
- Income and expense CRUD operations
- Categories and transaction history
- Monthly category budgets and warning messages
- Financial dashboard and analytics
- Monthly expense prediction using Linear Regression
- Three-month Moving Average comparison
- Basic walk-forward MAE evaluation
- CSV export is available from the Transactions page instructions below

## Requirements
- Python 3.10 or later recommended
- VS Code (or another Python editor)

## Setup on Windows

Open a terminal inside this project folder.

```bash
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

The browser should open the application.

## Database
The SQLite database is created automatically at `data/expense.db` the first time the app runs.

## How to use
1. Create an account using the Create account tab.
2. Log in.
3. Add income and expense transactions.
4. Set monthly budgets in the Budgets page.
5. View charts in Dashboard and Analytics.
6. Open Prediction after recording expenses across at least three different months.

## Machine Learning notes
- Linear Regression is trained on the user's monthly expense totals.
- A three-month Moving Average is shown as a simple comparison.
- The app requires at least three months of data before showing a forecast.
- The MAE calculation uses a simple walk-forward evaluation and requires at least four months.
- Forecasts are estimates, not financial guarantees. More months of representative data generally make evaluation more meaningful.

## Important limitations
- Transactions are entered manually; this version does not connect to bank accounts.
- This is an educational project, not a financial product.
- For real deployment, add HTTPS, stronger session controls, database backups, rate limiting, and security review.
