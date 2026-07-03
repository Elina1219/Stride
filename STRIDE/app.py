import streamlit as st
import extra_streamlit_components as stx
import secrets


from database.auth_db import (
    init_db,
    verify_login,
    user_exists,
    register_user,
    save_remember_token,
    get_user_by_token,
    clear_remember_token,
)

from database.journal_db import init_journal_db

from database.schedule_db import (
    init_schedule_db,
    initialize_user,
)

from database.goals_db import init_goals_db

from components.header import show_header
from views.home import show_home
from views.dashboard import show_dashboard
from views.analytics import show_analytics
from views.goals import show_goals
from datetime import datetime, timedelta


# ==================================================
# Initialize Databases
# ==================================================

init_db()
init_journal_db()
init_schedule_db()
init_goals_db()

# ==================================================
# Streamlit Configuration
# ==================================================

st.set_page_config(
    page_title="STRIDE",
    page_icon="📚",
    layout="wide",
)

# ==================================================
# Navigation
# ==================================================

if "page" not in st.session_state:
    st.session_state.page = "home"

page = st.session_state.page


# ==================================================
# Cookie Manager
# ==================================================

# A fixed key stops the component from being treated as a brand-new
# instance on every rerun, which is part of what causes it to get stuck
# mid-round-trip (blank page) when a rerun fires right after a
# get/set/delete call.
cookie_manager = stx.CookieManager(key="stride_cookie_manager")

# ==================================================
# Restore Login
# ==================================================

if "authentication_status" not in st.session_state:

    # get() returns None both while the component is still loading AND
    # when the cookie genuinely doesn't exist — those two cases are
    # indistinguishable, which is what caused new browsers (no cookie
    # ever set) to get stuck at st.stop() forever with a blank page.
    # get_all() lets us tell them apart: it returns None while loading,
    # but an actual dict (even {} if empty) once the component is ready.
    cookies = cookie_manager.get_all()

    if not cookies:
        st.stop()

    token = cookies.get("remember_token")
    token = cookies.get("remember_token")

    if token:
        user = get_user_by_token(token)
    else:
        user = None

    if user:
        st.session_state.authentication_status = True
        st.session_state.username = user["username"]
        st.session_state.name = user["name"]
    else:
        st.session_state.authentication_status = False

# ==================================================
# Header
# ==================================================

show_header(cookie_manager)

# ==================================================
# HOME (Public)
# ==================================================

if page == "home":
    st.title("Home")
    show_home()

# ==================================================
# Analytics (Public)
# ==================================================

elif page == "analytics":

    st.title("📈 Analytics")

    current_username = None
    if st.session_state.get("authentication_status"):
        current_username = st.session_state.get("username")

    show_analytics(username=current_username)
# ==================================================
# Goals (Public — but only logged-in users get persisted goals)
# ==================================================

elif page == "goals":

    st.title("🎯 Goal Setting")

    current_username = None
    if st.session_state.get("authentication_status"):
        current_username = st.session_state.get("username")

    show_goals(username=current_username)

# ==================================================
# LOGIN PAGE
# ==================================================

elif page == "login":

    # If already logged in
    if st.session_state.get("authentication_status", False):
        st.session_state.page = "dashboard"
        st.rerun()

    st.title("🔑 Login")

    st.text_input("Username", key="login_username")
    st.text_input("Password", type="password", key="login_password")

    username = st.session_state.get("login_username", "")
    password = st.session_state.get("login_password", "")

    login = st.button(
        "Login",
        use_container_width=True,
    )

    if login:

        if not username or not password:
            st.warning("Please enter both username and password.")

        else:

            user = verify_login(
                username,
                password,
            )

            if user:

                # Generate secure remember token
                token = secrets.token_hex(32)

                save_remember_token(
                    username,
                    token,
                )

                # Set session state BEFORE writing the cookie, so that
                # whenever the next rerun happens (see below), the app
                # is already in the "logged in, go to dashboard" state.
                st.session_state.authentication_status = True
                st.session_state.username = username
                st.session_state.name = user["name"]
                st.session_state.page = "dashboard"

                cookie_manager.set(
                    "remember_token",
                    token,
                    expires_at=datetime.now() + timedelta(days=30),
                    key="set_remember_token",
                )

                # cookie_manager.set() is async: it needs a round-trip to
                # the browser before the cookie is actually written. If we
                # force st.rerun() here, that rerun can fire before the
                # browser confirms the write, so the cookie never lands —
                # everything still *looks* fine because
                # authentication_status is already True in this session's
                # memory, but a fresh session on reload finds no cookie
                # and is logged out.
                #
                # Instead of forcing our own rerun, we stop and let the
                # cookie component trigger its own rerun once the browser
                # confirms the write (the same mechanism the "Restore
                # Login" block above relies on for get_all()). Session
                # state above is already set, so that automatic rerun
                # lands straight on the dashboard — but only after the
                # cookie has genuinely been saved.
                st.stop()

            else:

                st.error(
                    "Incorrect username or password."
                )

    # ==================================================
    # Register
    # ==================================================

    with st.expander("📥 New User? Register Here"):

        with st.form("register_form"):

            full_name = st.text_input("Full Name")
            reg_username = st.text_input("Username")
            email = st.text_input("Email")
            reg_password = st.text_input(
                "Password",
                type="password",
            )

            submit = st.form_submit_button(
                "Register",
            )

            if submit:

                if not all([
                    full_name,
                    reg_username,
                    email,
                    reg_password,
                ]):

                    st.warning(
                        "Please fill in all fields."
                    )

                elif user_exists(reg_username):

                    st.warning(
                        "Username already exists."
                    )

                else:

                    register_user(
                        username=reg_username,
                        name=full_name,
                        email=email,
                        password=reg_password,
                    )

                    st.success(
                        "User registered successfully."
                    )

                    st.balloons()

                    st.rerun()


# ==================================================
# Dashboard (Protected)
# ==================================================

elif page == "dashboard":

    if not st.session_state.get("authentication_status"):
        st.session_state.page = "login"
        st.rerun()

    username = st.session_state.get("username")

    if not username:
        st.session_state.page = "login"
        st.rerun()

    initialize_user(username)
    show_dashboard(username=username)


else:
    st.session_state.page = "home"
    st.rerun()
