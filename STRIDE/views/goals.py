from pathlib import Path
import streamlit as st
import random

from database.goals_db import (
    get_goals,
    add_goal,
    update_goal,
    update_goal_progress,
    delete_goal,
)


def load_css():
    css = ""

    for file in [
        "styles/global.css",
        "styles/navbar.css",
        "styles/goals.css",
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


def show_goals(username=None):

    load_css()

    logged_in = bool(username)

    # --------------------------------------------------
    # Banner
    # --------------------------------------------------

    banner = Path("assets") / "goals.png"

    if banner.exists():
        st.image(str(banner), use_container_width=True)
    else:
        st.info("🖼️ Banner image not found at assets/goals.png")

    st.divider()

    # --------------------------------------------------
    # Statistics
    # --------------------------------------------------

    st.subheader("📊 Goal Overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(label="🎯 Active Goals", value="12", delta="+2")

    with c2:
        st.metric(label="🔥 Study Streak", value="18 Days", delta="+1")

    with c3:
        st.metric(label="🏆 Completed", value="45", delta="+5")

    with c4:
        st.metric(label="⭐ Success Rate", value="92%", delta="+3%")

    st.divider()

    # --------------------------------------------------
    # Today's Progress
    # --------------------------------------------------

    left, right = st.columns([2, 1])

    with left:
        st.subheader("📅 Today's Goal Progress")
        st.progress(68)
        st.caption("68% of today's tasks completed.")

    with right:
        st.metric("Remaining Goals", "3")
        st.metric("Completed Today", "6")

    st.divider()

    # --------------------------------------------------
    # DAILY MOTIVATION
    # --------------------------------------------------

    st.subheader("💡 Daily Motivation")

    left, right = st.columns([2.2, 1])

    with left:
        with st.container(border=True):
            st.markdown("## 🌟 Today's Inspiration")
            st.write(
                """
                Success is built one study session at a time.

                Every chapter you finish, every exercise you solve,
                and every hour you invest moves you closer to
                your academic goals.

                Stay consistent.
                Trust yourself.
                Never stop learning.
                """
            )
            st.info(
                "🎯 Tip: Focus on one important task before checking social media."
            )

    with right:
        with st.container(border=True):
            st.metric("🔥 Current Streak", "18 Days")
            st.progress(0.82)
            st.caption("82% Weekly Consistency")

    st.divider()

    # --------------------------------------------------
    # AI STUDY COACH
    # --------------------------------------------------

    st.subheader("🤖 AI Study Coach")

    coach1, coach2 = st.columns(2)

    with coach1:
        with st.container(border=True):
            st.write("### 📈 Productivity")
            st.success(
                """
            Your productivity is improving.

            Keep studying during your most productive hours
            (7 PM - 10 PM).
                """
            )

    with coach2:
        with st.container(border=True):
            st.write("### 🧠 Recommendation")
            st.warning(
                """
                Try studying Mathematics before Programming.

                Your recent study history suggests better
                concentration during mathematical problem solving.
                """
            )

    st.divider()

    # ======================================================
    # If not logged in, goals can't be saved anywhere — say so
    # up front instead of quietly using a throwaway session list.
    # ======================================================

    if not logged_in:
        st.subheader("🎯 My Goals")
        st.info(
            "🔑 Log in to create goals and have them saved to your account. "
            "Once logged in, your goals will load automatically every time "
            "you visit this page."
        )
        st.divider()
        return

    # From here on, the user is logged in — everything is backed by SQLite.

    # ======================================================
    # CREATE NEW GOAL
    # ======================================================

    st.subheader("🎯 Create New Goal")

    with st.form("goal_form", clear_on_submit=True):

        goal_name = st.text_input(
            "Goal Name",
            placeholder="Example: Complete Machine Learning Chapter 5"
        )

        col1, col2 = st.columns(2)

        with col1:
            deadline = st.date_input("📅 Deadline")

        with col2:
            priority = st.selectbox("🚦 Priority", ["High", "Medium", "Low"])

        submitted = st.form_submit_button(
            "➕ Add Goal",
            use_container_width=True
        )

        if submitted:
            if goal_name.strip():
                add_goal(username, goal_name.strip(), deadline, priority)
                st.success("Goal added successfully!")
                st.rerun()
            else:
                st.warning("Please enter a goal name.")

    st.divider()

    # =====================================================
    # MY GOALS  (loaded fresh from the DB every run)
    # =====================================================

    st.subheader("🎯 My Goals")

    goals = get_goals(username)

    if len(goals) == 0:

        st.info("No goals available. Create your first goal above.")

    else:

        cols = st.columns(2)
        goal_to_delete = None

        for i, goal in enumerate(goals):

            goal_id = goal["id"]
            editing_key = f"editing_goal_{goal_id}"

            with cols[i % 2]:

                with st.container(border=True):

                    # --------------------------
                    # Edit mode
                    # --------------------------
                    if st.session_state.get(editing_key):

                        with st.form(f"edit_form_{goal_id}"):

                            new_name = st.text_input(
                                "Goal Name", value=goal["name"]
                            )
                            new_deadline = st.date_input(
                                "📅 Deadline",
                                value=goal["deadline"] or None,
                            )
                            new_priority = st.selectbox(
                                "🚦 Priority",
                                ["High", "Medium", "Low"],
                                index=["High", "Medium", "Low"].index(
                                    goal["priority"]
                                ),
                            )

                            save_col, cancel_col = st.columns(2)

                            with save_col:
                                save_clicked = st.form_submit_button(
                                    "💾 Save", use_container_width=True
                                )

                            with cancel_col:
                                cancel_clicked = st.form_submit_button(
                                    "✖ Cancel", use_container_width=True
                                )

                            if save_clicked:
                                if new_name.strip():
                                    update_goal(
                                        goal_id,
                                        new_name.strip(),
                                        new_deadline,
                                        new_priority,
                                    )
                                    st.session_state[editing_key] = False
                                    st.rerun()
                                else:
                                    st.warning("Please enter a goal name.")

                            if cancel_clicked:
                                st.session_state[editing_key] = False
                                st.rerun()

                        continue

                    # --------------------------
                    # Priority Badge
                    # --------------------------

                    if goal["priority"] == "High":
                        st.error("🔴 High Priority")

                    elif goal["priority"] == "Medium":
                        st.warning("🟡 Medium Priority")

                    else:
                        st.success("🟢 Low Priority")

                    st.write(f"## 🎯 {goal['name']}")

                    st.caption(f"📅 Deadline : {goal['deadline']}")

                    progress = st.slider(
                        "Completion",
                        0,
                        100,
                        goal["progress"],
                        key=f"goal_progress_{goal_id}"
                    )

                    if progress != goal["progress"]:
                        update_goal_progress(goal_id, progress)

                    st.progress(progress / 100)

                    if progress == 100:
                        st.success("🏆 Goal Completed!")
                        st.balloons()

                    elif progress >= 80:
                        st.info("🔥 Almost there!")

                    elif progress >= 50:
                        st.info("💪 Keep Going!")

                    else:
                        st.caption("🚀 Just getting started")

                    col1, col2 = st.columns(2)

                    with col1:
                        if st.button(
                            "✏ Edit",
                            key=f"edit{goal_id}",
                            use_container_width=True
                        ):
                            st.session_state[editing_key] = True
                            st.rerun()

                    with col2:
                        if st.button(
                            "🗑 Delete",
                            key=f"delete{goal_id}",
                            use_container_width=True
                        ):
                            # Don't mutate anything mid-loop — just
                            # remember which id to remove and do it
                            # once the loop is done.
                            goal_to_delete = goal_id

        # Safe to remove now that iteration is finished
        if goal_to_delete is not None:
            delete_goal(goal_to_delete)
            st.rerun()

        # Refresh the list after any progress edits made above,
        # so summary/insights below reflect the latest state.
        goals = get_goals(username)

    st.divider()

    # =====================================================
    # GOAL SUMMARY
    # =====================================================

    st.subheader("📈 Goal Summary")

    total = len(goals)

    completed = sum(g["progress"] == 100 for g in goals)

    active = total - completed

    completion = 0
    if total > 0:
        completion = int(completed / total * 100)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("🎯 Total Goals", total)

    with c2:
        st.metric("🏆 Completed", completed)

    with c3:
        st.metric("📊 Completion", f"{completion}%")

    st.divider()

    # ======================================================
    # GOAL INSIGHTS
    # ======================================================

    st.subheader("📈 Goal Insights")

    if total > 0:
        total_progress = sum(g["progress"] for g in goals)
        average_progress = int(total_progress / total)
    else:
        average_progress = 0

    left, right = st.columns(2)

    with left:
        with st.container(border=True):

            st.write("### 🚀 Overall Progress")

            st.progress(average_progress / 100)

            st.metric("Average Progress", f"{average_progress}%")

            if average_progress >= 80:
                st.success("Excellent consistency!")

            elif average_progress >= 50:
                st.info("You're making good progress!")

            else:
                st.warning("Try completing one goal today.")

    with right:
        with st.container(border=True):

            high = sum(g["priority"] == "High" for g in goals)
            medium = sum(g["priority"] == "Medium" for g in goals)
            low = sum(g["priority"] == "Low" for g in goals)

            st.write("### 🎯 Priority Breakdown")

            st.metric("🔴 High", high)
            st.metric("🟡 Medium", medium)
            st.metric("🟢 Low", low)

    st.divider()

    # ======================================================
    # ACHIEVEMENTS
    # ======================================================

    st.subheader("🏅 Achievement Collection")

    a1, a2, a3, a4 = st.columns(4)

    with a1:
        with st.container(border=True):
            st.write("🥇")
            st.write("### First Goal")
            if total >= 1:
                st.success("Unlocked")
            else:
                st.caption("Locked")

    with a2:
        with st.container(border=True):
            st.write("🔥")
            st.write("### Goal Hunter")
            if total >= 5:
                st.success("Unlocked")
            else:
                st.caption("Create 5 Goals")

    with a3:
        with st.container(border=True):
            st.write("🏆")
            st.write("### Champion")
            if completed >= 3:
                st.success("Unlocked")
            else:
                st.caption("Complete 3 Goals")

    with a4:
        with st.container(border=True):
            st.write("⭐")
            st.write("### Master")
            if completed >= 7:
                st.success("Unlocked")
            else:
                st.caption("Complete 7 Goals")

    st.divider()

    # ======================================================
    # WEEKLY CHALLENGE
    # ======================================================

    st.subheader("🎯 Weekly Challenge")

    with st.container(border=True):

        st.info(
            """
Complete **3 study goals** this week to unlock
the **Consistency Badge**.
            """
        )

        challenge = min(completed, 3)

        st.progress(challenge / 3)

        st.write(f"Progress: {challenge}/3")

        st.divider()

        tips = [
            "📚 Study for 50 minutes and take a 10-minute break.",
            "💧 Drink enough water while studying.",
            "🎧 Avoid distractions by turning off notifications.",
            "🧠 Revise before sleeping to improve memory.",
            "📖 Focus on one subject instead of multitasking.",
            "🎯 Finish difficult tasks first.",
            "🔥 Small daily progress beats occasional long study sessions."
        ]

        st.subheader("💡 Study Tip")

        st.success(random.choice(tips))

    st.divider()

    left, center, right = st.columns([1, 2, 1])

    with center:
        st.button("🚀 Stay Consistent Every Day", use_container_width=True)
        st.caption("Every completed goal brings you one step closer to success.")
