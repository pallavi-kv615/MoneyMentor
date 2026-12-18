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

/* Main application */
.stApp {
    background-color: #EFF4FF;
    color: #173C83;
}

/* Header */
[data-testid="stHeader"] {
    background-color: transparent !important;
}

/* Compact dashboard layout */
section[data-testid="stMain"] .block-container,
div[data-testid="stMainBlockContainer"] {
    padding-top: 3rem !important;
    padding-bottom: 0.5rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    max-width: 100% !important;
}

/* Reduce vertical spacing */
[data-testid="stVerticalBlock"] {
    gap: 0.65rem !important;
}

/* Main headings */
section[data-testid="stMain"] h1 {
    color: #173C83 !important;
    font-size: 1.8rem !important;
    font-weight: 700 !important;
    line-height: 1.2 !important;
    margin: 0 !important;
    padding: 0.2rem 0 !important;
}

/* Section headings */
section[data-testid="stMain"] h2 {
    color: #173C83 !important;
    font-size: 1.35rem !important;
    font-weight: 600 !important;
    margin: 0.3rem 0 !important;
    padding: 0 !important;
}

/* Subheadings */
section[data-testid="stMain"] h3 {
    color: #173C83 !important;
    font-size: 1.1rem !important;
    margin: 0.2rem 0 !important;
    padding: 0 !important;
}

/* Compact metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D6E2FA !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    box-shadow: 0 3px 10px rgba(37,99,235,0.05);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #475569 !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #173C83 !important;
    font-size: 1.7rem !important;
    font-weight: 700 !important;
}

/* White content cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 12px !important;
}

/* Royal blue sidebar */
[data-testid="stSidebar"] {
    background-color: #173C83 !important;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* Compact sidebar */
[data-testid="stSidebarContent"] {
    padding-top: 0.5rem !important;
}

[data-testid="stSidebarUserContent"] {
    padding-top: 0.5rem !important;
    padding-bottom: 0.5rem !important;
}

[data-testid="stSidebar"]
[data-testid="stVerticalBlock"] {
    gap: 0.4rem !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    font-size: 1.1rem !important;
    margin: 0 !important;
    padding: 0 !important;
}

[data-testid="stSidebar"] p {
    font-size: 13px !important;
    margin: 0 !important;
}

[data-testid="stSidebar"] a {
    color: #DBEAFE !important;
}

/* Sidebar width */
@media (min-width: 769px) {
    section[data-testid="stSidebar"] {
        width: 235px !important;
        min-width: 235px !important;
        max-width: 235px !important;
    }
}

/* Navigation */
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 5px !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 5px 8px !important;
    border-radius: 7px !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background-color: #2563EB !important;
}

[data-testid="stSidebar"] label:has(input:checked) {
    background-color: #2563EB !important;
}

/* Sidebar buttons */
[data-testid="stSidebar"] button {
    background-color: #2563EB !important;
    border: 1px solid #60A5FA !important;
    border-radius: 8px !important;
    min-height: 35px !important;
}

[data-testid="stSidebar"] button:hover {
    background-color: #1D4ED8 !important;
}

/* Reduce divider spacing */
hr {
    margin-top: 0.5rem !important;
    margin-bottom: 0.5rem !important;
}

[data-testid="stSidebar"] hr {
    border-color: #5275B5 !important;
}

/* Primary buttons */
button[kind="primary"],
button[kind="primaryFormSubmit"] {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
}

/* Compact footer */
.moneymentor-footer {
    color: #64748B;
    font-size: 11px;
    text-align: center;
    padding: 5px;
    margin-top: 5px;
}

/* Mobile adjustments */
@media (max-width: 768px) {

    section[data-testid="stMain"] .block-container,
    div[data-testid="stMainBlockContainer"] {
        padding-top: 3rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    section[data-testid="stMain"] h1 {
        font-size: 1.5rem !important;
    }
}


/* Compact main content */

div[data-testid="stMainBlockContainer"] {
    padding-top: 2.5rem !important;
    padding-bottom: 0.5rem !important;
}

[data-testid="stMain"] [data-testid="stVerticalBlock"] {
    gap: 0.65rem !important;
}

/* Sidebar alignment */

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.75rem !important;
}

[data-testid="stSidebar"] p {
    line-height: 1.5 !important;
}

[data-testid="stSidebar"] a {
    color: #DBEAFE !important;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    line-height: 1.5 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 4px 8px !important;
}

/* Compact dashboard headings */

[data-testid="stMain"] h1 {
    font-size: 1.8rem !important;
}

[data-testid="stMain"] h2 {
    font-size: 1.3rem !important;
}

[data-testid="stMain"] h3 {
    font-size: 1.1rem !important;
}

/* Compact footer */

