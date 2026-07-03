from pathlib import Path
import streamlit as st

from pathlib import Path
import streamlit as st


def load_css():
    css = ""

    for file in [
        "styles/global.css",
        "styles/navbar.css",
        "styles/home.css"   # ✅ added home css
    ]:
        css += Path(file).read_text()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )


def show_home():
    load_css()
    logo_path = Path("assets") / "hero.png"


    # ---------------------------------
    # HERO SECTION
    # ---------------------------------
    st.markdown(
    """
    <div class="hero">
        <h1 class="hero-title">🚀 Self Study Tracker</h1>
        <h6 class="hero-subtitle">
            Track your learning progress, analyze study habits, and achieve your academic goals with smart AI-powered insights.
        </h6>
        
    </div>
    """,
    unsafe_allow_html=True
    )
    st.divider()

    # ✅ IMAGE (separate but properly placed)

    st.image(str(logo_path))

        
    st.divider()

    # ---------------------------------
    # FEATURE CARDS
    # ---------------------------------
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="card">
            <h3>📚 Smart Tracking</h3>
            <p>Track your study sessions and progress in real time.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="card">
            <h3>📈 Analytics Dashboard</h3>
            <p>Visualize your performance with graphs and insights.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="card">
            <h3>🎯 Goal System</h3>
            <p>Set targets and track your academic achievements easily.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ---------------------------------
    # STATS SECTION
    # ---------------------------------
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📘 Subjects", "12+")

    with col2:
        st.metric("⏱ Study Hours", "250+")

    with col3:
        st.metric("📊 Accuracy", "87%")

    with col4:
        st.metric("🏆 Goals Completed", "45+")

    st.divider()

    # ---------------------------------
    # CALL TO ACTION
    # ---------------------------------
    st.markdown("""
    <div class="cta">
        <h2>Start improving your study habits today</h2>
        <p>Join your dashboard and track progress like a pro.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        if st.button("🚀 Go to Dashboard", use_container_width=True):
            st.session_state.page = "dashboard"
            st.rerun()