
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date, datetime
from utils.ai_engine import get_ai_response
from agents.orchestrator import run_money_coach
from agents.safety_agent import safety_agent

from database.auth_manager import init_auth_db

from utils.auth_ui import (
    is_authenticated,
    show_auth_page,
    show_user_profile
)

from database.db_manager import (
    init_db,
    add_transaction,
    get_transactions,
    clear_transactions,
    add_budget,
    get_budgets,
    delete_budget,
    add_goal,
    get_goals,
    update_goal,
    delete_goal,
    save_emergency_plan,
    get_emergency_plan,
    add_subscription,
    get_subscriptions,
    delete_subscription,
    add_debt,
    get_debts,
    delete_debt
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="MoneyMentor",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

CURRENCY = "₹"

init_db()
init_auth_db()


# =====================================================
# PROFESSIONAL INTERFACE DESIGN
# =====================================================

st.markdown("""
<style>

.stApp {
    background-color: #ffffff;
    color: #172b45;
}

/* Streamlit header */

[data-testid="stHeader"] {
    background-color: #ffffff !important;
}

/* Fix heading visibility across all pages */

section[data-testid="stMain"] .block-container,
div[data-testid="stMainBlockContainer"] {
    padding-top: 5rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
    max-width: 100% !important;
}

/* Main headings */

section[data-testid="stMain"] h1 {
    color: #172b45 !important;
    font-size: 2.3rem !important;
    font-weight: 700 !important;
    line-height: 1.3 !important;
    margin-top: 0.5rem !important;
    margin-bottom: 1rem !important;
    padding-top: 0.25rem !important;
}

/* Section headings */

section[data-testid="stMain"] h2 {
    color: #172b45 !important;
    font-weight: 600 !important;
    line-height: 1.4 !important;
    margin-top: 1rem !important;
    margin-bottom: 0.75rem !important;
}

/* Subheadings */

section[data-testid="stMain"] h3 {
    color: #243b53 !important;
    font-weight: 600 !important;
    line-height: 1.4 !important;
    margin-top: 0.75rem !important;
    margin-bottom: 0.5rem !important;
}

/* Dashboard metric labels */

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #334155 !important;
    font-weight: 600 !important;
}

/* Dashboard metric values */

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #172b45 !important;
    font-weight: 700 !important;
}

[data-testid="stMetricDelta"] {
    color: #334155 !important;
}

/* Metric cards */

[data-testid="stMetric"] {
    background-color: #ffffff !important;
}

/* Navy blue sidebar */

[data-testid="stSidebar"] {
    background-color: #142d49 !important;
}

[data-testid="stSidebar"] * {
    color: #ffffff;
}

[data-testid="stSidebar"]
[data-testid="stMarkdownContainer"] p {
    color: #ffffff !important;
}

/* Sidebar dividers */

[data-testid="stSidebar"] hr {
    border-color: #52677d !important;
}

/* Sidebar width */

section[data-testid="stSidebar"] {
    width: 250px !important;
    min-width: 250px !important;
    max-width: 250px !important;
}

/* Sidebar scrolling */

section[data-testid="stSidebar"] > div {
    height: 100vh !important;
    overflow-y: auto !important;
}

/* Main content */

section[data-testid="stMain"] {
    min-width: 0 !important;
}

/* Sidebar buttons */

[data-testid="stSidebar"] button {
    background-color: #243f5c !important;
    border: 1px solid #52677d !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] button p {
    color: #ffffff !important;
}

[data-testid="stSidebar"] button:hover {
    background-color: #365675 !important;
}

/* Financial disclaimer footer */

.moneymentor-footer {
    color: #64748b;
    font-size: 13px;
    text-align: center;
    padding: 20px 10px;
    margin-top: 20px;
}

/* Mobile screen adjustments */

@media (max-width: 768px) {

    section[data-testid="stMain"] .block-container,
    div[data-testid="stMainBlockContainer"] {
        padding-top: 5rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    section[data-testid="stMain"] h1 {
        font-size: 1.8rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# AUTHENTICATION PROTECTION
# =====================================================

if not is_authenticated():

    show_auth_page()

    st.stop()


# =====================================================
# CATEGORIES
# =====================================================

# =====================================================
# SIDEBAR NAVIGATION
# =====================================================


INCOME_CATEGORIES = [
    "Salary",
    "Part-time Work",
    "Freelancing",
    "Scholarship",
    "Business",
    "Other Income"
]

EXPENSE_CATEGORIES = [
    "Food",
    "Transport",
    "Education",
    "Shopping",
    "Rent",
    "Bills",
    "Healthcare",
    "Entertainment",
    "Other"
]


# =====================================================
# SESSION STATE
# =====================================================

def initialize_session():

    defaults = {
        "goals": [],
        "emergency_plan": {},
        "subscriptions": [],
        "debts": [],
        "statement_data": None,
        "confirm_clear": False
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


initialize_session()


# =====================================================
# TRANSACTION FUNCTIONS
# =====================================================

def load_transactions():

    records = get_transactions()

    if not records:

        return pd.DataFrame(columns=[
            "id",
            "Date",
            "Type",
            "Category",
            "Description",
            "Amount"
        ])

    df = pd.DataFrame(records)

    df = df.rename(columns={
        "date": "Date",
        "type": "Type",
        "category": "Category",
        "description": "Description",
        "amount": "Amount"
    })

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    ).fillna(0)

    return df


def refresh_transactions():

    st.session_state.transactions = load_transactions()


def save_transaction(
    transaction_date,
    transaction_type,
    category,
    description,
    amount
):

    new_date = pd.to_datetime(
        transaction_date
    ).strftime("%Y-%m-%d")

    new_description = str(
        description
    ).strip().lower()

    new_amount = round(float(amount), 2)

    existing_records = get_transactions()

    for record in existing_records:

        existing_date = str(record["date"])[:10]

        existing_description = str(
            record["description"] or ""
        ).strip().lower()

        existing_amount = round(
            float(record["amount"]),
            2
        )

        if (
            existing_date == new_date
            and record["type"] == transaction_type
            and record["category"] == category
            and existing_description == new_description
            and existing_amount == new_amount
        ):

            return False

    add_transaction(
        new_date,
        transaction_type,
        category,
        description.strip(),
        new_amount
    )

    refresh_transactions()

    return True


# Load existing database records.
# This does not delete or modify existing records.

st.session_state.transactions = load_transactions()


# =====================================================
# GENERAL HELPER FUNCTIONS
# =====================================================

def money(value):

    return f"{CURRENCY}{float(value):,.2f}"


def get_month_transactions(month_key):

    df = st.session_state.transactions.copy()

    if df.empty:
        return df

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    return df[
        df["Date"].dt.strftime("%Y-%m") == month_key
    ]


def categorize_description(description):

    text = str(description).lower()

    rules = {

        "Food": [
            "swiggy", "zomato", "restaurant",
            "food", "cafe", "hotel",
            "grocery", "groceries"
        ],

        "Transport": [
            "uber", "ola", "bus", "train",
            "metro", "petrol", "fuel",
            "transport", "taxi"
        ],

        "Education": [
            "college", "school", "book",
            "books", "course", "exam",
            "education", "tuition"
        ],

        "Shopping": [
            "amazon", "flipkart", "shopping",
            "clothes", "purchase"
        ],

        "Rent": [
            "rent", "hostel"
        ],

        "Bills": [
            "electricity", "water", "internet",
            "mobile recharge", "bill", "recharge"
        ],

        "Healthcare": [
            "hospital", "doctor", "medicine",
            "medical", "pharmacy"
        ],

        "Entertainment": [
            "movie", "cinema", "game",
            "entertainment", "netflix"
        ]
    }

    for category, keywords in rules.items():

        if any(keyword in text for keyword in keywords):
            return category

    return "Other"


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================


with st.sidebar:

    st.markdown(
        "<h2 style='color:white;'>MoneyMentor</h2>",
        unsafe_allow_html=True
    )

    st.caption(
        "Your Personal Financial Wellbeing Coach"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Income & Expenses",
            "Statement Analyzer",
            "Budget Planner",
            "Financial Goals",
            "Emergency Fund",
            "Subscriptions & Debt",
            "AI Money Coach"
        ],
        label_visibility="collapsed",
        key="moneymentor_navigation"
    )

    st.divider()

    st.caption("Version 1.0.0")


# Display logged-in user and logout button

show_user_profile()


# =====================================================
# DASHBOARD
# =====================================================

if page == "Dashboard":

    st.title("Financial Dashboard")

    st.caption(
        "Understand your money. Build better financial habits."
    )

    # Get transaction data
    transactions = st.session_state.transactions.copy()

    if transactions.empty:

        total_income = 0
        total_expenses = 0
        balance = 0

    else:

        total_income = transactions.loc[
            transactions["Type"] == "Income",
            "Amount"
        ].sum()

        total_expenses = transactions.loc[
            transactions["Type"] == "Expense",
            "Amount"
        ].sum()

        balance = total_income - total_expenses

    # --------------------------------------------------------
    # FINANCIAL OVERVIEW CARDS
    # --------------------------------------------------------

    st.subheader("Your Financial Overview")

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        with st.container(border=True):
            st.metric(
                "Total Income",
                money(total_income)
            )

    with col2:
        with st.container(border=True):
            st.metric(
                "Total Expenses",
                money(total_expenses)
            )

    with col3:
        with st.container(border=True):
            st.metric(
                "Available Balance",
                money(balance)
            )

    # --------------------------------------------------------
    # EXPENSE BREAKDOWN AND FINANCIAL SUMMARY
    # --------------------------------------------------------

    st.divider()

    left, right = st.columns(
        [1.2, 1],
        gap="large"
    )

    # EXPENSE BREAKDOWN

    with left:

        with st.container(border=True):

            st.subheader("Expense Breakdown")

            expense_data = (
                transactions[
                    transactions["Type"] == "Expense"
                ].copy()
                if not transactions.empty
                else pd.DataFrame()
            )

            if not expense_data.empty:

                category_summary = (
                    expense_data.groupby("Category")["Amount"]
                    .sum()
                    .reset_index()
                )

                fig = px.pie(
                    category_summary,
                    names="Category",
                    values="Amount",
                    hole=0.55
                )

                fig.update_layout(
                    height=210,
                    margin=dict(
                        l=5,
                        r=5,
                        t=10,
                        b=5
                    ),
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font_color="#14243A",
                    legend=dict(
                        orientation="h",
                        yanchor="top",
                        y=-0.05,
                        xanchor="center",
                        x=0.5
                    )
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="percent"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

            else:

                st.info(
                    "Add expense transactions to view your spending breakdown."
                )
        # FINANCIAL SUMMARY

    with right:

        with st.container(border=True):

            st.subheader("Financial Summary")

            st.caption(
                "Your overall recorded financial position"
            )

            # Income
            label_col, value_col = st.columns([1, 1])

            with label_col:
                st.caption("Income Recorded")

            with value_col:
                st.markdown(
                    f"**{money(total_income)}**"
                )

            st.divider()

            # Expenses
            label_col, value_col = st.columns([1, 1])

            with label_col:
                st.caption("Expenses Recorded")

            with value_col:
                st.markdown(
                    f"**{money(total_expenses)}**"
                )

            st.divider()

            # Remaining Balance
            label_col, value_col = st.columns([1, 1])

            with label_col:
                st.caption("Remaining Balance")

            with value_col:
                st.markdown(
                    f"**{money(balance)}**"
                )

    # --------------------------------------------------------
    # RECENT TRANSACTIONS
    # --------------------------------------------------------

    st.divider()

    with st.expander("View Recent Transactions"):

        if not transactions.empty:

            recent = transactions.head(5).copy()

            recent["Date"] = pd.to_datetime(
                recent["Date"],
                errors="coerce"
            ).dt.strftime("%d-%m-%Y")

            st.dataframe(
                recent.drop(
                    columns=["id"],
                    errors="ignore"
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No transactions recorded yet.")

    # --------------------------------------------------------
    # DASHBOARD FOOTER
    # --------------------------------------------------------

    st.markdown(
        '<div class="moneymentor-footer">'
        'MoneyMentor provides educational financial-wellbeing support, '
        'not professional financial advice.'
        '</div>',
        unsafe_allow_html=True
    )

# =====================================================
# INCOME AND EXPENSES
# =====================================================

elif page == "Income & Expenses":

    st.title("Income & Expenses")

    st.caption(
        "Record your income and expenses to understand your cash flow."
    )

    tab1, tab2 = st.tabs([
        "Add Transaction",
        "Transaction History"
    ])

    # -------------------------------------------------
    # ADD TRANSACTION
    # -------------------------------------------------

    with tab1:

        st.subheader("Record a Transaction")

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Income", "Expense"],
            key="transaction_type_selector"
        )

        categories = (
            INCOME_CATEGORIES
            if transaction_type == "Income"
            else EXPENSE_CATEGORIES
        )

        with st.form("transaction_form"):

            category = st.selectbox(
                "Category",
                categories
            )

            transaction_date = st.date_input(
                "Transaction Date",
                value=date.today()
            )

            description = st.text_input(
                "Description",
                placeholder="Enter transaction details"
            )

            amount = st.number_input(
                "Amount (₹)",
                min_value=1.0,
                step=100.0
            )

            submitted = st.form_submit_button(
                "Save Transaction",
                width="stretch"
            )

            if submitted:

                if not description.strip():

                    st.error(
                        "Please enter a transaction description."
                    )

                else:

                    saved = save_transaction(
                        transaction_date,
                        transaction_type,
                        category,
                        description,
                        amount
                    )

                    if saved:

                        st.success(
                            "Transaction saved successfully!"
                        )

                        st.rerun()

                    else:

                        st.warning(
                            "This transaction already exists. "
                            "It was not saved again."
                        )

    # -------------------------------------------------
    # TRANSACTION HISTORY
    # -------------------------------------------------

    with tab2:

        st.subheader("Transaction History")

        transactions = st.session_state.transactions.copy()

        if not transactions.empty:

            filter_type = st.selectbox(
                "Filter by Type",
                ["All", "Income", "Expense"]
            )

            if filter_type != "All":

                transactions = transactions[
                    transactions["Type"] == filter_type
                ]

            display_data = transactions.copy()

            display_data["Date"] = (
                display_data["Date"].dt.strftime("%d-%m-%Y")
            )

            st.dataframe(
                display_data.drop(
                    columns=["id"],
                    errors="ignore"
                ),
                width="stretch",
                hide_index=True
            )

            st.divider()

            if st.button(
                "Clear All Transactions",
                key="clear_transactions"
            ):

                st.session_state.confirm_clear = True

            if st.session_state.confirm_clear:

                st.warning(
                    "This will permanently delete all transaction records."
                )

                col1, col2 = st.columns(2)

                with col1:

                    if st.button("Confirm Delete"):

                        clear_transactions()

                        refresh_transactions()

                        st.session_state.confirm_clear = False

                        st.success(
                            "All transactions cleared."
                        )

                        st.rerun()

                with col2:

                    if st.button("Cancel"):

                        st.session_state.confirm_clear = False

                        st.rerun()

        else:

            st.info("No transactions are available.")

# ============================================================
# PART 2: STATEMENT ANALYZER
# ============================================================

elif page == "Statement Analyzer":

    st.title("Statement Analyzer")
    st.write(
        "Upload your bank statement in CSV format to understand "
        "your income and spending."
    )

    uploaded_file = st.file_uploader(
        "Upload CSV Statement",
        type=["csv"],
        help="Your CSV should contain Date, Description and Amount columns."
    )

    if uploaded_file is not None:

        try:
            uploaded_df = pd.read_csv(uploaded_file)

            # Standardize column names
            uploaded_df.columns = [
                str(column).strip().lower().replace(" ", "_")
                for column in uploaded_df.columns
            ]

            # Find required columns
            date_column = next(
                (column for column in uploaded_df.columns
                 if column in ["date", "transaction_date", "txn_date"]),
                None
            )

            description_column = next(
                (column for column in uploaded_df.columns
                 if column in ["description", "details", "narration", "particulars", "remarks"]),
                None
            )

            amount_column = next(
                (column for column in uploaded_df.columns
                 if column in ["amount", "transaction_amount", "debit_credit"]),
                None
            )

            if not all([date_column, description_column, amount_column]):

                st.error(
                    "Required columns are missing. "
                    "Please upload a CSV containing Date, Description and Amount."
                )

            else:

                analyzed_df = uploaded_df[
                    [date_column, description_column, amount_column]
                ].copy()

                analyzed_df.columns = [
                    "Date",
                    "Description",
                    "Amount"
                ]

                analyzed_df["Date"] = pd.to_datetime(
                    analyzed_df["Date"],
                    errors="coerce",
                    dayfirst=True
                )

                analyzed_df["Amount"] = (
                    analyzed_df["Amount"]
                    .astype(str)
                    .str.replace(",", "", regex=False)
                    .str.replace("₹", "", regex=False)
                    .str.replace("INR", "", regex=False)
                    .str.strip()
                )

                analyzed_df["Amount"] = pd.to_numeric(
                    analyzed_df["Amount"],
                    errors="coerce"
                )

                analyzed_df["Description"] = (
                    analyzed_df["Description"]
                    .fillna("")
                    .astype(str)
                    .str.strip()
                )

                analyzed_df = analyzed_df.dropna(
                    subset=["Date", "Amount"]
                )

                analyzed_df = analyzed_df[
                    (analyzed_df["Amount"] != 0)
                    & (analyzed_df["Description"] != "")
                ].copy()

                if analyzed_df.empty:

                    st.warning(
                        "No valid transactions were found in this statement."
                    )

                else:

                    analyzed_df["Type"] = analyzed_df["Amount"].apply(
                        lambda amount: "Income" if amount > 0 else "Expense"
                    )

                    analyzed_df["Amount"] = analyzed_df["Amount"].abs()

                    analyzed_df["Category"] = analyzed_df[
                        "Description"
                    ].apply(categorize_description)

                    analyzed_df["Date"] = analyzed_df["Date"].dt.strftime(
                        "%Y-%m-%d"
                    )

                    income_total = analyzed_df.loc[
                        analyzed_df["Type"] == "Income",
                        "Amount"
                    ].sum()

                    expense_total = analyzed_df.loc[
                        analyzed_df["Type"] == "Expense",
                        "Amount"
                    ].sum()

                    net_amount = income_total - expense_total

                    st.session_state.statement_data = analyzed_df.copy()

                    st.subheader("Statement Summary")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Total Income",
                        money(income_total)
                    )

                    col2.metric(
                        "Total Expenses",
                        money(expense_total)
                    )

                    col3.metric(
                        "Net Balance",
                        money(net_amount)
                    )

                    st.divider()

                    st.subheader("Categorized Transactions")

                    st.dataframe(
                        analyzed_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.subheader("Spending by Category")

                    expense_data = analyzed_df[
                        analyzed_df["Type"] == "Expense"
                    ]

                    if not expense_data.empty:

                        category_summary = (
                            expense_data.groupby("Category")["Amount"]
                            .sum()
                            .reset_index()
                        )

                        fig = px.pie(
                            category_summary,
                            names="Category",
                            values="Amount",
                            title="Expense Distribution"
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                    else:

                        st.info("No expenses found in this statement.")

                    st.subheader("Download Analyzed Statement")

                    csv_data = analyzed_df.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        label="Download Categorized CSV",
                        data=csv_data,
                        file_name="moneymentor_analyzed_statement.csv",
                        mime="text/csv"
                    )

                    st.divider()

                    st.subheader("Save Transactions")

                    st.write(
                        "Import the analyzed transactions into MoneyMentor "
                        "to include them in your dashboard and budget reports."
                    )

                    if st.button(
                        "Import Transactions",
                        key="import_statement_transactions"
                    ):

                        imported_count = 0
                        duplicate_count = 0

                        for _, transaction in analyzed_df.iterrows():

                            saved = save_transaction(
                                transaction["Date"],
                                transaction["Type"],
                                transaction["Category"],
                                transaction["Description"],
                                float(transaction["Amount"])
                            )

                            if saved:
                                imported_count += 1
                            else:
                                duplicate_count += 1

                        st.success(
                            f"{imported_count} transaction(s) imported successfully."
                        )

                        if duplicate_count > 0:

                            st.info(
                                f"{duplicate_count} duplicate transaction(s) "
                                "were skipped."
                            )

        except Exception as error:

            st.error(
                f"Unable to analyze this file. Please check the CSV format. "
                f"Details: {error}"
            )


# ============================================================
# PART 2: BUDGET PLANNER
# ============================================================

elif page == "Budget Planner":

    st.title("Budget Planner")

    st.write(
        "Set monthly spending limits and compare your actual expenses "
        "with your planned budget."
    )

    selected_month = st.date_input(
        "Select Month",
        value=date.today().replace(day=1),
        key="budget_selected_month"
    ).strftime("%Y-%m")

    st.divider()

    # --------------------------------------------------------
    # Add or Update Budget
    # --------------------------------------------------------

    st.subheader("Set Monthly Budget")

    with st.form("add_budget_form"):

        budget_category = st.selectbox(
            "Select Expense Category",
            EXPENSE_CATEGORIES
        )

        budget_amount = st.number_input(
            "Monthly Budget Amount (₹)",
            min_value=1.0,
            step=100.0
        )

        budget_submitted = st.form_submit_button(
            "Save Budget"
        )

        if budget_submitted:

            try:

                add_budget(
                    selected_month,
                    budget_category,
                    float(budget_amount)
                )

                st.success(
                    f"Budget saved for {budget_category}."
                )

            except Exception as error:

                st.error(
                    f"Unable to save budget: {error}"
                )

    st.divider()

    # --------------------------------------------------------
    # Retrieve Budget and Monthly Expenses
    # --------------------------------------------------------

    monthly_budgets = get_budgets(selected_month)

    transactions = get_transactions()

    monthly_expenses = pd.DataFrame(transactions)

    if not monthly_expenses.empty:

        monthly_expenses["Date"] = pd.to_datetime(
            monthly_expenses["date"],
            errors="coerce"
        )

        monthly_expenses["amount"] = pd.to_numeric(
            monthly_expenses["amount"],
            errors="coerce"
        ).fillna(0)

        monthly_expenses = monthly_expenses[
            (monthly_expenses["Date"].dt.strftime("%Y-%m") == selected_month)
            & (monthly_expenses["type"] == "Expense")
        ]

    st.subheader("Monthly Budget Overview")

    if monthly_budgets:

        budget_total = sum(
            float(item["amount"])
            for item in monthly_budgets
        )

        spent_total = 0

        for item in monthly_budgets:

            category_spent = 0

            if not monthly_expenses.empty:

                category_spent = monthly_expenses.loc[
                    monthly_expenses["category"] == item["category"],
                    "amount"
                ].sum()

            spent_total += category_spent

        remaining_total = budget_total - spent_total

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Budget",
            money(budget_total)
        )

        col2.metric(
            "Total Spent",
            money(spent_total)
        )

        col3.metric(
            "Remaining Budget",
            money(remaining_total),
            delta=money(remaining_total)
        )

        st.divider()

        st.subheader("Category-wise Budget Tracking")

        comparison_data = []

        for item in monthly_budgets:

            category = item["category"]

            budget = float(item["amount"])

            spent = 0

            if not monthly_expenses.empty:

                spent = float(
                    monthly_expenses.loc[
                        monthly_expenses["category"] == category,
                        "amount"
                    ].sum()
                )

            remaining = budget - spent

            percentage = (
                (spent / budget) * 100
                if budget > 0
                else 0
            )

            comparison_data.append({
                "Category": category,
                "Budget": budget,
                "Spent": spent,
                "Remaining": remaining
            })

            st.markdown(f"**{category}**")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Budget",
                money(budget)
            )

            col2.metric(
                "Spent",
                money(spent)
            )

            col3.metric(
                "Remaining",
                money(remaining)
            )

            st.progress(
                min(percentage / 100, 1.0)
            )

            if percentage > 100:

                st.error(
                    f"You exceeded your {category} budget by "
                    f"{money(abs(remaining))}."
                )

            elif percentage >= 80:

                st.warning(
                    f"You have used {percentage:.1f}% of your "
                    f"{category} budget. Be careful with further spending."
                )

            else:

                st.success(
                    f"You have used {percentage:.1f}% of your "
                    f"{category} budget."
                )

            st.divider()

        # ----------------------------------------------------
        # Budget Comparison Chart
        # ----------------------------------------------------

        comparison_df = pd.DataFrame(comparison_data)

        st.subheader("Budget vs Actual Spending")

        comparison_chart = comparison_df.melt(
            id_vars="Category",
            value_vars=["Budget", "Spent"],
            var_name="Type",
            value_name="Amount"
        )

        fig = px.bar(
            comparison_chart,
            x="Category",
            y="Amount",
            color="Type",
            barmode="group",
            title="Monthly Budget Comparison"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ----------------------------------------------------
        # Delete Budget
        # ----------------------------------------------------

        st.subheader("Manage Budgets")

        budget_options = {
            f"{item['category']} - {money(item['amount'])}": item["id"]
            for item in monthly_budgets
        }

        selected_budget_label = st.selectbox(
            "Select a budget to delete",
            list(budget_options.keys()),
            key="delete_budget_selection"
        )

        if st.button(
            "Delete Selected Budget",
            key="delete_selected_budget"
        ):

            delete_budget(
                budget_options[selected_budget_label]
            )

            st.success("Budget deleted successfully.")

            st.rerun()

    else:

        st.info(
            "No budgets have been created for this month. "
            "Use the form above to set your first monthly budget."
        )

    st.divider()

    # --------------------------------------------------------
    # Monthly Expense History
    # --------------------------------------------------------

    st.subheader("Monthly Expense History")

    if not monthly_expenses.empty:

        history = (
            monthly_expenses.groupby("category")["amount"]
            .sum()
            .reset_index()
            .rename(columns={
                "category": "Category",
                "amount": "Total Expenses"
            })
        )

        history["Total Expenses"] = history[
            "Total Expenses"
        ].apply(money)

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No expense transactions are recorded for the selected month."
        )
elif page == "Financial Goals":

    st.title("Financial Goals")

    st.write(
        "Create savings goals, track your progress and plan "
        "how much you need to save."
    )

    # =================================================
    # CREATE FINANCIAL GOAL
    # =================================================

    st.subheader("Create a New Goal")

    with st.form("add_financial_goal"):

        goal_name = st.text_input(
            "Goal Name",
            placeholder="Example: Buy a Laptop"
        )

        goal_amount = st.number_input(
            "Target Amount (₹)",
            min_value=1.0,
            step=500.0
        )

        current_savings = st.number_input(
            "Already Saved (₹)",
            min_value=0.0,
            step=500.0
        )

        target_date = st.date_input(
            "Target Date",
            min_value=date.today()
        )

        goal_submitted = st.form_submit_button(
            "Create Goal",
            width="stretch"
        )

        if goal_submitted:

            if not goal_name.strip():

                st.error("Please enter a goal name.")

            elif current_savings > goal_amount:

                st.error(
                    "Current savings cannot be greater "
                    "than the target amount."
                )

            else:

                add_goal(
                    goal_name.strip(),
                    float(goal_amount),
                    float(current_savings),
                    target_date
                )

                st.success(
                    "Your financial goal has been saved successfully."
                )

    st.divider()

    # =================================================
    # LOAD SAVED GOALS FROM DATABASE
    # =================================================

    goals = get_goals()

    st.subheader("Financial Goals Overview")

    total_target = sum(
        float(goal["target"])
        for goal in goals
    )

    total_saved = sum(
        float(goal["saved"])
        for goal in goals
    )

    completed_goals = sum(
        1 for goal in goals
        if goal["saved"] >= goal["target"]
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.metric("Total Goals", len(goals))

    with col2:
        with st.container(border=True):
            st.metric("Total Savings", money(total_saved))

    with col3:
        with st.container(border=True):
            st.metric("Completed Goals", completed_goals)

    st.divider()

    st.subheader("My Financial Goals")

    # =================================================
    # DISPLAY SAVED GOALS
    # =================================================

    if goals:

        for goal in goals:

            goal_id = goal["id"]

            with st.container(border=True):

                st.markdown(f"### {goal['name']}")

                target = float(goal["target"])

                saved = float(goal["saved"])

                remaining = max(target - saved, 0)

                progress = (
                    saved / target
                    if target > 0
                    else 0
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Target Amount",
                    money(target)
                )

                col2.metric(
                    "Amount Saved",
                    money(saved)
                )

                col3.metric(
                    "Remaining Amount",
                    money(remaining)
                )

                st.progress(
                    min(progress, 1.0)
                )

                st.caption(
                    f"Completed: {progress * 100:.1f}%"
                )

                # =====================================
                # SAVINGS PLAN
                # =====================================

                deadline = datetime.strptime(
                    goal["date"],
                    "%Y-%m-%d"
                ).date()

                days_remaining = (
                    deadline - date.today()
                ).days

                st.write(
                    f"**Target Date:** "
                    f"{deadline.strftime('%d-%m-%Y')}"
                )

                if remaining <= 0:

                    st.success(
                        "Congratulations! You have achieved your goal."
                    )

                elif days_remaining > 0:

                    months_remaining = max(
                        days_remaining / 30.44,
                        1 / 30.44
                    )

                    monthly_savings = (
                        remaining / months_remaining
                    )

                    st.info(
                        f"Days remaining: {days_remaining}"
                    )

                    if days_remaining >= 30:

                        st.write(
                            "**Recommended Monthly Savings:** "
                            f"{money(monthly_savings)}"
                        )

                    else:

                        daily_savings = (
                            remaining / days_remaining
                        )

                        st.write(
                            "**Recommended Daily Savings:** "
                            f"{money(daily_savings)}"
                        )

                elif days_remaining == 0:

                    st.warning(
                        "Your goal is due today."
                    )

                else:

                    st.warning(
                        "Your target date has passed. "
                        "Review your savings plan."
                    )

                # =====================================
                # UPDATE GOAL PROGRESS
                # =====================================

                with st.form(
                    f"update_goal_{goal_id}"
                ):

                    updated_savings = st.number_input(
                        "Update Your Total Savings (₹)",
                        min_value=0.0,
                        max_value=target,
                        value=min(saved, target),
                        step=100.0,
                        key=f"goal_savings_{goal_id}"
                    )

                    update_submitted = (
                        st.form_submit_button(
                            "Update Progress"
                        )
                    )

                    if update_submitted:

                        update_goal(
                            goal_id,
                            float(updated_savings)
                        )

                        st.rerun()

                # =====================================
                # DELETE GOAL
                # =====================================

                if st.button(
                    "Delete Goal",
                    key=f"delete_goal_{goal_id}"
                ):

                    delete_goal(goal_id)

                    st.rerun()

    else:

        st.info(
            "You have not created any financial goals yet. "
            "Create your first goal using the form above."
        )

    st.caption(
        "Savings estimates are for educational purposes "
        "and do not include interest or inflation."
    )
                     

elif page == "Emergency Fund":

    st.title("Emergency Fund Planner")

    st.write(
        "Build a financial safety fund to manage unexpected "
        "expenses such as medical bills, job loss or urgent repairs."
    )

    # =================================================
    # LOAD EXISTING PLAN FROM DATABASE
    # =================================================

    plan = get_emergency_plan()

    coverage_options = [3, 4, 5, 6, 9, 12]

    saved_months = int(plan.get("months", 6))

    selected_index = (
        coverage_options.index(saved_months)
        if saved_months in coverage_options
        else 3
    )

    # =================================================
    # EMERGENCY FUND FORM
    # =================================================

    st.subheader("Calculate Your Emergency Fund Target")

    with st.form("emergency_fund_form"):

        essential_expenses = st.number_input(
            "Monthly Essential Expenses (₹)",
            min_value=0.0,
            step=500.0,
            value=float(
                plan.get("expenses", 10000.0)
            )
        )

        coverage_months = st.selectbox(
            "How many months of expenses do you want to cover?",
            coverage_options,
            index=selected_index
        )

        existing_fund = st.number_input(
            "Current Emergency Savings (₹)",
            min_value=0.0,
            step=500.0,
            value=float(
                plan.get("current", 0.0)
            )
        )

        monthly_contribution = st.number_input(
            "Amount You Can Save Monthly (₹)",
            min_value=0.0,
            step=500.0,
            value=float(
                plan.get("monthly", 1000.0)
            )
        )

        emergency_submitted = st.form_submit_button(
            "Save Emergency Fund Plan",
            width="stretch"
        )

        if emergency_submitted:

            if essential_expenses <= 0:

                st.error(
                    "Monthly essential expenses must be greater than zero."
                )

            else:

                save_emergency_plan(
                    float(essential_expenses),
                    int(coverage_months),
                    float(existing_fund),
                    float(monthly_contribution)
                )

                st.success(
                    "Emergency fund plan saved successfully."
                )

    st.divider()

    # =================================================
    # RETRIEVE SAVED PLAN
    # =================================================

    plan = get_emergency_plan()

    if not plan:

        st.info(
            "Create your emergency fund plan using the form above."
        )

    else:

        expenses = float(plan["expenses"])

        months = int(plan["months"])

        current_fund = float(plan["current"])

        monthly_saving = float(plan["monthly"])

        target_fund = expenses * months

        remaining_fund = max(
            target_fund - current_fund,
            0
        )

        progress = (
            current_fund / target_fund
            if target_fund > 0
            else 0
        )

        # =============================================
        # EMERGENCY FUND SUMMARY
        # =============================================

        st.subheader("Your Emergency Fund Summary")

        col1, col2, col3 = st.columns(3)

        with col1:
            with st.container(border=True):
                st.metric(
                    "Target Fund",
                    money(target_fund)
                )

        with col2:
            with st.container(border=True):
                st.metric(
                    "Current Savings",
                    money(current_fund)
                )

        with col3:
            with st.container(border=True):
                st.metric(
                    "Amount Remaining",
                    money(remaining_fund)
                )

        st.divider()

        # =============================================
        # PROGRESS TRACKING
        # =============================================

        st.subheader("Emergency Fund Progress")

        st.progress(
            min(progress, 1.0)
        )

        st.caption(
            f"{min(progress * 100, 100):.1f}% "
            "of your target is saved."
        )

        months_covered = (
            current_fund / expenses
            if expenses > 0
            else 0
        )

        col1, col2 = st.columns(2)

        with col1:
            with st.container(border=True):
                st.metric(
                    "Current Expense Coverage",
                    f"{months_covered:.1f} months"
                )

        with col2:
            with st.container(border=True):
                st.metric(
                    "Target Expense Coverage",
                    f"{months} months"
                )

        st.divider()

        # =============================================
        # SAVINGS PLAN
        # =============================================

        st.subheader("Your Savings Plan")

        st.write(
            f"**Monthly Essential Expenses:** "
            f"{money(expenses)}"
        )

        st.write(
            f"**Planned Monthly Contribution:** "
            f"{money(monthly_saving)}"
        )

        if remaining_fund <= 0:

            st.success(
                "Congratulations! You have achieved "
                "your emergency fund target."
            )

        elif monthly_saving > 0:

            months_needed = (
                remaining_fund / monthly_saving
            )

            st.info(
                f"At your current saving rate, "
                f"you may achieve your emergency fund "
                f"target in approximately "
                f"{months_needed:.1f} months."
            )

        else:

            st.warning(
                "Set a monthly savings contribution "
                "to estimate your completion time."
            )

        # =============================================
        # FINANCIAL EDUCATION
        # =============================================

        st.divider()

        st.subheader("Emergency Fund Guidelines")

        with st.expander("Why is an emergency fund important?"):

            st.write(
                "An emergency fund helps you manage unexpected "
                "expenses without immediately depending on loans "
                "or credit cards."
            )

        with st.expander("How much should I save?"):

            st.write(
                "A common starting guideline is to save three "
                "to six months of essential living expenses. "
                "Your ideal target depends on your income stability, "
                "responsibilities and personal circumstances."
            )

        with st.expander("How can I build my emergency fund?"):

            st.write(
                "Start with a manageable monthly contribution, "
                "review unnecessary expenses and gradually "
                "increase your savings when affordable."
            )

    st.caption(
        "These calculations are educational estimates. "
        "They do not account for interest, inflation "
        "or future changes in expenses."
    ) 

elif page == "Subscriptions & Debt":

    st.title("Subscriptions & Debt Management")

    st.write(
        "Track recurring payments, manage outstanding debts "
        "and identify potential financial risks."
    )

    subscriptions = get_subscriptions()
    debts = get_debts()

    # =================================================
    # MONTHLY SUBSCRIPTION CALCULATION
    # =================================================

    def monthly_subscription_cost(subscription):

        amount = float(subscription["amount"])
        frequency = subscription["frequency"]

        if frequency == "Weekly":
            return amount * 52 / 12

        elif frequency == "Yearly":
            return amount / 12

        return amount

    monthly_subscriptions = sum(
        monthly_subscription_cost(item)
        for item in subscriptions
    )

    total_debt = sum(
        float(item["amount"])
        for item in debts
    )

    monthly_debt = sum(
        float(item["monthly_payment"])
        for item in debts
    )

    # =================================================
    # FINANCIAL OVERVIEW
    # =================================================

    st.subheader("Financial Commitments Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.metric(
                "Monthly Subscriptions",
                money(monthly_subscriptions)
            )

    with col2:
        with st.container(border=True):
            st.metric(
                "Total Outstanding Debt",
                money(total_debt)
            )

    with col3:
        with st.container(border=True):
            st.metric(
                "Monthly Debt Payments",
                money(monthly_debt)
            )

    st.divider()

    subscription_tab, debt_tab, analysis_tab = st.tabs([
        "Subscriptions",
        "Debt Management",
        "Financial Risk Analysis"
    ])

    # =================================================
    # SUBSCRIPTIONS
    # =================================================

    with subscription_tab:

        if st.session_state.pop("subscription_saved", False):
            st.success("Subscription saved successfully!")

        with st.form("add_subscription_form", clear_on_submit=True):

            subscription_name = st.text_input(
                "Subscription Name",
                placeholder="Example: Netflix"
            )

            subscription_amount = st.number_input(
                "Subscription Amount (₹)",
                min_value=1.0,
                step=50.0
            )

            frequency = st.selectbox(
                "Payment Frequency",
                ["Monthly", "Weekly", "Yearly"]
            )

            submitted = st.form_submit_button(
                "Save Subscription",
                width="stretch"
            )

            if submitted:

                if not subscription_name.strip():

                    st.error(
                        "Please enter a subscription name."
                    )

                else:
                                       duplicate = any(
                        item["name"].strip().lower()
                        == subscription_name.strip().lower()
                        and float(item["amount"]) == float(subscription_amount)
                        and item["frequency"] == frequency
                        for item in get_subscriptions()
                    )

                if duplicate:
                        st.warning(
                            "This subscription already exists."
                        )

                else:
                        add_subscription(
                            subscription_name.strip(),
                            subscription_amount,
                            frequency
                        )

                        st.session_state["subscription_saved"] = True
                        st.rerun()

        st.divider()

        st.subheader("My Subscriptions")

        if subscriptions:

            for item in subscriptions:

                with st.container(border=True):

                    st.markdown(
                        f"### {item['name']}"
                    )

                    monthly_cost = (
                        monthly_subscription_cost(item)
                    )

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Payment Amount",
                        money(item["amount"])
                    )

                    col2.metric(
                        "Monthly Cost",
                        money(monthly_cost)
                    )

                    col3.metric(
                        "Annual Cost",
                        money(monthly_cost * 12)
                    )

                    st.caption(
                        f"Frequency: {item['frequency']}"
                    )

                    if st.button(
                        "Delete Subscription",
                        key=f"delete_sub_{item['id']}"
                    ):

                        delete_subscription(item["id"])

                        st.rerun()

            st.info(
                "Estimated annual subscription spending: "
                f"{money(monthly_subscriptions * 12)}"
            )

        else:

            st.info(
                "No subscriptions have been added yet."
            )

        # =============================================
        # AUTOMATIC RECURRING PAYMENT DETECTION
        # =============================================

        st.divider()

        st.subheader("Automatic Subscription Detection")

        st.caption(
            "Identify possible recurring payments "
            "from your saved expense transactions."
        )

        if st.button(
            "Scan Transactions",
            width="stretch"
        ):

            records = get_transactions()

            detected = {}

            for record in records:

                if str(
                    record.get("type", "")
                ).lower() != "expense":

                    continue

                description = str(
                    record.get("description") or ""
                ).strip().lower()

                if not description:

                    continue

                amount = round(
                    float(record["amount"]),
                    2
                )

                key = (description, amount)

                if key not in detected:

                    detected[key] = set()

                detected[key].add(
                    str(record["date"])
                )

            recurring = []

            for (description, amount), dates in detected.items():

                if len(dates) < 2:

                    continue

                try:

                    ordered_dates = sorted(
                        datetime.strptime(
                            value[:10],
                            "%Y-%m-%d"
                        ).date()
                        for value in dates
                    )

                except ValueError:

                    continue

                gaps = [
                    (second - first).days
                    for first, second in zip(
                        ordered_dates,
                        ordered_dates[1:]
                    )
                ]

                if all(25 <= gap <= 35 for gap in gaps):

                    estimated_frequency = "Monthly"

                elif all(6 <= gap <= 8 for gap in gaps):

                    estimated_frequency = "Weekly"

                elif all(350 <= gap <= 380 for gap in gaps):

                    estimated_frequency = "Yearly"

                else:

                    continue

                recurring.append({
                    "Description": description.title(),
                    "Amount (₹)": amount,
                    "Occurrences": len(dates),
                    "Possible Frequency": estimated_frequency
                })

            if recurring:

                st.success(
                    "Possible recurring payments detected."
                )

                st.dataframe(
                    pd.DataFrame(recurring),
                    width="stretch",
                    hide_index=True
                )

                st.warning(
                    "These are possible recurring payments, "
                    "not confirmed subscriptions. Review them "
                    "before adding them manually."
                )

            else:

                st.info(
                    "No recurring payment patterns were detected "
                    "in your saved transactions."
                )

    # =================================================
    # DEBT MANAGEMENT
    # =================================================

    with debt_tab:

        st.subheader("Add a Debt Record")
        if st.session_state.pop("debt_saved", False):
            st.success("Debt record saved successfully!")

        with st.form("add_debt_form", clear_on_submit=True):

            debt_name = st.text_input(
                "Debt Name",
                placeholder="Example: Education Loan"
            )

            debt_amount = st.number_input(
                "Outstanding Debt Amount (₹)",
                min_value=1.0,
                step=500.0
            )

            monthly_payment = st.number_input(
                "Monthly Repayment (₹)",
                min_value=1.0,
                step=100.0
            )

            debt_submitted = st.form_submit_button(
                "Save Debt",
                width="stretch"
            )

            if debt_submitted:

                if not debt_name.strip():

                    st.error(
                        "Please enter a debt name."
                    )

                else:

                                        duplicate = any(
                        item["name"].strip().lower()
                        == debt_name.strip().lower()
                        and float(item["amount"]) == float(debt_amount)
                        and float(item["monthly_payment"]) == float(monthly_payment)
                        for item in get_debts()
                    )

                if duplicate:
                        st.warning("This debt record already exists.")

                else:
                        add_debt(
                            debt_name.strip(),
                            debt_amount,
                            monthly_payment
                        )

                        st.session_state["debt_saved"] = True
                        st.rerun()

        st.divider()

        st.subheader("My Debt Records")

        if debts:

            for item in debts:

                with st.container(border=True):

                    st.markdown(
                        f"### {item['name']}"
                    )

                    outstanding = float(
                        item["amount"]
                    )

                    repayment = float(
                        item["monthly_payment"]
                    )

                    months_needed = (
                        outstanding / repayment
                    )

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Outstanding Amount",
                        money(outstanding)
                    )

                    col2.metric(
                        "Monthly Payment",
                        money(repayment)
                    )

                    col3.metric(
                        "Estimated Repayment",
                        f"{months_needed:.1f} months"
                    )

                    st.caption(
                        "Repayment estimate excludes interest, "
                        "fees and changes in loan terms."
                    )

                    if st.button(
                        "Delete Debt",
                        key=f"delete_debt_{item['id']}"
                    ):

                        delete_debt(item["id"])

                        st.rerun()

        else:

            st.info(
                "No debt records have been added yet."
            )

    # =================================================
    # FINANCIAL RISK ANALYSIS
    # =================================================

    with analysis_tab:

        st.subheader("Financial Risk Analysis")

        monthly_income = st.number_input(
            "Your Monthly Take-Home Income (₹)",
            min_value=0.0,
            value=0.0,
            step=1000.0
        )

        total_commitments = (
            monthly_subscriptions + monthly_debt
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Monthly Financial Commitments",
            money(total_commitments)
        )

        col2.metric(
            "Annual Subscription Cost",
            money(monthly_subscriptions * 12)
        )

        if monthly_income > 0:

            debt_ratio = (
                monthly_debt / monthly_income
            ) * 100

            subscription_ratio = (
                monthly_subscriptions / monthly_income
            ) * 100

            st.divider()

            col1, col2 = st.columns(2)

            col1.metric(
                "Debt Payment-to-Income Ratio",
                f"{debt_ratio:.1f}%"
            )

            col2.metric(
                "Subscription-to-Income Ratio",
                f"{subscription_ratio:.1f}%"
            )

            st.subheader("Financial Alerts")

            if debt_ratio >= 40:

                st.error(
                    "High debt repayment burden. Review your "
                    "budget and consider qualified financial "
                    "guidance before taking additional debt."
                )

            elif debt_ratio >= 20:

                st.warning(
                    "A noticeable portion of your income "
                    "goes towards debt repayments."
                )

            else:

                st.success(
                    "Your recorded debt repayments are "
                    "below the project's warning threshold."
                )

            if subscription_ratio >= 10:

                st.warning(
                    "Subscriptions consume a significant "
                    "portion of your income. Review unused "
                    "or unnecessary services."
                )

            else:

                st.info(
                    "Regularly review your subscriptions "
                    "to avoid unnecessary spending."
                )

            if total_commitments >= monthly_income:

                st.error(
                    "Your recorded monthly commitments equal "
                    "or exceed your monthly income."
                )

            else:

                st.metric(
                    "Income After Recorded Commitments",
                    money(
                        monthly_income - total_commitments
                    )
                )

                st.caption(
                    "This amount does not deduct other "
                    "essential living expenses."
                )

        else:

            st.info(
                "Enter your monthly income to receive "
                "personalised financial risk indicators."
            )

        st.divider()

        st.subheader("Financial Education")

        with st.expander("What is a debt trap?"):

            st.write(
                "A debt trap occurs when a person struggles "
                "to repay existing debts and repeatedly "
                "borrows money to meet financial obligations."
            )

        with st.expander("How can I reduce subscription spending?"):

            st.write(
                "Review recurring payments, cancel unused "
                "services and check automatic renewals "
                "before their renewal dates."
            )

        with st.expander("How can I manage debt responsibly?"):

            st.write(
                "Track outstanding balances, understand "
                "interest charges, make payments on time "
                "and avoid unnecessary borrowing."
            )

    st.caption(
        "Risk thresholds are illustrative project guidelines, "
        "not universal financial standards. MoneyMentor "
        "provides financial education, not investment advice."
    )
            
# ============================================================
# PART 3: AI MONEY COACH
# ============================================================

elif page == "AI Money Coach":

    st.title("AI Money Coach")

    st.write(
        "Get simple educational insights based on your recorded "
        "income, expenses and budgets."
    )

    st.success(
        "MoneyMentor Multi-Agent AI is enabled. "
        "Get personalized financial guidance from "
        "specialized financial agents."
    )

    transactions = get_transactions()

    if transactions:

        coach_df = pd.DataFrame(transactions)

        coach_df["amount"] = pd.to_numeric(
            coach_df["amount"],
            errors="coerce"
        ).fillna(0)

        total_income = coach_df.loc[
            coach_df["type"] == "Income",
            "amount"
        ].sum()

        total_expenses = coach_df.loc[
            coach_df["type"] == "Expense",
            "amount"
        ].sum()

        balance = total_income - total_expenses

        st.subheader("Your Financial Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Recorded Income",
            money(total_income)
        )

        col2.metric(
            "Recorded Expenses",
            money(total_expenses)
        )

        col3.metric(
            "Recorded Balance",
            money(balance)
        )

        st.divider()

        st.subheader("Personalized Financial Insights")

        if total_income > 0:

            savings_rate = (
                balance / total_income
            ) * 100

            if savings_rate >= 30:

                st.success(
                    f"Your recorded balance is {savings_rate:.1f}% "
                    "of your recorded income. Keep building your savings "
                    "while maintaining a realistic budget."
                )

            elif savings_rate >= 10:

                st.info(
                    f"Your recorded balance is {savings_rate:.1f}% "
                    "of your recorded income. Review your spending "
                    "to identify opportunities to save more."
                )

            else:

                st.warning(
                    "Your recorded balance is relatively low compared "
                    "with your income. Review essential and non-essential "
                    "expenses before setting new savings targets."
                )

        else:

            st.info(
                "Add income records to receive a savings overview."
            )

        if total_expenses > 0:

            category_totals = (

                coach_df[
                    coach_df["type"] == "Expense"
                ]
                .groupby("category")["amount"]
                .sum()
                .sort_values(ascending=False)
            )

            largest_category = category_totals.index[0]

            largest_amount = category_totals.iloc[0]

            st.info(
                f"Your highest recorded spending category is "
                f"**{largest_category}**, with expenses of "
                f"{money(largest_amount)}. Review this category "
                "to see whether any spending can be reduced."
            )

        # ----------------------------------------------------
        # Budget Alerts
        # ----------------------------------------------------

        st.subheader("Budget Recommendations")

        current_month = date.today().strftime("%Y-%m")

        current_budgets = get_budgets(current_month)

        if current_budgets:

            current_expenses = coach_df.copy()

            current_expenses["Date"] = pd.to_datetime(
                current_expenses["date"],
                errors="coerce"
            )

            current_expenses = current_expenses[
                (current_expenses["type"] == "Expense")
                & (
                    current_expenses["Date"].dt.strftime("%Y-%m")
                    == current_month
                )
            ]

            for budget in current_budgets:

                category = budget["category"]

                limit = float(budget["amount"])

                spent = float(
                    current_expenses.loc[
                        current_expenses["category"] == category,
                        "amount"
                    ].sum()
                )

                if limit > 0:

                    usage = (spent / limit) * 100

                    if usage > 100:

                        st.warning(
                            f"{category}: You have exceeded your budget "
                            f"by {money(spent - limit)}."
                        )

                    elif usage >= 80:

                        st.info(
                            f"{category}: You have used "
                            f"{usage:.1f}% of your monthly budget."
                        )

                    else:

                        st.success(
                            f"{category}: Your spending is within "
                            "the planned budget."
                        )

        else:

            st.info(
                "Create monthly budgets to receive category-wise "
                "budget recommendations."
            )

    else:

        st.info(
            "Start by adding income and expense transactions. "
            "Your Money Coach will use those records to provide insights."
        )

    st.divider()

    st.subheader("AI Financial Assistant")

    st.write(
        "Ask questions about your spending, savings, budgets, "
        "financial goals, emergency funds and debt management."
    )

    st.caption(
        "Powered by MoneyMentor's Multi-Agent AI System"
    )

    # Financial data permission

    use_financial_data = st.checkbox(
        "Allow AI to use my financial records",
        value=False,
        key="money_coach_data_permission"
    )

    st.caption(
        "Your questions and, when permission is enabled, "
        "relevant financial records and recent conversation "
        "may be sent to Google Gemini."
    )

    if use_financial_data:

        st.success(
            "Personalized Mode: Financial data access enabled."
        )

    else:

        st.info(
            "General Guidance Mode: Saved financial records "
            "will not be shared with the AI."
        )

    # Initialize chat history

    if "multi_agent_messages" not in st.session_state:

        st.session_state.multi_agent_messages = []

    # Remove old single-agent chat history

    if "money_coach_messages" in st.session_state:

        del st.session_state["money_coach_messages"]

    # Track financial data permission changes

    if "previous_coach_permission" not in st.session_state:

        st.session_state.previous_coach_permission = (
            use_financial_data
        )

    if (
        st.session_state.previous_coach_permission
        != use_financial_data
    ):

        st.session_state.multi_agent_messages = []

        st.session_state.previous_coach_permission = (
            use_financial_data
        )

        st.info(
            "Chat history has been cleared because "
            "your financial data permission changed."
        )

    # Display available agents

    with st.expander("View Available AI Agents"):

        st.markdown("""
        - **Supervisor Agent** — Automatic agent selection
        - **Spending Analysis Agent** — Income and expenses
        - **Budget Planning Agent** — Budget monitoring
        - **Savings and Goals Agent** — Financial goals
        - **Emergency Fund Agent** — Emergency savings
        - **Subscription and Debt Agent** — Financial commitments
        - **Financial Education Agent** — Financial literacy
        - **Financial Safety Agent** — Basic safety checks
        """)

    # Safety information

    st.caption(
        "Basic financial safety checks are enabled. "
        "Never share passwords, OTPs, PINs or card details."
    )

    # Clear chat history

    if st.button(
        "Clear Chat History",
        key="clear_multi_agent_chat"
    ):

        st.session_state.multi_agent_messages = []

        st.rerun()

    # Display previous messages

    for message in st.session_state.multi_agent_messages:

        with st.chat_message(message["role"]):

            if message["role"] == "assistant":

                if message.get("agent"):

                    st.markdown(
                        f"**{message['agent']}**"
                    )

                if message.get("routing_method"):

                    st.caption(
                        f"Routing method: "
                        f"{message['routing_method']}"
                    )

                if not message.get("success", True):

                    st.warning(message["content"])

                else:

                    st.markdown(message["content"])

            else:

                st.markdown(message["content"])

    # User question input

    user_question = st.chat_input(
        "Ask your MoneyMentor AI Coach..."
    )

    if user_question:

        # Check input before saving it to history

        input_check = safety_agent(user_question)

        if not input_check["safe"]:

            with st.chat_message("assistant"):

                st.markdown("**Financial Safety Agent**")

                st.warning(input_check["message"])

        else:

            # Prepare conversation history

            conversation_history = ""

            if use_financial_data:

                conversation_history = "\n".join(
                    f"{msg['role']}: {msg['content']}"
                    for msg in
                    st.session_state.multi_agent_messages[-10:]
                    if msg.get("success", True)
                )

            # Save user message

            st.session_state.multi_agent_messages.append({
                "role": "user",
                "content": user_question
            })

            with st.chat_message("user"):

                st.markdown(user_question)

            # Execute multi-agent system

            with st.chat_message("assistant"):

                with st.spinner(
                    "MoneyMentor is selecting the best "
                    "financial agent for your question..."
                ):

                    result = run_money_coach(
                        question=user_question,
                        use_financial_data=use_financial_data,
                        conversation_history=conversation_history
                    )

                agent_name = result.get(
                    "agent",
                    "MoneyMentor AI"
                )

                routing_method = result.get(
                    "routing_method",
                    "Unknown"
                )

                ai_response = result.get(
                    "response",
                    "Unable to generate a response."
                )

                success = result.get(
                    "success",
                    False
                )

                # Display selected agent

                st.markdown(
                    f"**{agent_name}**"
                )

                st.caption(
                    f"Routing method: {routing_method}"
                )

                # Display final response

                if success:

                    st.markdown(ai_response)

                else:

                    st.warning(ai_response)

                # Save assistant response

                st.session_state.multi_agent_messages.append({
                    "role": "assistant",
                    "content": ai_response,
                    "agent": agent_name,
                    "routing_method": routing_method,
                    "success": success
                })

            
    # --------------------------------------------------------
    # Financial Education
    # --------------------------------------------------------

    st.subheader("Learn Money Basics")

    with st.expander("1. What is a budget?"):

        st.write(
            "A budget is a plan for how you will use your income. "
            "It helps you track spending, manage needs and save money "
            "for future goals."
        )

    with st.expander("2. What is an emergency fund?"):

        st.write(
            "An emergency fund is money kept aside for unexpected "
            "situations such as medical expenses, urgent repairs "
            "or temporary loss of income."
        )

    with st.expander("3. What is a subscription trap?"):

        st.write(
            "A subscription trap happens when recurring payments "
            "continue even though you no longer use the service. "
            "Review subscriptions regularly and cancel unused ones."
        )

    with st.expander("4. What is a debt trap?"):

        st.write(
            "A debt trap occurs when borrowing and repayment costs "
            "become difficult to manage. Understand repayment terms "
            "and avoid borrowing beyond your repayment capacity."
        )

    with st.expander("5. What is the difference between needs and wants?"):

        st.write(
            "Needs are essential expenses such as food, housing "
            "and basic utilities. Wants are optional purchases "
            "that improve comfort or entertainment."
        )

    with st.expander("6. Why should you track expenses?"):

        st.write(
            "Tracking expenses helps you understand where your money "
            "goes, identify unnecessary spending and make better "
            "financial decisions."
        )

    st.caption(
        "MoneyMentor provides financial education and budgeting support. "
        "It does not provide investment advice, sell financial products "
        "or replace professional financial advice."
    )

st.markdown(
    """
    <div style="text-align:center; padding:15px; color:#64748b;">
        <strong>MoneyMentor</strong><br>
        Budgeting and Financial-Wellbeing Coach<br>
        <small>Understand your money. Plan your future.</small>
    </div>
    """,
    unsafe_allow_html=True
)