.moneymentor-footer {
    padding: 4px !important;
    margin-top: 4px !important;
    font-size: 11px !important;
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



def navigate_to(destination, transaction_type=None):
    st.session_state["moneymentor_navigation"] = destination

    if transaction_type is not None:
        st.session_state["transaction_type_selector"] = transaction_type



st.markdown("""
<style>

[data-testid="stSidebar"] {
    background: #173C83 !important;
}

[data-testid="stSidebarUserContent"] {
    padding-top: 0.8rem !important;
    padding-bottom: 1rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.45rem !important;
}

[data-testid="stSidebar"] p {
    line-height: 1.5 !important;
}

.mm-brand {
    padding: 4px 0 12px;
}

.mm-brand-title {
    font-size: 23px !important;
    font-weight: 750;
    color: white !important;
    line-height: 1.4 !important;
}

.mm-brand-subtitle {
    font-size: 11px !important;
    color: #BFDBFE !important;
    line-height: 1.6 !important;
    margin-top: 5px;
}

.mm-menu-label {
    font-size: 10px !important;
    font-weight: 600;
    letter-spacing: 1.5px;
    color: #BFDBFE !important;
    padding: 6px 0;
}

[data-testid="stSidebar"] button {
    width: 100% !important;
    min-height: 38px !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 8px !important;
    justify-content: flex-start !important;
    padding: 7px 10px !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] button p {
    font-size: 13px !important;
    color: #FFFFFF !important;
    font-weight: 500 !important;
    text-align: left !important;
    line-height: 1.4 !important;
}

[data-testid="stSidebar"] button:hover {
    background: #315AA0 !important;
    border-color: transparent !important;
}

[data-testid="stSidebar"] button[kind="primary"] {
    background: #2563EB !important;
    border: 1px solid #60A5FA !important;
}

[data-testid="stSidebar"] hr {
    margin: 10px 0 !important;
    border-color: #5275B5 !important;
}

.mm-account {
    background: #21488D;
    border: 1px solid #4268A8;
    border-radius: 10px;
    padding: 12px;
    margin: 3px 0 8px;
}

.mm-account-name {
    font-size: 15px !important;
    font-weight: 650;
    line-height: 1.5 !important;
    overflow-wrap: anywhere;
}

.mm-account-email {
    font-size: 11px !important;
    color: #BFDBFE !important;
    line-height: 1.6 !important;
    overflow-wrap: anywhere;
    margin-top: 4px;
}

.mm-account-label {
    font-size: 10px !important;
    color: #BFDBFE !important;
    letter-spacing: 1px;
    margin-bottom: 7px;
}

[data-testid="stSidebar"] .st-key-moneymentor_logout button {
    background: #2563EB !important;
    border: 1px solid #60A5FA !important;
    justify-content: center !important;
    min-height: 38px !important;
}


/* FINAL SIDEBAR ALIGNMENT */

[data-testid="stSidebarUserContent"] {
    padding-top: 0 !important;
    padding-left: 0.8rem !important;
    padding-right: 0.8rem !important;
}

[data-testid="stSidebarHeader"] {
    padding-top: 0.3rem !important;
    padding-bottom: 0.3rem !important;
    min-height: 30px !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.2rem !important;
}

.mm-brand {
    padding: 0 0 6px !important;
}

.mm-brand-title {
    font-size: 19px !important;
    white-space: nowrap !important;
    line-height: 1.4 !important;
}

.mm-brand-subtitle {
    font-size: 11px !important;
    margin-top: 5px !important;
    line-height: 1.4 !important;
}

.mm-menu-label {
    padding: 3px 0 !important;
}

[data-testid="stSidebar"] button {
    min-height: 33px !important;
    padding: 5px 8px !important;
    justify-content: flex-start !important;
    text-align: left !important;
}

[data-testid="stSidebar"] button
[data-testid="stMarkdownContainer"] {
    width: 100% !important;
    text-align: left !important;
}

[data-testid="stSidebar"] button p {
    text-align: left !important;
    font-size: 13px !important;
}

[data-testid="stSidebar"] hr {
    margin: 5px 0 !important;
}

.mm-account {
    padding: 9px !important;
    margin: 2px 0 5px !important;
}

.mm-account-label {
    margin-bottom: 4px !important;
}

.mm-account-email {
    margin-top: 2px !important;
}

[data-testid="stSidebar"] .st-key-moneymentor_logout button {
    min-height: 35px !important;
    justify-content: center !important;
}

[data-testid="stSidebar"] .st-key-moneymentor_logout button p {
    text-align: center !important;
}


/* SIDEBAR SPACING CORRECTION */

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.5rem !important;
}

.mm-brand {
    padding-bottom: 12px !important;
}

.mm-menu-label {
    display: block !important;
    line-height: 1.5 !important;
    padding: 6px 0 !important;
    margin-bottom: 6px !important;
}

[data-testid="stSidebar"] button {
    min-height: 34px !important;
}

[data-testid="stSidebar"] button p {
    width: 100% !important;
    text-align: left !important;
}

.mm-account {
    margin-top: 8px !important;
    margin-bottom: 10px !important;
    padding: 12px !important;
}

[data-testid="stSidebar"] .st-key-moneymentor_logout button {
    margin-top: 8px !important;
}

[data-testid="stSidebar"] .st-key-moneymentor_logout button p {
    text-align: center !important;
}

</style>
""", unsafe_allow_html=True)


# Initialize navigation

if "moneymentor_navigation" not in st.session_state:
    st.session_state["moneymentor_navigation"] = "Dashboard"


with st.sidebar:

    st.markdown(
        '<div class="mm-brand">'
        '<div class="mm-brand-title">💰 MoneyMentor</div>'
        '<div class="mm-brand-subtitle">'
        'Your Personal Financial Wellbeing Coach'
        '</div></div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        '<div class="mm-menu-label">MAIN MENU</div>',
        unsafe_allow_html=True
    )

    navigation_items = [
        ("Dashboard", "🏠"),
        ("Income & Expenses", "💳"),
        ("Statement Analyzer", "📄"),
        ("Budget Planner", "📊"),
        ("Financial Goals", "🎯"),
        ("Emergency Fund", "🛡️"),
        ("Subscriptions & Debt", "💰"),
        ("AI Money Coach", "🤖")
    ]

    for index, (destination, icon) in enumerate(navigation_items):

        active = (
            st.session_state["moneymentor_navigation"]
            == destination
        )

        st.button(
            f"{icon}  {destination}",
            key=f"sidebar_nav_{index}",
            width="stretch",
            type="primary" if active else "secondary",
            on_click=navigate_to,
            args=(destination,)
        )


page = st.session_state["moneymentor_navigation"]


show_user_profile()


# =====================================================
# DASHBOARD
# =====================================================

if page == "Dashboard":

    st.title("Financial Dashboard")

    st.caption(
        "Welcome to MoneyMentor! Manage your money and plan your future."
    )

    transactions = st.session_state.transactions.copy()

    total_income = transactions.loc[
        transactions["Type"] == "Income",
        "Amount"
    ].sum()

    total_expenses = transactions.loc[
        transactions["Type"] == "Expense",
        "Amount"
    ].sum()

    balance = total_income - total_expenses

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Income",
        money(total_income)
    )

    col2.metric(
        "Total Expenses",
        money(total_expenses)
    )

    col3.metric(
        "Available Balance",
        money(balance)
    )

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader("Quick Actions")

            st.caption("Choose an action to get started.")

            c1, c2 = st.columns(2)

            c1.button(
                "➕ Add Income",
                width="stretch",
                key="quick_income",
                on_click=navigate_to,
                args=("Income & Expenses", "Income")
            )

            c2.button(
                "➖ Add Expense",
                width="stretch",
                key="quick_expense",
                on_click=navigate_to,
                args=("Income & Expenses", "Expense")
            )

            c1.button(
                "📊 Set Budget",
                width="stretch",
                key="quick_budget",
                on_click=navigate_to,
                args=("Budget Planner",)
            )

            c2.button(
                "🎯 Set Goal",
                width="stretch",
                key="quick_goal",
                on_click=navigate_to,
                args=("Financial Goals",)
            )

            st.button(
                "🤖 Ask AI Money Coach",
                width="stretch",
                type="primary",
                key="quick_ai",
                on_click=navigate_to,
                args=("AI Money Coach",)
            )

    with right:

        with st.container(border=True):

            st.subheader("Expense Breakdown")

            expense_data = transactions[
                transactions["Type"] == "Expense"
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
                    hole=0.6
                )

                fig.update_layout(
                    height=185,
                    margin=dict(l=5, r=5, t=5, b=5),
                    paper_bgcolor="rgba(0,0,0,0)",
                    legend=dict(font=dict(size=10))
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

                st.info("No expenses recorded yet.")

                st.caption(
                    "Click Add Expense to record your first expense."
                )

    with st.expander("📋 Recent Transactions"):

        if not transactions.empty:

            recent = transactions.sort_values(
                "Date",
                ascending=False
            ).head(5).copy()

            recent["Date"] = pd.to_datetime(
                recent["Date"],
                errors="coerce"
            ).dt.strftime("%d-%m-%Y")

            st.dataframe(
                recent.drop(columns=["id"], errors="ignore"),
                width="stretch",
                hide_index=True,
                height=210
            )

        else:

            st.info("No transactions recorded yet.")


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
                value=None,
                placeholder="Enter amount",
                step=100.0
            )

            submitted = st.form_submit_button(
                "Save Transaction",
                width="stretch"
            )

            if submitted:

                st.session_state["transaction_saved"] = False

                if amount is None:

                    st.warning("Please enter an amount.")

                elif not description.strip():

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

                        st.success("Transaction saved successfully!", icon="✅")

                        st.toast("Transaction saved successfully!", icon="✅")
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

    st.caption(
        "Plan your monthly spending and track your expenses."
    )

    if st.session_state.get("budget_notification"):
        st.success(st.session_state["budget_notification"])

    if st.session_state.pop("budget_deleted", False):
        st.success("Budget deleted successfully!")
        st.toast("Budget deleted successfully!", icon="✅")
        
    # SET MONTHLY BUDGET

    with st.container(border=True):

        st.subheader("Set Monthly Budget")

        selected_month = st.date_input(
            "Select Month",
            value=date.today().replace(day=1),
            key="budget_selected_month"
        ).strftime("%Y-%m")

        with st.form("add_budget_form"):

            c1, c2 = st.columns(2)

            with c1:

                budget_category = st.selectbox(
                    "Expense Category",
                    EXPENSE_CATEGORIES
                )

            with c2:

                budget_amount = st.number_input(
                    "Monthly Budget Amount (₹)",
                    min_value=1.0,
                    value=None,
                    placeholder="Enter budget amount",
                    step=100.0
                )

            budget_submitted = st.form_submit_button(
                "Save Budget",
                type="primary",
                width="stretch"
            )

            if budget_submitted:

                if budget_amount is None:

                    st.warning(
                        "Please enter a budget amount."
                    )

                else:

                    try:

                        add_budget(
                            selected_month,
                            budget_category,
                            float(budget_amount)
                        )

                        st.session_state["budget_notification"] = (
                            f"Budget saved for {budget_category} successfully!"
                        )

                        st.rerun()




                    except Exception as error:

                        st.error(
                            f"Unable to save budget: {error}"
                        )

    # RETRIEVE MONTHLY DATA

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
            (
                monthly_expenses["Date"].dt.strftime("%Y-%m")
                == selected_month
            )
            & (monthly_expenses["type"] == "Expense")
        ]

    # CALCULATE BUDGET SUMMARY

    comparison_data = []

    for item in monthly_budgets:

        category = item["category"]
        budget = float(item["amount"])

        spent = 0.0

        if not monthly_expenses.empty:

            spent = float(
                monthly_expenses.loc[
                    monthly_expenses["category"] == category,
                    "amount"
                ].sum()
            )

        remaining = budget - spent

        percentage = (
            spent / budget * 100
            if budget > 0
            else 0
        )

        if percentage > 100:
            status = "Overspent"

        elif percentage >= 80:
            status = "Near Limit"

        else:
            status = "Within Budget"

        comparison_data.append({
            "Category": category,
            "Budget": budget,
            "Spent": spent,
            "Remaining": remaining,
            "Usage": percentage,
            "Status": status
        })

    budget_total = sum(
        item["Budget"]
        for item in comparison_data
    )

    spent_total = sum(
        item["Spent"]
        for item in comparison_data
    )

    remaining_total = budget_total - spent_total

    # OVERVIEW CARDS

    st.subheader("Monthly Budget Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Budget",
        money(budget_total)
    )

    c2.metric(
        "Spent in Budgeted Categories",
        money(spent_total)
    )

    c3.metric(
        "Remaining Budget",
        money(remaining_total)
    )

    if comparison_data:

        comparison_df = pd.DataFrame(comparison_data)

        left, right = st.columns(
            [1.2, 1],
            gap="medium"
        )

        # CATEGORY TRACKING

        with left:

            with st.container(border=True):

                st.subheader("Budget Tracking")

                display_df = comparison_df.copy()

                display_df["Usage"] = (
                    display_df["Usage"]
                    .clip(lower=0, upper=100)
                )

                for column in [
                    "Budget",
                    "Spent",
                    "Remaining"
                ]:

                    display_df[column] = (
                        display_df[column].apply(money)
                    )

                st.dataframe(
                    display_df,
                    width="stretch",
                    hide_index=True,
                    height=min(
                        300,
                        38 + len(display_df) * 36
                    ),
                    column_config={
                        "Usage": st.column_config.ProgressColumn(
                            "Usage",
                            format="%.0f%%",
                            min_value=0,
                            max_value=100
                        )
                    }
                )

                for item in comparison_data:

                    if item["Usage"] > 100:

                        st.error(
                            f'{item["Category"]}: '
                            f'Overspent by '
                            f'{money(abs(item["Remaining"]))}.'
                        )

                    elif item["Usage"] >= 80:

                        st.warning(
                            f'{item["Category"]}: '
                            f'{item["Usage"]:.1f}% used.'
                        )

                if all(
                    item["Usage"] < 80
                    for item in comparison_data
                ):

                    st.success(
                        "All categories are within budget."
                    )

        # COMPACT COMPARISON CHART

        with right:

            with st.container(border=True):

                st.subheader("Budget vs Spending")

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
                    color_discrete_map={
                        "Budget": "#2563EB",
                        "Spent": "#93C5FD"
                    }
                )

                fig.update_layout(
                    height=230,
                    margin=dict(
                        l=10,
                        r=10,
                        t=10,
                        b=10
                    ),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#173C83",
                    xaxis_title=None,
                    yaxis_title="Amount (₹)",
                    legend=dict(
                        orientation="h",
                        y=1.12,
                        x=0,
                        title=None
                    )
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                    config={
                        "displayModeBar": False
                    }
                )

        # MANAGE BUDGETS

        with st.expander("Manage Budgets"):

            budget_options = {
                f"{item['category']} - {money(item['amount'])}":
                item["id"]
                for item in monthly_budgets
            }

            selected_budget_label = st.selectbox(
                "Select a budget to delete",
                list(budget_options.keys()),
                key="delete_budget_selection"
            )

            confirm_delete = st.checkbox(
                "Confirm budget deletion",
                key="confirm_budget_deletion"
            )

            if st.button(
                "Delete Selected Budget",
                key="delete_selected_budget",
                disabled=not confirm_delete
            ):

                try:

                    delete_budget(
                        budget_options[selected_budget_label]
                    )

                    st.session_state["budget_deleted"] = True

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to delete budget: {error}"
                    )

    else:

        st.info(
            "No budgets created for this month. "
            "Use the form above to create your first budget."
        )

    # MONTHLY EXPENSE HISTORY

    with st.expander("Monthly Expense History"):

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

            history["Total Expenses"] = (
                history["Total Expenses"].apply(money)
            )

            st.dataframe(
                history,
                width="stretch",
                hide_index=True
            )

        else:

            st.info(
                "No expense transactions recorded "
                "for the selected month."
            )


