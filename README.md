# Smart Personal Expense Tracking and Future Expense Prediction System

A Python-based personal finance management application that helps users track daily income and expenses, manage monthly budgets, analyze spending patterns, and predict future expenses.

## Project Overview

Managing personal finances is important, but tracking daily transactions and understanding spending habits can be difficult.

The Smart Personal Expense Tracking and Future Expense Prediction System provides a centralized platform to record transactions, monitor budgets, visualize financial data, and estimate future expenses.

## Key Features

- **User Authentication:** User registration, login, and logout.
- **Expense Management:** Add, view, edit, and delete income and expense transactions.
- **Budget Management:** Set monthly budgets for different spending categories.
- **Financial Dashboard:** View total income, total expenses, net savings, and current-month expenses.
- **Data Analytics:** Analyze monthly expense trends and category-wise spending.
- **Expense Prediction:** Estimate future expenses using prediction techniques.
- **Saving Suggestions:** Display suggestions based on recorded spending patterns.
- **Data Export:** Download transaction records in CSV and Excel formats.

## Dashboard Preview

Add your actual application screenshots here.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| SQLite | Database management |
| Pandas | Data processing |
| Plotly | Interactive visualizations |
| Scikit-learn | Machine learning, if used in the prediction module |

## Project Structure

```text
Smart-Expense-Tracker/
│
├── app.py
├── auth.py
├── database.py
├── expense.py
├── budget.py
├── analytics.py
├── prediction.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── data/
    └── expense.db (created locally)
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/harikamodupalli/Smart-Expense-Tracker.git
```

### 2. Open the project folder

```bash
cd Smart-Expense-Tracker
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## Application Modules

1. Authentication Module
2. Transaction Management Module
3. Budget Management Module
4. Financial Dashboard Module
5. Analytics Module
6. Future Expense Prediction Module

## Expected Benefits

- Better visibility into personal spending.
- Improved budget planning.
- Easy tracking of income and expenses.
- Better understanding of spending patterns.
- Support for informed financial decisions.

## Future Enhancements

- Advanced expense forecasting.
- Automated budget alerts.
- Personalized saving recommendations.
- Cloud database integration.
- Mobile-friendly interface.


## 📸 Application Screenshots

### 1. Login Page
![Login Page](screenshots/login.png)

### 2. Financial Dashboard
![Dashboard](screenshots/Dashboard.png)

### 3. Transaction Management
![Transactions](screenshots/Transaction.png)

### 4. Budget Management
![Budgets](screenshots/Budgets.png)

### 5. Expense Analytics
![Analytics](screenshots/Analytics.png)

### 6. Future Expense Prediction
![Prediction](screenshots/Prediction.png)


## Author

**Harika Modupalli**

GitHub: https://github.com/harikamodupalli

---

*Smart Personal Expense Tracking and Future Expense Prediction System – A Python, Streamlit, SQLite and Machine Learning project.*