import streamlit as st

from database.auth_db import clear_remember_token


def show_header(cookie_manager=None):

    logged_in = st.session_state.get("authentication_status", False)

    logo, home, analytics, goals, dashboard, spacer, account = st.columns(
        [2.4, 1, 1.2, 1, 1, 1.2, 1.3]
    )

    # ---------------------------------
    # Logo
    # ---------------------------------
    with logo:
        st.image("assets/logo1.png", width=120)

    # ---------------------------------
    # Home (public)
    # ---------------------------------
    with home:
        if st.button("🏠 Home", key="nav_home", use_container_width=True):
            st.session_state.page = "home"
            st.rerun()

    # ---------------------------------
    # Analytics (public)
    # ---------------------------------
    with analytics:
        if st.button("📈 Analytics", key="nav_analytics", use_container_width=True):
            st.session_state.page = "analytics"
            st.rerun()

    # ---------------------------------
    # Goals (public)
    # ---------------------------------
    with goals:
        if st.button("🎯 Goals", key="nav_goals", use_container_width=True):
            st.session_state.page = "goals"
            st.rerun()

    # ---------------------------------
    # Dashboard (LOGIN REQUIRED) - LAST ITEM
    # ---------------------------------
    with dashboard:
        if st.button("📅 Dashboard", key="nav_dashboard", use_container_width=True):

            if logged_in:
                st.session_state.page = "dashboard"
            else:
                st.session_state.page = "login"

            st.rerun()

    # ---------------------------------
    # Account (Login / Logout)
    # ---------------------------------
    with account:

        if logged_in:

            if st.button("🚪 Logout", key="header_logout", use_container_width=True):

                username = st.session_state.get("username")

                if username:
                    clear_remember_token(username)

                # Set the destination BEFORE deleting the cookie, so
                # whichever rerun happens next already knows where to go.
                st.session_state.authentication_status = False
                st.session_state.username = None
                st.session_state.name = None
                st.session_state.page = "login"

                if cookie_manager:
                    cookie_manager.delete(
                        "remember_token",
                        key="delete_remember_token",
                    )

                # Same reasoning as the login fix in app.py: don't force
                # st.rerun() right after delete() — stop and let the
                # cookie component's own rerun (once the browser confirms
                # the delete) pick up from here. Session state above is
                # already set to "logged out, go to login", so that
                # automatic rerun lands on the login page with the
                # cookie actually gone.
                st.stop()

        else:

            if st.button("🔑 Login", key="nav_login", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()

    st.divider()