# =====================================================
# FINANCIAL GOALS
# =====================================================


elif page == "Financial Goals":


    st.markdown("""
    <style>

    [data-testid="stMainBlockContainer"],
    [data-testid="stMain"] .block-container {
        padding-top: 2.5rem !important;
        padding-bottom: 0.5rem !important;
    }

    [data-testid="stMain"] [data-testid="stVerticalBlock"] {
        gap: 0.6rem !important;
    }

    [data-testid="stMain"] [data-testid="stForm"] {
        padding: 0.6rem !important;
        border: none !important;
    }

    [data-testid="stMain"] h1 {
        padding-bottom: 0.2rem !important;
    }

    [data-testid="stMain"] h3 {
        padding-top: 0.2rem !important;
        padding-bottom: 0.2rem !important;
    }

    [data-testid="stMain"] .moneymentor-footer {
        margin-top: 5px !important;
        padding: 5px !important;
    }

    </style>
    """, unsafe_allow_html=True)

    st.title("Financial Goals")

    st.caption(
        "Set savings goals, track your progress and plan your future."
    )

    notification = st.session_state.get(
    "goal_notification", None
    )

    if notification:

        st.success(notification)
        st.toast(notification, icon="✅")


    # CREATE FINANCIAL GOAL

    with st.expander(
        "➕ Create a New Goal",
        expanded=False
    ):

        form_version = st.session_state.get(
            "goal_form_version", 0
        )

        with st.form(
            f"add_financial_goal_{form_version}"
        ):

            c1, c2 = st.columns(2)

            with c1:

                goal_name = st.text_input(
                    "Goal Name",
                    placeholder="Example: Buy a Laptop"
                )

                goal_amount = st.number_input(
                    "Target Amount (₹)",
                    min_value=1.0,
                    value=None,
                    placeholder="Enter target amount",
                    step=500.0
                )

            with c2:

                target_date = st.date_input(
                    "Target Date",
                    value=date.today(),
                    min_value=date.today()
                )

                current_savings = st.number_input(
                    "Already Saved (₹)",
                    min_value=0.0,
                    value=None,
                    placeholder="Enter saved amount (optional)",
                    step=500.0
                )

            goal_submitted = st.form_submit_button(
                "Create Goal",
                type="primary",
                width="stretch"
            )

            if goal_submitted:

                saved_amount = (
                    current_savings
                    if current_savings is not None
                    else 0.0
                )

                if not goal_name.strip():

                    st.warning(
                        "Please enter a goal name."
                    )

                elif goal_amount is None:

                    st.warning(
                        "Please enter a target amount."
                    )

                elif saved_amount > goal_amount:

                    st.error(
                        "Current savings cannot be greater "
                        "than the target amount."
                    )

                else:

                    try:

                        add_goal(
                            goal_name.strip(),
                            float(goal_amount),
                            float(saved_amount),
                            target_date
                        )

                    except Exception as error:

                        st.error(
                            f"Unable to create goal: {error}"
                        )

                    else:

                        st.session_state[
                            "goal_notification"
                        ] = "Financial goal created successfully!"

                        st.session_state[
                            "goal_form_version"
                        ] = form_version + 1

                        st.rerun()

    # LOAD SAVED GOALS

    goals = get_goals()

    total_saved = sum(
        float(goal["saved"])
        for goal in goals
    )

    completed_goals = sum(
        1 for goal in goals
        if float(goal["saved"]) >= float(goal["target"])
    )

    # OVERVIEW CARDS

    st.subheader("Financial Goals Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Goals",
        len(goals)
    )

    c2.metric(
        "Total Savings",
        money(total_saved)
    )

    c3.metric(
        "Completed Goals",
        completed_goals
    )

    # DISPLAY FINANCIAL GOALS

    st.subheader("My Financial Goals")

    if goals:

        for goal in goals:

            goal_id = goal["id"]

            target = float(goal["target"])
            saved = float(goal["saved"])

            remaining = max(target - saved, 0)

            progress = (
                saved / target
                if target > 0
                else 0
            )

            deadline = datetime.strptime(
                goal["date"],
                "%Y-%m-%d"
            ).date()

            days_remaining = (
                deadline - date.today()
            ).days

            with st.container(border=True):

                st.markdown(
                    f"**🎯 {goal['name']}**"
                )

                c1, c2, c3 = st.columns(3)

                with c1:

                    st.caption("Target Amount")
                    st.write(money(target))

                with c2:

                    st.caption("Amount Saved")
                    st.write(money(saved))

                with c3:

                    st.caption("Remaining Amount")
                    st.write(money(remaining))

                st.progress(
                    max(0.0, min(progress, 1.0)),
                    text=f"{progress * 100:.1f}% completed"
                )

                st.caption(
                    f"Target Date: "
                    f"{deadline.strftime('%d-%m-%Y')}"
                )

                # SAVINGS PLAN

                if remaining <= 0:

                    st.success(
                        "Congratulations! Goal achieved."
                    )

                elif days_remaining > 0:

                    if days_remaining >= 30:

                        months_remaining = (
                            days_remaining / 30.44
                        )

                        monthly_savings = (
                            remaining / months_remaining
                        )

                        st.info(
                            f"{days_remaining} days remaining | "
                            f"Estimated monthly savings: "
                            f"{money(monthly_savings)}"
                        )

                    else:

                        daily_savings = (
                            remaining / days_remaining
                        )

                        st.info(
                            f"{days_remaining} days remaining | "
                            f"Estimated daily savings: "
                            f"{money(daily_savings)}"
                        )

                elif days_remaining == 0:

                    st.warning(
                        "Your goal is due today."
                    )

                else:

                    st.warning(
                        "Target date has passed. "
                        "Review your savings plan."
                    )

                # MANAGE INDIVIDUAL GOAL

                with st.expander(
                    f"Manage {goal['name']}"
                ):

                    with st.form(
                        f"update_goal_{goal_id}"
                    ):

                        st.caption(
                            f"Current savings: {money(saved)}"
                        )

                        updated_savings = st.number_input(
                            "New Total Savings (₹)",
                            min_value=0.0,
                            max_value=target,
                            value=None,
                            placeholder="Enter updated total savings",
                            step=100.0,
                            key=f"goal_savings_{goal_id}"
                        )

                        update_submitted = (
                            st.form_submit_button(
                                "Update Progress",
                                type="primary",
                                width="stretch"
                            )
                        )

                        if update_submitted:

                            if updated_savings is None:

                                st.warning(
                                    "Please enter your total savings."
                                )

                            else:

                                try:

                                    update_goal(
                                        goal_id,
                                        float(updated_savings)
                                    )

                                    st.session_state[
                                        "goal_notification"
                                    ] = "Goal progress updated successfully!"

                                    st.rerun()

                                except Exception as error:

                                    st.error(
                                        f"Unable to update goal: {error}"
                                    )

                    confirm_delete = st.checkbox(
                        "Confirm goal deletion",
                        key=f"confirm_goal_delete_{goal_id}"
                    )

                    if st.button(
                        "Delete Goal",
                        key=f"delete_goal_{goal_id}",
                        disabled=not confirm_delete,
                        width="stretch"
                    ):

                        try:

                            delete_goal(goal_id)

                            st.session_state[
                                "goal_notification"
                            ] = "Goal deleted successfully!"

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Unable to delete goal: {error}"
                            )

    else:

        st.info(
            "No financial goals created yet. "
            "Create your first savings goal above."
        )

    st.caption(
        "Savings estimates are educational and "
        "do not include interest or inflation."
    )


