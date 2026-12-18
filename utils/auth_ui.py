import streamlit as st

from database.auth_manager import (
    register_user,
    login_user
)


# AUTHENTICATION STATUS

def is_authenticated():

    user = st.session_state.get("authenticated_user")

    return isinstance(user, dict) and bool(user.get("id"))


# LOGIN AND REGISTRATION PAGE

def show_auth_page():

    st.markdown("""
    <style>

    .stApp {
        background: #EFF4FF !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 650px !important;
        padding-top: 2rem !important;
        padding-bottom: 0.5rem !important;
    }

    [data-testid="stVerticalBlock"] {
        gap: 0.6rem;
    }

    .auth-header {
        text-align: center;
        margin: 0;
        padding: 0;
    }

    .auth-header h1 {
        color: #2563EB !important;
        font-size: 36px !important;
        font-weight: 800;
        margin: 0 !important;
        padding: 0 !important;
    }

    .auth-header h3 {
        color: #173C83 !important;
        font-size: 17px !important;
        margin: 5px 0 !important;
        padding: 0 !important;
    }

    .auth-header p {
        color: #64748B !important;
        font-size: 13px;
        margin: 4px 0 12px 0;
    }

    [data-testid="stForm"] {
        background: #FFFFFF !important;
        border: 1px solid #D6E2FA !important;
        border-radius: 16px !important;
        padding: 18px !important;
        box-shadow: 0 5px 20px rgba(37, 99, 235, 0.08);
    }

    [data-testid="stForm"] label,
    [data-testid="stForm"] label p {
        color: #173C83 !important;
        font-weight: 600 !important;
        font-size: 13px !important;
    }

    [data-testid="stTextInput"] input {
        background: #F8FAFC !important;
        color: #172554 !important;
        font-size: 14px !important;
        -webkit-text-fill-color: #172554 !important;
    }

    [data-testid="stTextInput"] input::placeholder {
        color: #64748B !important;
        -webkit-text-fill-color: #64748B !important;
    }

    [data-baseweb="input"],
    [data-baseweb="base-input"] {
        background: #F8FAFC !important;
        border-color: #CBD5E1 !important;
        border-radius: 8px !important;
    }

    [data-testid="stTextInput"] button {
        background: #F8FAFC !important;
        color: #173C83 !important;
    }

    [data-testid="stFormSubmitButton"] button {
        background: #2563EB !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        min-height: 40px !important;
    }

    [data-testid="stFormSubmitButton"] button p {
        color: white !important;
    }

    [data-testid="stFormSubmitButton"] button:hover {
        background: #1D4ED8 !important;
    }

    [data-baseweb="tab-list"] {
        gap: 10px;
    }

    [data-baseweb="tab"] {
        color: #64748B !important;
    }

    [data-baseweb="tab"] p {
        color: #475569 !important;
        font-weight: 600 !important;
    }

    [role="tab"] {
        color: #475569 !important;
    }

    [role="tab"][aria-selected="true"],
    [role="tab"][aria-selected="true"] * {
        color: #2563EB !important;
    }

    [data-baseweb="tab-highlight"] {
        background-color: #2563EB !important;
    }

    .auth-footer {
        text-align: center;
        color: #64748B;
        font-size: 11px;
        line-height: 1.5;
        padding-top: 8px;
    }

    @media (max-width: 768px) {

        .block-container {
            padding-top: 2rem !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }

        .auth-header h1 {
            font-size: 28px !important;
        }
    }
    [data-testid="stMainBlockContainer"],
[data-testid="stMain"] .block-container,
section.main .block-container {
    max-width: 600px !important;
    width: 100% !important;
    margin: 0 auto !important;
    padding-top: 2rem !important;
}

[data-testid="stTabs"] {
    max-width: 520px !important;
    width: 100% !important;
    margin: 0 auto !important;
}

[data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    background: #2563EB !important;
}


       </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="auth-header">'
        '<h1>💰 MoneyMentor</h1>'
        '<h3>Your Personal Financial Wellbeing Coach</h3>'
        '<p>Understand your money. Plan your future.</p>'
        '</div>',
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 10, 1])
    with center:

        if "auth_mode" not in st.session_state:
            st.session_state["auth_mode"] = "login"

        # LOGIN

        if st.session_state["auth_mode"] == "login":

            st.markdown("""
            <h3 style="color:#173C83;
                       font-size:22px;
                       margin:0;
                       padding:0;">
                Welcome Back
            </h3>
            <p style="color:#64748B;
                      font-size:13px;
                      margin:4px 0;">
                Log in to manage your personal finances.
            </p>
            """, unsafe_allow_html=True)

            with st.form("login_form"):

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email",
                    key="login_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="login_password"
                )

                login_button = st.form_submit_button(
                    "Login",
                    use_container_width=True,
                    type="primary"
                )

                if login_button:

                    if not email.strip() or not password:

                        st.warning(
                            "Please enter your email and password."
                        )

                    else:

                        user = login_user(email, password)

                        if user:

                            st.session_state.clear()

                            st.session_state[
                                "authenticated_user"
                            ] = user

                            st.rerun()

                        else:

                            st.error(
                                "Invalid email or password."
                            )
            if st.button(
                "Don't have an account? Create Account",
                key="go_to_register",
                type="secondary",
                width="stretch"
            ):
                st.session_state["auth_mode"] = "register"
                st.rerun()


        # REGISTRATION

        else:

            st.markdown("""
            <h3 style="color:#173C83;
                       font-size:22px;
                       margin:0;
                       padding:0;">
                Create Your Account
            </h3>
            <p style="color:#64748B;
                      font-size:13px;
                      margin:4px 0;">
                Start your financial wellbeing journey.
            </p>
            """, unsafe_allow_html=True)

            with st.form("registration_form"):

                full_name = st.text_input(
                    "Full Name",
                    placeholder="Enter your full name",
                    key="register_name"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email address",
                    key="register_email"
                )

                col1, col2 = st.columns(2)

                with col1:

                    password = st.text_input(
                        "Create Password",
                        type="password",
                        placeholder="Min. 8 characters",
                        key="register_password"
                    )

                with col2:

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Repeat password",
                        key="register_confirm"
                    )

                register_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True,
                    type="primary"
                )

                if register_button:

                    if not all([
                        full_name.strip(),
                        email.strip(),
                        password,
                        confirm_password
                    ]):

                        st.warning(
                            "Please complete all fields."
                        )

                    elif password != confirm_password:

                        st.error(
                            "Passwords do not match."
                        )

                    else:

                        success, message = register_user(
                            full_name,
                            email,
                            password
                        )

                        if success:

                            st.success(message)

                            st.info(
                                "Click Login below to access your account."
                            )

                        else:

                            st.error(message)
            if st.button(
                "Already have an account? Login",
                key="go_to_login",
                type="tertiary",
                width="stretch"
            ):
                st.session_state["auth_mode"] = "login"
                st.rerun()

        st.markdown("""
        <div class="auth-footer">
            🔒 Your financial records are linked to your individual account.
            <br>
            MoneyMentor provides financial education and budgeting support.
        </div>
        """, unsafe_allow_html=True)


# SIDEBAR USER PROFILE


def show_user_profile():

    from html import escape

    user = st.session_state.get("authenticated_user")

    if not user:
        return

    full_name = escape(
        str(user.get("full_name", "User"))
    )

    email = escape(
        str(user.get("email", ""))
    )

    with st.sidebar:

        st.divider()

        st.markdown(
            '<div class="mm-account">'
            '<div class="mm-account-label">MY ACCOUNT</div>'
            f'<div class="mm-account-name">👤 {full_name}</div>'
            f'<div class="mm-account-email">{email}</div>'
            '</div>',
            unsafe_allow_html=True
        )

        if st.button(
            "🚪 Logout",
            width="stretch",
            key="moneymentor_logout"
        ):

            st.session_state.clear()
            st.rerun()
