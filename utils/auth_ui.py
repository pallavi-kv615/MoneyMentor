
import streamlit as st

from database.auth_manager import (
    register_user,
    login_user
)


# =====================================================
# AUTHENTICATION STATUS
# =====================================================

def is_authenticated():

    user = st.session_state.get("authenticated_user")

    return isinstance(user, dict) and bool(user.get("id"))


# =====================================================
# LOGIN AND REGISTRATION PAGE
# =====================================================

def show_auth_page():

    st.markdown("""
        <div style="text-align: center; padding: 25px;">
            <h1 style="color: #16a34a;">
                💰 MoneyMentor
            </h1>
            <h3>Your Personal Financial Wellbeing Coach</h3>
            <p>
                Understand your money. Plan your future.
            </p>
        </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 2, 1])

    with center:

        login_tab, register_tab = st.tabs([
            "🔐 Login",
            "📝 Create Account"
        ])

        # =============================================
        # LOGIN
        # =============================================

        with login_tab:

            st.subheader("Welcome Back")

            st.write(
                "Log in to manage your personal finances."
            )

            with st.form("login_form"):

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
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

        # =============================================
        # REGISTRATION
        # =============================================

        with register_tab:

            st.subheader("Create Your Account")

            st.write(
                "Start your financial wellbeing journey."
            )

            with st.form("registration_form"):

                full_name = st.text_input(
                    "Full Name",
                    placeholder="Enter your full name"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email address"
                )

                password = st.text_input(
                    "Create Password",
                    type="password",
                    placeholder="Minimum 8 characters"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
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
                                "Open the Login tab to access your account."
                            )

                        else:

                            st.error(message)

        st.divider()

        st.caption(
            "🔒 Your financial records are linked "
            "to your individual account."
        )

        st.caption(
            "MoneyMentor provides financial education "
            "and budgeting support."
        )


# =====================================================
# SIDEBAR USER PROFILE
# =====================================================

def show_user_profile():

    user = st.session_state.get("authenticated_user")

    if not user:
        return

    with st.sidebar:

        st.divider()

        st.markdown("### 👤 My Account")

        st.write(user["full_name"])

        st.caption(user["email"])

        if st.button(
            "🚪 Logout",
            use_container_width=True,
            key="moneymentor_logout"
        ):

            st.session_state.clear()

            st.rerun()