# =====================================================
# EMERGENCY FUND
# =====================================================


elif page == "Emergency Fund":

    st.markdown("""
    <style>
    [data-testid="stMainBlockContainer"],
    [data-testid="stMain"] .block-container {
        padding-top: 2.5rem !important;
        padding-bottom: 0.5rem !important;
    }

    [data-testid="stMain"] [data-testid="stVerticalBlock"] {
        gap: 0.7rem !important;
    }

    [data-testid="stMain"] [data-testid="stForm"] {
        border: none !important;
        padding: 0.5rem !important;
    }

    [data-testid="stMain"] h1,
    [data-testid="stMain"] h3 {
        padding-bottom: 0.2rem !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.title("Emergency Fund Planner")

    st.caption(
        "Build your financial safety fund for unexpected expenses."
    )

    notification = st.session_state.get(
    "emergency_notification", None
    )

    if notification:
        st.success(notification)
        st.toast(notification, icon="✅")

    # LOAD EXISTING PLAN

    plan = get_emergency_plan() or {}

    coverage_options = [3, 4, 5, 6, 9, 12]

    saved_months = int(plan.get("months", 6))

    selected_index = (
        coverage_options.index(saved_months)
        if saved_months in coverage_options
        else 3
    )

    form_title = (
        "✏️ Update Emergency Fund Plan"
        if plan
        else "➕ Create Emergency Fund Plan"
    )

    # CREATE OR UPDATE PLAN

    with st.expander(
        form_title,
        expanded=not bool(plan)
    ):

        with st.form("emergency_fund_form"):

            c1, c2 = st.columns(2)

            with c1:

                essential_expenses = st.number_input(
                    "Monthly Essential Expenses (₹)",
                    min_value=1.0,
                    value=(
                        float(plan["expenses"])
                        if plan and float(plan["expenses"]) >= 1
                        else None
                    ),
                    placeholder="Enter monthly expenses",
                    step=500.0
                )

                existing_fund = st.number_input(
                    "Current Emergency Savings (₹)",
                    min_value=0.0,
                    value=(
                        float(plan["current"])
                        if plan else None
                    ),
                    placeholder="Enter current savings (optional)",
                    step=500.0
                )

            with c2:

                coverage_months = st.selectbox(
                    "Months of Expenses to Cover",
                    coverage_options,
                    index=selected_index,
                    format_func=lambda x: f"{x} Months"
                )

                monthly_contribution = st.number_input(
                    "Amount You Can Save Monthly (₹)",
                    min_value=0.0,
                    value=(
                        float(plan["monthly"])
                        if plan else None
                    ),
                    placeholder="Enter monthly savings (optional)",
                    step=500.0
                )

            emergency_submitted = st.form_submit_button(
                "Save Emergency Fund Plan",
                type="primary",
                width="stretch"
            )

            if emergency_submitted:

                if essential_expenses is None:

                    st.warning(
                        "Please enter your monthly essential expenses."
                    )

                elif essential_expenses <= 0:

                    st.error(
                        "Monthly expenses must be greater than zero."
                    )

                else:

                    try:

                        save_emergency_plan(
                            float(essential_expenses),
                            int(coverage_months),
                            float(existing_fund or 0),
                            float(monthly_contribution or 0)
                        )

                    except Exception as error:

                        st.error(
                            f"Unable to save emergency fund: {error}"
                        )

                    else:

                        st.session_state[
                            "emergency_notification"
                        ] = "Emergency fund plan saved successfully!"

                        st.rerun()

    # LOAD SAVED PLAN

    plan = get_emergency_plan()

    if not plan:

        st.info(
            "Create your emergency fund plan to start tracking your savings."
        )

    else:

        expenses = float(plan["expenses"])
        months = int(plan["months"])
        current_fund = float(plan["current"])
        monthly_saving = float(plan["monthly"])

        target_fund = expenses * months

        remaining_fund = max(
            target_fund - current_fund, 0
        )

        progress = (
            current_fund / target_fund
            if target_fund > 0 else 0
        )

        progress = max(0.0, min(progress, 1.0))

        months_covered = (
            current_fund / expenses
            if expenses > 0 else 0
        )

        # OVERVIEW CARDS

        st.subheader("Emergency Fund Overview")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Target Fund",
            money(target_fund)
        )

        c2.metric(
            "Current Savings",
            money(current_fund)
        )

        c3.metric(
            "Remaining Amount",
            money(remaining_fund)
        )

        # PROGRESS AND SAVINGS PLAN

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.subheader("Emergency Fund Progress")

                st.progress(
                    progress,
                    text=f"{progress * 100:.1f}% completed"
                )

                st.write(
                    f"**Current Coverage:** "
                    f"{months_covered:.1f} months"
                )

                st.write(
                    f"**Target Coverage:** "
                    f"{months} months"
                )

        with right:

            with st.container(border=True):

                st.subheader("Your Savings Plan")

                st.write(
                    f"**Monthly Expenses:** "
                    f"{money(expenses)}"
                )

                st.write(
                    f"**Monthly Contribution:** "
                    f"{money(monthly_saving)}"
                )

                if remaining_fund <= 0:

                    st.success(
                        "Congratulations! Target achieved."
                    )

                elif monthly_saving > 0:

                    months_needed = (
                        remaining_fund / monthly_saving
                    )

                    st.info(
                        f"Estimated completion: "
                        f"{months_needed:.1f} months."
                    )

                else:

                    st.warning(
                        "Set a monthly contribution to estimate completion."
                    )

    # EDUCATIONAL GUIDELINES

    with st.expander("📘 Emergency Fund Guidelines"):

        st.markdown("**Why is an emergency fund important?**")

        st.write(
            "It helps you manage unexpected expenses without "
            "immediately depending on loans or credit cards."
        )

        st.markdown("**How much should I save?**")

        st.write(
            "Three to six months of essential expenses is a common "
            "starting guideline. Your target depends on your circumstances."
        )

        st.markdown("**How can I build my emergency fund?**")

        st.write(
            "Start with manageable monthly savings and gradually "
            "increase your contribution when affordable."
        )

    st.caption(
        "Educational estimates only. Calculations exclude "
        "interest, inflation and future changes in expenses."
    )


# =====================================================
# SUBSCRIPTIONS AND DEBT
# =====================================================

elif page == "Subscriptions & Debt":

    st.markdown("""
        <style>
        .st-key-commitments_section button[role="tab"][aria-selected="true"] {
            color: #2563eb !important;
        }

        .st-key-commitments_section [data-baseweb="tab-highlight"] {
            background-color: #2563eb !important;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("Subscriptions & Debt")
    st.caption(
        "Manage recurring payments, debts and financial commitments."
    )

    notification = st.session_state.get(
    "commitment_notification", None
    )

    if notification:
        st.success(notification)
        st.toast(notification, icon="✅")

    subscriptions = get_subscriptions()
    debts = get_debts()

    # =================================================
    # MONTHLY CALCULATIONS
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

    total_commitments = monthly_subscriptions + monthly_debt

    # =================================================
    # FINANCIAL OVERVIEW
    # =================================================

    st.subheader("Financial Commitments Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Monthly Subscriptions",
        money(monthly_subscriptions)
    )

    c2.metric(
        "Total Outstanding Debt",
        money(total_debt)
    )

    c3.metric(
        "Monthly Debt Payments",
        money(monthly_debt)
    )

    with st.container(key="commitments_section"):

        subscription_tab, debt_tab, analysis_tab = st.tabs([
            "Subscriptions",
            "Debt Management",
            "Financial Risk Analysis"
        ])

        # =============================================
        # SUBSCRIPTIONS
        # =============================================

        with subscription_tab:

            with st.expander(
                "➕ Add New Subscription",
                expanded=False
            ):

                with st.form(
                    "add_subscription_form",
                    border=False
                ):

                    c1, c2, c3 = st.columns(3)

                    with c1:

                        subscription_name = st.text_input(
                            "Subscription Name",
                            placeholder="Example: Netflix"
                        )

                    with c2:

                        subscription_amount = st.number_input(
                            "Subscription Amount (₹)",
                            min_value=1.0,
                            value=None,
                            placeholder="Enter amount",
                            step=50.0
                        )

                    with c3:

                        frequency = st.selectbox(
                            "Payment Frequency",
                            ["Monthly", "Weekly", "Yearly"]
                        )

                    submitted = st.form_submit_button(
                        "Save Subscription",
                        type="primary",
                        width="stretch"
                    )

                    if submitted:

                        if not subscription_name.strip():

                            st.warning(
                                "Please enter a subscription name."
                            )

                        elif subscription_amount is None:

                            st.warning(
                                "Please enter the subscription amount."
                            )

                        else:

                            duplicate = any(
                                item["name"].strip().lower()
                                == subscription_name.strip().lower()
                                and float(item["amount"])
                                == float(subscription_amount)
                                and item["frequency"] == frequency
                                for item in get_subscriptions()
                            )

                            if duplicate:

                                st.warning(
                                    "This subscription already exists."
                                )

                            else:

                                try:

                                    add_subscription(
                                        subscription_name.strip(),
                                        float(subscription_amount),
                                        frequency
                                    )

                                    st.session_state[
                                        "commitment_notification"
                                    ] = "Subscription saved successfully!"

                                    st.rerun()

                                except Exception as error:

                                    st.error(
                                        f"Unable to save subscription: {error}"
                                    )

            st.subheader("My Subscriptions")

            if subscriptions:

                subscription_rows = []

                for item in subscriptions:

                    monthly_cost = monthly_subscription_cost(item)

                    subscription_rows.append({
                        "Subscription": item["name"],
                        "Payment Amount": money(item["amount"]),
                        "Frequency": item["frequency"],
                        "Monthly Cost": money(monthly_cost),
                        "Annual Cost": money(monthly_cost * 12)
                    })

                st.dataframe(
                    pd.DataFrame(subscription_rows),
                    hide_index=True,
                    width="stretch",
                    height=min(
                        38 + len(subscription_rows) * 35,
                        250
                    )
                )

                st.info(
                    "Estimated annual subscription cost: "
                    f"{money(monthly_subscriptions * 12)}"
                )

                with st.expander("Manage Subscriptions"):

                    subscription_options = {
                        f"{item['name']} - "
                        f"{money(item['amount'])} "
                        f"({item['frequency']}) "
                        f"[ID: {item['id']}]": item["id"]
                        for item in subscriptions
                    }

                    selected_subscription = st.selectbox(
                        "Select Subscription",
                        list(subscription_options.keys()),
                        key="manage_subscription_selection"
                    )

                    confirm_subscription_delete = st.checkbox(
                        "Confirm subscription deletion",
                        key="confirm_subscription_delete"
                    )

                    if st.button(
                        "Delete Subscription",
                        key="delete_selected_subscription",
                        disabled=not confirm_subscription_delete,
                        width="stretch"
                    ):

                        try:

                            delete_subscription(
                                subscription_options[
                                    selected_subscription
                                ]
                            )

                            st.session_state[
                                "commitment_notification"
                            ] = "Subscription deleted successfully!"

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Unable to delete subscription: {error}"
                            )

            else:

                st.info(
                    "No subscriptions added yet. "
                    "Add your first subscription above."
                )

            # =========================================
            # AUTOMATIC SUBSCRIPTION DETECTION
            # =========================================

            with st.expander(
                "🔍 Automatic Subscription Detection"
            ):

                st.caption(
                    "Scan saved expenses to identify possible "
                    "recurring payments."
                )

                if st.button(
                    "Scan Transactions",
                    type="primary",
                    width="stretch",
                    key="scan_recurring_payments"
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
                            float(record["amount"]), 2
                        )

                        detection_key = (
                            description,
                            amount
                        )

                        if detection_key not in detected:

                            detected[detection_key] = set()

                        detected[detection_key].add(
                            str(record["date"])
                        )

                    recurring = []

                    for (
                        description, amount
                    ), dates in detected.items():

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

                        if all(
                            25 <= gap <= 35
                            for gap in gaps
                        ):

                            estimated_frequency = "Monthly"

                        elif all(
                            6 <= gap <= 8
                            for gap in gaps
                        ):

                            estimated_frequency = "Weekly"

                        elif all(
                            350 <= gap <= 380
                            for gap in gaps
                        ):

                            estimated_frequency = "Yearly"

                        else:
                            continue

                        recurring.append({
                            "Description": description.title(),
                            "Amount": money(amount),
                            "Occurrences": len(dates),
                            "Possible Frequency": estimated_frequency
                        })

                    if recurring:

                        st.success(
                            "Possible recurring payments detected."
                        )

                        st.dataframe(
                            pd.DataFrame(recurring),
                            hide_index=True,
                            width="stretch"
                        )

                        st.warning(
                            "Review these possible recurring payments "
                            "before adding them as subscriptions."
                        )

                    else:

                        st.info(
                            "No recurring payment patterns detected."
                        )

        # =============================================
        # DEBT MANAGEMENT
        # =============================================

        with debt_tab:

            with st.expander(
                "➕ Add New Debt",
                expanded=False
            ):

                with st.form(
                    "add_debt_form",
                    border=False
                ):

                    c1, c2, c3 = st.columns(3)

                    with c1:

                        debt_name = st.text_input(
                            "Debt Name",
                            placeholder="Example: Education Loan"
                        )

                    with c2:

                        debt_amount = st.number_input(
                            "Outstanding Amount (₹)",
                            min_value=1.0,
                            value=None,
                            placeholder="Enter debt amount",
                            step=500.0
                        )

                    with c3:

                        monthly_payment = st.number_input(
                            "Monthly Repayment (₹)",
                            min_value=1.0,
                            value=None,
                            placeholder="Enter monthly payment",
                            step=100.0
                        )

                    debt_submitted = st.form_submit_button(
                        "Save Debt",
                        type="primary",
                        width="stretch"
                    )

                    if debt_submitted:

                        if not debt_name.strip():

                            st.warning(
                                "Please enter a debt name."
                            )

                        elif debt_amount is None:

                            st.warning(
                                "Please enter the outstanding amount."
                            )

                        elif monthly_payment is None:

                            st.warning(
                                "Please enter the monthly repayment."
                            )

                        else:

                            duplicate = any(
                                item["name"].strip().lower()
                                == debt_name.strip().lower()
                                and float(item["amount"])
                                == float(debt_amount)
                                and float(item["monthly_payment"])
                                == float(monthly_payment)
                                for item in get_debts()
                            )

                            if duplicate:

                                st.warning(
                                    "This debt record already exists."
                                )

                            else:

                                try:

                                    add_debt(
                                        debt_name.strip(),
                                        float(debt_amount),
                                        float(monthly_payment)
                                    )

                                    st.session_state[
                                        "commitment_notification"
                                    ] = "Debt record saved successfully!"

                                    st.rerun()

                                except Exception as error:

                                    st.error(
                                        f"Unable to save debt: {error}"
                                    )

            st.subheader("My Debt Records")

            if debts:

                debt_rows = []

                for item in debts:

                    outstanding = float(item["amount"])

                    repayment = float(
                        item["monthly_payment"]
                    )

                    repayment_period = (
                        f"{outstanding / repayment:.1f} months"
                        if repayment > 0
                        else "Not available"
                    )

                    debt_rows.append({
                        "Debt Name": item["name"],
                        "Outstanding Amount": money(outstanding),
                        "Monthly Payment": money(repayment),
                        "Estimated Repayment": repayment_period
                    })

                st.dataframe(
                    pd.DataFrame(debt_rows),
                    hide_index=True,
                    width="stretch",
                    height=min(
                        38 + len(debt_rows) * 35,
                        250
                    )
                )

                st.caption(
                    "Repayment estimates exclude interest, "
                    "fees and changes in loan terms."
                )

                with st.expander("Manage Debt Records"):

                    debt_options = {
                        f"{item['name']} - "
                        f"{money(item['amount'])} "
                        f"[ID: {item['id']}]": item["id"]
                        for item in debts
                    }

                    selected_debt = st.selectbox(
                        "Select Debt",
                        list(debt_options.keys()),
                        key="manage_debt_selection"
                    )

                    confirm_debt_delete = st.checkbox(
                        "Confirm debt deletion",
                        key="confirm_debt_delete"
                    )

                    if st.button(
                        "Delete Debt",
                        key="delete_selected_debt",
                        disabled=not confirm_debt_delete,
                        width="stretch"
                    ):

                        try:

                            delete_debt(
                                debt_options[selected_debt]
                            )

                            st.session_state[
                                "commitment_notification"
                            ] = "Debt deleted successfully!"

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Unable to delete debt: {error}"
                            )

            else:

                st.info(
                    "No debt records added yet."
                )

        # =============================================
        # FINANCIAL RISK ANALYSIS
        # =============================================

        with analysis_tab:

            st.caption(
                "Understand how recurring financial commitments "
                "affect your monthly income."
            )

            monthly_income = st.number_input(
                "Monthly Take-Home Income (₹)",
                min_value=0.0,
                value=None,
                placeholder="Enter monthly income",
                step=1000.0,
                key="commitments_monthly_income"
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Monthly Commitments",
                money(total_commitments)
            )

            c2.metric(
                "Annual Subscription Cost",
                money(monthly_subscriptions * 12)
            )

            if monthly_income is not None and monthly_income > 0:

                debt_ratio = (
                    monthly_debt / monthly_income
                ) * 100

                subscription_ratio = (
                    monthly_subscriptions / monthly_income
                ) * 100

                remaining_income = (
                    monthly_income - total_commitments
                )

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Debt-to-Income Ratio",
                    f"{debt_ratio:.1f}%"
                )

                c2.metric(
                    "Subscription Ratio",
                    f"{subscription_ratio:.1f}%"
                )

                c3.metric(
                    "Income After Commitments",
                    money(remaining_income)
                )

                left, right = st.columns(2)

                with left:

                    with st.container(border=True):

                        st.subheader("Income Allocation")

                        st.write(
                            f"Debt repayments: {debt_ratio:.1f}%"
                        )

                        st.progress(
                            min(debt_ratio / 100, 1.0)
                        )

                        st.write(
                            f"Subscriptions: {subscription_ratio:.1f}%"
                        )

                        st.progress(
                            min(subscription_ratio / 100, 1.0)
                        )

                with right:

                    with st.container(border=True):

                        st.subheader("Financial Alerts")

                        if debt_ratio >= 40:

                            st.error(
                                "High debt repayment burden. "
                                "Review your budget."
                            )

                        elif debt_ratio >= 20:

                            st.warning(
                                "A noticeable portion of income "
                                "goes towards debt."
                            )

                        else:

                            st.success(
                                "Debt repayments are below "
                                "the project's warning threshold."
                            )

                        if subscription_ratio >= 10:

                            st.warning(
                                "Review unnecessary subscriptions."
                            )

                        else:

                            st.info(
                                "Regularly review recurring payments."
                            )

                        if total_commitments >= monthly_income:

                            st.error(
                                "Monthly commitments equal or "
                                "exceed your income."
                            )

                st.caption(
                    "Remaining income does not deduct other "
                    "essential living expenses."
                )

            else:

                st.info(
                    "Enter a positive monthly income to view "
                    "your financial risk indicators."
                )

            with st.expander("📘 Financial Education"):

                st.markdown(
                    "**What is a debt trap?**"
                )

                st.write(
                    "A debt trap occurs when a person repeatedly "
                    "borrows money to repay existing debts."
                )

                st.markdown(
                    "**How can I reduce subscription spending?**"
                )

                st.write(
                    "Review recurring payments, cancel unused "
                    "services and check automatic renewals."
                )

                st.markdown(
                    "**How can I manage debt responsibly?**"
                )

                st.write(
                    "Track outstanding balances, understand "
                    "interest charges and make payments on time."
                )

    st.caption(
        "Risk thresholds are illustrative project guidelines, "
        "not universal financial standards. Educational use only."
    )
   
    
