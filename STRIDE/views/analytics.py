from pathlib import Path
from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st

from database.schedule_db import (
    get_schedule,
    get_subjects,
    get_progress,
    get_activity,
)


SESSION_HOURS = 2

SESSION_LABELS = {
    "session1": "09:00 AM – 11:00 AM",
    "session2": "11:15 AM – 01:15 PM",
    "session3": "02:00 PM – 04:00 PM",
    "session4": "04:15 PM – 06:15 PM",
    "session5": "06:15 PM – 08:15 PM",
}


def load_css():
    css = ""

    for file in [
        "styles/global.css",
        "styles/navbar.css",
        "styles/analytics.css",
    ]:
        path = Path(file)
        if path.exists():
            css += path.read_text()
        else:
            # Don't crash the whole page if a stylesheet is missing —
            # just skip it and keep going.
            st.warning(f"⚠️ Missing stylesheet: {file}")

    if css:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# =====================================================
# Streak Calculation
# =====================================================
# Continuous-days streak: walking the activity dates in order, a gap of
# more than 1 day breaks the streak and counting starts again from that
# day. The "current" streak only counts if the most recent active day
# was today or yesterday — otherwise the streak is currently 0 (broken),
# even though a longest/best streak may still exist historically.

def calculate_streaks(activity_dict):

    active_dates = sorted(
        datetime.strptime(day, "%Y-%m-%d").date()
        for day, sessions in activity_dict.items()
        if sessions and sessions > 0
    )

    if not active_dates:
        return 0, 0

    running_streak = 1
    best_streak = 1

    for i in range(1, len(active_dates)):

        gap = (active_dates[i] - active_dates[i - 1]).days

        if gap == 1:
            running_streak += 1
        else:
            # streak broke — start again from this day
            running_streak = 1

        best_streak = max(best_streak, running_streak)

    last_active = active_dates[-1]
    days_since_last_active = (date.today() - last_active).days

    current_streak = running_streak if days_since_last_active <= 1 else 0

    return current_streak, best_streak


# =====================================================
# Subject Time Spent
# =====================================================

def calculate_subject_hours(schedule_df, progress, session_cols, subjects_list):

    subject_hours = {subject: 0 for subject in subjects_list}

    for i in range(len(schedule_df)):

        for j, session in enumerate(session_cols):

            completed = progress.get(f"{i}-{j}", False)

            if not completed:
                continue

            subject = schedule_df.iloc[i][session]

            if pd.isna(subject) or str(subject).strip() == "":
                continue

            subject = str(subject)

            if subject in subject_hours:
                subject_hours[subject] += SESSION_HOURS

    return subject_hours


# =====================================================
# Effective Time-Of-Day Insight
# =====================================================

def calculate_best_session(schedule_df, progress, session_cols):

    time_freq = {session: 0 for session in session_cols}

    for i in range(len(schedule_df)):

        for j, session in enumerate(session_cols):

            if progress.get(f"{i}-{j}", False):
                time_freq[session] += 1

    if not time_freq or max(time_freq.values(), default=0) == 0:
        return None, time_freq

    best_session = max(time_freq, key=time_freq.get)

    return best_session, time_freq


def show_analytics(username=None):

    load_css()

    logged_in = bool(username)

    # ---------------------------------
    # HERO SECTION
    # ---------------------------------
    st.markdown(
        """
        <div class="analytics-hero">
            <h1 class="glow-text">📊 Learning Analytics Dashboard</h1>
            <p class="fade-in">
                Visualize your study patterns, productivity trends, and performance insights in real time.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    logo_path = Path("assets") / "analytics.png"

    if logo_path.exists():
        st.image(str(logo_path), use_container_width=True)
        st.divider()

    # ---------------------------------
    # LOGGED-OUT STATE
    # ---------------------------------
    if not logged_in:
        st.info(
            "🔑 Log in to see your study streak, time spent per subject, "
            "and AI-powered insights into when you study best. "
            "This data is saved to your account and loads automatically "
            "once you're logged in."
        )
        return

    # ======================================================
    # From here on, the user is logged in — everything below
    # is computed from real data.
    # ======================================================

    schedule_df = get_schedule(username)
    subject_df = get_subjects(username)
    progress = get_progress(username)
    activity_df = get_activity(username)

    if subject_df.empty or schedule_df.empty:
        st.warning("No study data yet. Add subjects and a schedule from the Dashboard to see analytics here.")
        return

    subject_df.columns = subject_df.columns.str.strip()

    if "Subject" not in subject_df.columns:
        st.error(f"Subject column missing.\nColumns: {list(subject_df.columns)}")
        return

    subject_df = subject_df.set_index("Subject")
    subjects_list = subject_df.index.tolist()

    session_cols = [col for col in schedule_df.columns if col != "Day"]

    # ---------------------------------
    # Build activity lookup for streaks
    # ---------------------------------
    activity_dict = {}

    for _, row in activity_df.iterrows():
        activity_dict[row["activity_date"]] = row["completed_sessions"]

    current_streak, best_streak = calculate_streaks(activity_dict)

    # =====================================================
    # STREAK SECTION
    # =====================================================

    st.subheader("🔥 Study Activity Streak")

    s1, s2 = st.columns(2)

    with s1:
        st.metric("🔥 Current Streak", f"{current_streak} Day{'s' if current_streak != 1 else ''}")

    with s2:
        st.metric("🏆 Best Streak", f"{best_streak} Day{'s' if best_streak != 1 else ''}")

    if current_streak == 0:
        st.caption("No active streak right now — complete a session today to start a new one.")
    else:
        st.caption("Keep it going! Complete at least one session today to extend your streak.")

    st.divider()

    # =====================================================
    # SUBJECT TIME TABLE
    # =====================================================

    st.subheader("📚 Time Spent Per Subject")

    subject_hours = calculate_subject_hours(schedule_df, progress, session_cols, subjects_list)

    subject_table = pd.DataFrame(
        [
            {"Subject": subject, "Hours Spent": hours}
            for subject, hours in subject_hours.items()
        ]
    ).sort_values("Hours Spent", ascending=False).reset_index(drop=True)

    if subject_table.empty or subject_table["Hours Spent"].sum() == 0:
        st.info("No completed sessions yet. Once you check off sessions on the Dashboard, this table will fill in.")
    else:
        st.dataframe(
            subject_table,
            hide_index=True,
            use_container_width=True,
        )

        top_subject = subject_table.iloc[0]
        st.caption(
            f"📌 You've spent the most time on **{top_subject['Subject']}** "
            f"({top_subject['Hours Spent']} hours)."
        )

    st.divider()

    # =====================================================
    # AI INSIGHT — MOST EFFECTIVE STUDY TIME
    # =====================================================

    st.subheader("🧠 AI Insight — Your Most Effective Time")

    best_session, time_freq = calculate_best_session(schedule_df, progress, session_cols)

    if best_session is None:
        st.info("Not enough completed sessions yet to work out your most effective study time.")
    else:
        best_label = SESSION_LABELS.get(best_session, best_session)
        best_count = time_freq[best_session]

        st.markdown(
            f"""
            <div class="insight-box slide-in">
                <h2>🧠 AI Insight</h2>
                <p>
                    Based on your completed sessions, you're most consistent during
                    <b>{best_label}</b> — completed <b>{best_count}</b> time(s) so far.
                    Try scheduling your most difficult topics during this window
                    for better focus and retention.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # ---------------------------------
    # BACK BUTTON
    # ---------------------------------
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        if st.button("⬅ Back to Home", use_container_width=True):
            st.session_state.page = "home"
            st.rerun()