elif page == "AI Money Coach":

    st.markdown("""
    <style>
    [data-testid="stMainBlockContainer"] {
    padding-top: 1.5rem !important;
    padding-bottom: 0.3rem !important;
    }

    [data-testid="stMain"] h1 {
        font-size: 30px !important;
        color: #173b80 !important;
        padding-bottom: 0 !important;
    }

    [data-testid="stMain"] h2 {
        font-size: 20px !important;
    }

    [data-testid="stMain"] h3 {
        font-size: 18px !important;
    }

    [data-testid="stMain"] [data-testid="stVerticalBlock"] {
    gap: 0.3rem !important;
    }

    [data-testid="stChatMessage"] {
        border-radius: 12px;
        border: 1px solid #dbe5f5;
        background-color: #ffffff;
    }

    [data-testid="stProgress"] div[role="progressbar"] > div {
        background-color: #2563eb;
    }
    </style>
    """, unsafe_allow_html=True)

    st.title("AI Money Coach")

    st.caption(
        "Your personal AI-powered financial wellbeing assistant."
    )

    # =================================================
    # FINANCIAL OVERVIEW
    # =================================================

    transactions = get_transactions()

    total_income = 0.0
    total_expenses = 0.0

    coach_df = pd.DataFrame(
        columns=["type", "amount", "category", "date"]
    )

    if transactions:

        coach_df = pd.DataFrame(transactions)

        coach_df["amount"] = pd.to_numeric(
            coach_df["amount"],
            errors="coerce"
        ).fillna(0)

        total_income = float(
            coach_df.loc[
                coach_df["type"] == "Income",
                "amount"
            ].sum()
        )

        total_expenses = float(
            coach_df.loc[
                coach_df["type"] == "Expense",
                "amount"
            ].sum()
        )

    balance = total_income - total_expenses

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Recorded Income",
        money(total_income)
    )

    c2.metric(
        "Recorded Expenses",
        money(total_expenses)
    )

    c3.metric(
        "Recorded Balance",
        money(balance)
    )

    # =================================================
    # FINANCIAL INSIGHTS AND BUDGET RECOMMENDATIONS
    # =================================================

    with st.expander(
        "📊 Financial Insights & Budget Recommendations",
        expanded=False
    ):

        st.markdown("**Personalized Financial Insights**")

        if total_income > 0:

            savings_rate = (
                balance / total_income
            ) * 100

            if savings_rate >= 30:

                st.success(
                    f"Your recorded balance is "
                    f"{savings_rate:.1f}% of your income. "
                    "Maintain a realistic budget and "
                    "continue building your savings."
                )

            elif savings_rate >= 10:

                st.info(
                    f"Your recorded balance is "
                    f"{savings_rate:.1f}% of your income. "
                    "Review your spending to identify "
                    "opportunities to save more."
                )

            else:

                st.warning(
                    "Your recorded balance is relatively low. "
                    "Review essential and non-essential expenses."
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

            if not category_totals.empty:

                largest_category = category_totals.index[0]
                largest_amount = category_totals.iloc[0]

                st.info(
                    f"Highest spending category: "
                    f"**{largest_category}** — "
                    f"{money(largest_amount)}"
                )

        st.markdown("**Budget Recommendations**")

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
                            f"{category}: Budget exceeded by "
                            f"{money(spent - limit)}."
                        )

                    elif usage >= 80:

                        st.info(
                            f"{category}: "
                            f"{usage:.1f}% of budget used."
                        )

                    else:

                        st.success(
                            f"{category}: Spending is within "
                            "the planned budget."
                        )

        else:

            st.info(
                "Create monthly budgets to receive recommendations."
            )

    # =================================================
    # AI FINANCIAL ASSISTANT
    # =================================================

    st.subheader("🤖 AI Financial Assistant")

    st.caption(
        "Powered by MoneyMentor's Multi-Agent AI System"
    )

    permission_col, clear_col = st.columns([3, 1])

    with permission_col:

        use_financial_data = st.checkbox(
            "Allow AI to use my financial records",
            value=False,
            key="money_coach_data_permission"
        )

    # Initialize chat history

    if "multi_agent_messages" not in st.session_state:

        st.session_state.multi_agent_messages = []

    if "money_coach_messages" in st.session_state:

        del st.session_state["money_coach_messages"]

    # Track permission changes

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

        st.toast(
            "Chat history cleared because permission changed.",
            icon="🔒"
        )

    with clear_col:

        if st.button(
            "Clear Chat History",
            key="clear_multi_agent_chat",
            width="stretch"
        ):

            st.session_state.multi_agent_messages = []

            st.rerun()

    if use_financial_data:

        st.caption(
            "🟢 Personalized Mode — Relevant financial records "
            "and recent conversation may be shared with Gemini."
        )

    else:

        st.caption(
            "🔒 General Guidance Mode — Saved financial "
            "records are not shared with the AI."
        )

    st.caption(
        "Questions may be sent to Google Gemini. "
        "Never share passwords, OTPs, PINs or card details."
    )

    # =================================================
    # CHAT INTERFACE
    # =================================================

    with st.container(border=True):

        if not st.session_state.multi_agent_messages:

            st.markdown("**👋 Welcome to MoneyMentor AI!**")

            st.write(
                "Ask me about expenses, budgeting, savings, "
                "financial goals, emergency funds or debt management."
            )

            st.caption(
                "Try asking: How can I improve my savings?"
            )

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

        # Chat input inside the container

        user_question = st.chat_input(
            "Ask your MoneyMentor AI Coach..."
        )

        if user_question:

            input_check = safety_agent(user_question)

            if not input_check["safe"]:

                with st.chat_message("assistant"):

                    st.markdown(
                        "**Financial Safety Agent**"
                    )

                    st.warning(
                        input_check["message"]
                    )

            else:

                conversation_history = ""

                if use_financial_data:

                    conversation_history = "\n".join(
                        f"{msg['role']}: {msg['content']}"
                        for msg in
                        st.session_state.multi_agent_messages[-10:]
                        if msg.get("success", True)
                    )

                st.session_state.multi_agent_messages.append({
                    "role": "user",
                    "content": user_question
                })

                with st.chat_message("user"):

                    st.markdown(user_question)

                with st.chat_message("assistant"):

                    with st.spinner(
                        "MoneyMentor AI is analyzing your question..."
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

                    st.markdown(
                        f"**{agent_name}**"
                    )

                    st.caption(
                        f"Routing method: {routing_method}"
                    )

                    if success:

                        st.markdown(ai_response)

                    else:

                        st.warning(ai_response)

                    st.session_state.multi_agent_messages.append({
                        "role": "assistant",
                        "content": ai_response,
                        "agent": agent_name,
                        "routing_method": routing_method,
                        "success": success
                    })

    # =================================================
    # AVAILABLE AI AGENTS
    # =================================================

    with st.expander(
        "🤖 View Available AI Agents",
        expanded=False
    ):

        a1, a2 = st.columns(2)

        with a1:

            st.markdown("""
- **Supervisor Agent** — Agent selection
- **Spending Analysis Agent** — Income and expenses
- **Budget Planning Agent** — Budget monitoring
- **Savings and Goals Agent** — Financial goals
            """)

        with a2:

            st.markdown("""
- **Emergency Fund Agent** — Emergency savings
- **Subscription and Debt Agent** — Financial commitments
- **Financial Education Agent** — Financial literacy
- **Financial Safety Agent** — Basic safety checks
            """)

    # =================================================
    # FINANCIAL EDUCATION
    # =================================================

    with st.expander(
        "📘 Learn Money Basics",
        expanded=False
    ):

        topics = {

            "What is a budget?":
                "A budget is a plan for using your income. "
                "It helps manage expenses and save money.",

            "What is an emergency fund?":
                "Money saved for unexpected expenses such as "
                "medical bills, urgent repairs or job loss.",

            "What is a subscription trap?":
                "Recurring payments that continue even when "
                "you no longer use the service.",

            "What is a debt trap?":
                "A situation where borrowing and repayment "
                "costs become difficult to manage.",

            "What is the difference between needs and wants?":
                "Needs are essential expenses. Wants are "
                "optional purchases for comfort or entertainment.",

            "Why should you track expenses?":
                "Expense tracking helps identify unnecessary "
                "spending and improve financial decisions."
        }

        selected_topic = st.selectbox(
            "Select a financial topic",
            list(topics.keys()),
            key="money_basics_topic"
        )

        st.info(topics[selected_topic])

    st.caption(
        "MoneyMentor provides educational financial guidance "
        "and does not replace professional financial advice."
    )

st.markdown(
    '<div class="moneymentor-footer">'
    'MoneyMentor | Educational financial wellbeing support.'
    '</div>',
    unsafe_allow_html=True
)
