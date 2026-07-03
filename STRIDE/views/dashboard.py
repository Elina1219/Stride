import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from datetime import date, timedelta


from components.header import show_header
from views.home import show_home

from database.schedule_db import (
    get_schedule,
    get_subjects,
    get_progress,
    save_progress,
    add_subject,
    update_schedule,
    delete_subject,
    update_activity,
    get_activity,
)

from database.journal_db import (
    get_journals,
    add_journal,
    delete_journal
)


def show_dashboard(username):

    # =====================================================
    # Dashboard Header
    # =====================================================

    top_left, top_right = st.columns([7, 0.7])

    with top_left:
        st.title("📚 STRIDE Dashboard")
        st.caption(
            "Track your study progress, journals, analytics and schedule."
        )

    with top_right:

        st.markdown(
            f"""
            <div style="
                text-align:right;
                font-size:18px;
                margin-right:40px;
                margin-top:15px;
            ">
                👋 Welcome,<br>
                <b>{st.session_state.get("name")}</b>
            </div>
            """,
            unsafe_allow_html=True,
        )

        #Testing logout button
        #authenticator.logout(
        #    "🚪 Logout",
        #    location="main",
        #    key="logout_button",
        #)

    st.divider()

    SESSION_HOURS = 2

    SESSION_LABELS = {
    "session1": "9:00 - 11:00",
    "session2": "11:15 - 1:15",
    "session3": "2:00 - 4:00",
    "session4": "4:15 - 6:15",
    "session5": "6:15 - 8:00",
    }

    # =====================================================
    # Load Database
    # =====================================================

    schedule_df = get_schedule(username)
    subject_df = get_subjects(username)

    if subject_df.empty:
        st.warning("No subjects found.")
        return

    subject_df.columns = subject_df.columns.str.strip()

    if "Subject" in subject_df.columns:
        subject_df.set_index("Subject", inplace=True)
    else:
        st.error(f"Subject column missing.\nColumns: {list(subject_df.columns)}")
        st.stop()

    session_cols = [
        col
        for col in schedule_df.columns
        if col != "Day"
    ]

    subjects_list = subject_df.index.tolist()

    # =====================================================
    # Load Progress
    # =====================================================

    progress = get_progress(username)

    if f"checkboxes_{username}" not in st.session_state:

        st.session_state[f"checkboxes_{username}"] = [

            [
                progress.get(f"{i}-{j}", False)
                for j in range(len(session_cols))
            ]

            for i in range(len(schedule_df))

        ]

    # =====================================================
    # Main Layout
    # =====================================================

    left_col, right_col = st.columns([2.3, 1.7])

    # =====================================================
    # LEFT PANEL
    # =====================================================

    with left_col:

        # -----------------------------------------
        # Auto Refresh 5 Minutes Before Session
        # -----------------------------------------

        now = datetime.now()

        session_times = [
            "09:00",
            "11:15",
            "14:00",
            "16:15",
            "18:15"
        ]

        for time_str in session_times:

            session_start = datetime.strptime(
                time_str,
                "%H:%M"
            ).replace(
                year=now.year,
                month=now.month,
                day=now.day
            )

            rerun_trigger = session_start - pd.Timedelta(minutes=5)

            if abs((now - rerun_trigger).total_seconds()) <= 10:
                st.rerun()

        # -----------------------------------------
        # Today's Tasks
        # -----------------------------------------

        st.subheader("📅 What To Do Today")

        START_DATE = datetime(2025, 7, 15)

        current_day_index = max(
            0,
            (datetime.now().date() - START_DATE.date()).days
        )

        st.markdown(
            f"**🕒 Current Time:** `{datetime.now().strftime('%A, %d %B %Y — %I:%M:%S %p')}`"
        )

        # =====================================================
        # Backlog
        # =====================================================

        backlog_tasks = []

        total_days = min(
            current_day_index,
            len(schedule_df)
        )

        for day_index in range(total_days):

            for session_index, session in enumerate(session_cols):

                subject = schedule_df.iloc[day_index][session]

                completed = st.session_state[
                    f"checkboxes_{username}"
                ][day_index][session_index]

                if (
                    subject in subjects_list
                    and not completed
                    and str(subject).strip() != ""
                ):

                    backlog_tasks.append({

                        "Day": schedule_df.iloc[day_index]["Day"],

                        "Session": SESSION_LABELS.get(
                            session.lower(),
                            session
                        ),

                        "Subject": subject

                    })

        st.markdown("### 🔴 Backlog Tasks")

        if backlog_tasks:

            backlog_df = pd.DataFrame(backlog_tasks)

            with st.container(height=220):

                st.dataframe(
                    backlog_df,
                    hide_index=True,
                    use_container_width=True
                )

        else:

            st.success("✅ No backlog tasks.")


    # Todays Task    
    with left_col:
        st.markdown("### 🟡 Tasks Left !")
        st.divider()
        today_index = None

        for i in range(len(schedule_df)):

            completed = all(
                st.session_state[f"checkboxes_{username}"][i]
            )

            if not completed:
                today_index = i
                break

        if today_index is None:

            st.success("🎉 Congratulations! Your study plan has been completed.")

        else:

            today = schedule_df.iloc[today_index]

            st.markdown(f"**📆 {today['Day']}**")

            remaining = []

            for session_index, session in enumerate(session_cols):

                subject = today[session]

                completed = st.session_state[
                    f"checkboxes_{username}"
                ][today_index][session_index]

                if (
                    pd.notna(subject)
                    and str(subject).strip() != ""
                    and not completed
                ):

                    remaining.append((session, subject))

            if remaining:

                st.markdown("### 📚 Remaining Sessions")

                for session_time, subject in remaining:

                    st.markdown(
                        f"- ⏰ **{session_time}** → 📘 **{subject}**"
                    )

            else:

                st.success("🎉 All sessions for this day are completed!")
            
    # =====================================================
    # Middle PANEL
    # =====================================================


    # =====================================================
    # Study Tracker Grid
    # =====================================================

    # =====================================================
    # Study Tracker Grid
    # =====================================================
    with left_col:
        st.header("📅 Study Tracker")

        # Fixed-height scrollable container
        with st.container(height=500, width=800):

            # ---------- Header ----------
            header_cols = st.columns([1] + [1.5] * len(session_cols))

            header_cols[0].markdown("### **Day**")

            for idx, session in enumerate(session_cols):
                header_cols[idx + 1].markdown(
                    f"""
                    <div style="
                        text-align:left;
                        font-weight:bold;
                        padding-left:5px;
                    ">
                        {SESSION_LABELS.get(session.lower(), session)}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown("---")

            # ---------- Grid ----------
            subject_hours = {}

            for i, row in schedule_df.iterrows():

                cols = st.columns([1] + [1.5] * len(session_cols))

                cols[0].markdown(f"**{row['Day']}**")

                for j, session in enumerate(session_cols):

                    subject = row[session]

                    if pd.isna(subject) or str(subject).strip() == "":
                        subject = "➕ Add Subject"
                    else:
                        subject = str(subject)

                    key = f"grid_{i}_{j}"

                    current_value = st.session_state[f"checkboxes_{username}"][i][j]

                    with cols[j + 1]:

                        new_value = st.checkbox(
                            subject,
                            value=current_value,
                            key=key,
                        )

                        st.session_state[f"checkboxes_{username}"][i][j] = new_value

                        if (
                            new_value
                            and subject != "➕ Add Subject"
                            and subject in subjects_list
                        ):
                            subject_hours[subject] = (
                                subject_hours.get(subject, 0)
                                + SESSION_HOURS
                            )

        # ---------- Close Scrollable Container ----------
        st.markdown(
            "</div>",
            unsafe_allow_html=True,
        )

    # =====================================================
    # Save Progress
    # =====================================================

    for i in range(len(schedule_df)):

        for j in range(len(session_cols)):

            save_progress(
                username,
                i,
                j,
                st.session_state[f"checkboxes_{username}"][i][j],
            )
    # Update today's GitHub heatmap activity
    update_activity(username)

    with left_col:
        st.subheader("➕ Add Custom Subject")

        with st.form("add_custom_subject"):

            subject = st.text_input(
                "📘 Subject Name",
                placeholder="Example: Operating Systems",
            )

            original_hours = st.number_input(
                "🎥 Original Video Hours",
                min_value=1.0,
                value=20.0,
                step=1.0,
            )

            selected_day = st.selectbox(
                "📅 Select Day",
                [f"Day {i}" for i in range(1, 32)],
            )

            selected_session = st.selectbox(
                "⏰ Select Session",
                session_cols,
                format_func=lambda s: SESSION_LABELS.get(s.lower(), s),
            )

            submitted = st.form_submit_button("➕ Add Subject")

        if submitted:

            subject = subject.strip()

            if subject == "":

                st.error("Please enter a subject name.")

            else:

                # Load existing subjects
                existing_subjects = get_subjects(username)

                if subject.lower() in existing_subjects["Subject"].str.lower().values:

                    st.warning("⚠️ This subject already exists.")

                else:

                    add_subject(
                        username,
                        subject,
                        original_hours,
                        round(original_hours * 0.7, 1),
                    )

                    update_schedule(
                        username,
                        selected_day,
                        selected_session,
                        subject,
                    )

                    st.success("✅ Subject added successfully!")

                    st.rerun()


    # =====================================================
    # Progress Calculation
    # =====================================================

    progress_data = []

    for subject, row in subject_df.iterrows():

        effective_total = row["Effective Study Hours (2x + Notes)"]

        original_total = row["Original Video Hours"]

        done_eff = subject_hours.get(subject, 0)

        done_eff = min(done_eff, effective_total)

        percent = (

            round(

                (done_eff / effective_total) * 100,

                2

            )

            if effective_total > 0

            else 0

        )

        done_original = (

            round(

                (done_eff / effective_total)

                * original_total,

                1

            )

            if effective_total > 0

            else 0

        )

        progress_data.append(

            {

                "Subject": subject,

                "Done Hours": done_original,

                "Total Hours": original_total,

                "Percent Complete": f"{percent}%"

            }

        )

    # =====================================================
    # RIGHT PANEL
    # =====================================================

    with right_col:

        st.header("📊 Analysis & Insights")

        progress_df = pd.DataFrame(progress_data)

        c1, c2, c3, c4, c5 = st.columns([3,3,3,3,3])

        c1.write("**Subject**")

        c2.write("**Done**")

        c3.write("**Total**")

        c4.write("**Progress**")

        c5.write("**Action**")

        st.divider()

        for _, row in progress_df.iterrows():

            c1, c2, c3, c4, c5 = st.columns([3,3,3,3,3])

            c1.write(row["Subject"])

            c2.write(row["Done Hours"])

            c3.write(row["Total Hours"])

            c4.write(row["Percent Complete"])

            with c5:

                if st.button(

                    "🗑️",

                    key=f"delete_{row['Subject']}"

                ):

                    delete_subject(

                        username,

                        row["Subject"]

                    )

                    st.success(

                        f"{row['Subject']} deleted."

                    )

                    st.rerun()


        st.markdown("### 🍩 Completion Charts")

        rows = [

            progress_data[i:i+3]

            for i in range(

                0,

                len(progress_data),

                3

            )

        ]

        for row in rows:

            cols = st.columns(3)

            for i, entry in enumerate(row):

                done = float(entry["Done Hours"])

                total = float(entry["Total Hours"])

                remaining = max(total-done,0)

                percent = float(

                    entry["Percent Complete"]

                    .replace("%","")

                )

                fig, ax = plt.subplots(figsize=(3,3))

                ax.pie(

                    [done,remaining],

                    labels=["Done","Remaining"],

                    autopct="%1.1f%%",

                    startangle=90,

                    colors=[

                        "#00c853",

                        "#eeeeee"

                    ],

                    wedgeprops=dict(width=0.4)

                )

                ax.set(aspect="equal")

                ax.set_title(

                    f"{entry['Subject']}\n"

                    f"{percent:.1f}%"

                )

                cols[i].pyplot(fig)


    # =====================================================
    # Daily Completion Table
    # =====================================================
    with right_col:

        st.subheader("✅ Daily Completion Table")

        daily_data = []

        for i, row in schedule_df.iterrows():

            completed = [

                st.session_state[f"checkboxes_{username}"][i][j]

                for j in range(len(session_cols))

            ]

            daily_data.append({

                "Day": row["Day"],

                **{

                    session_cols[j]:

                    "✔️" if completed[j] else ""

                    for j in range(len(session_cols))

                }

            })

        st.dataframe(

            pd.DataFrame(daily_data),

            use_container_width=True,

            hide_index=True

        )

        # =====================================================
        # Time Slot Usage
        # =====================================================

        st.subheader("⏰ Time Slot Usage Frequency")

        # Display names for each session
        time_labels = {
            "session1": "9:00 - 11:00",
            "session2": "11:15 - 1:15",
            "session3": "2:00 - 4:00",
            "session4": "4:15 - 6:15",
            "session5": "6:15 - 8:00",
        }

        time_freq = {
            slot: 0
            for slot in session_cols
        }

        for i in range(len(schedule_df)):

            for j, slot in enumerate(session_cols):

                if st.session_state[f"checkboxes_{username}"][i][j]:

                    time_freq[slot] += 1

        time_df = pd.DataFrame({

            "Time Slot": [
                time_labels.get(slot, slot)
                for slot in time_freq.keys()
            ],

            "Times Used": list(time_freq.values())

        })

        st.bar_chart(
            time_df.set_index("Time Slot")
        )

    # =====================================================
    # Overall Progress
    # =====================================================

    st.subheader("📌 Overall Progress Summary")

    total_done = sum(

        float(x["Done Hours"])

        for x in progress_data

    )

    total_hours = sum(

        float(x["Total Hours"])

        for x in progress_data

    )

    remaining = total_hours - total_done

    overall = (

        (total_done / total_hours) * 100

        if total_hours > 0

        else 0

    )

    summary = pd.DataFrame({

        "Metric":[

            "Completed",

            "Remaining",

            "Overall"

        ],

        "Value":[

            f"{total_done:.1f} Hours",

            f"{remaining:.1f} Hours",

            f"{overall:.2f}%"

        ]

    })

    st.table(summary)


    # =====================================================
    # Reflection Journal
    # =====================================================

    journal_df = get_journals(username)

    total_journals = len(journal_df)

    c1, c2 = st.columns([5,1])

    with c1:

        st.header("📝 Reflection Journal")

    with c2:

        st.metric(

            "Total",

            total_journals

        )


    with st.form("journal_form"):

        title = st.text_input("Title")

        description = st.text_area("Description")

        year = st.number_input(

            "Year",

            min_value=2020,

            max_value=2050,

            value=datetime.now().year

        )

        link = st.text_input("Reference Link")

        submit = st.form_submit_button(

            "➕ Add Journal"

        )

    if submit:

        title = title.strip()
        description = description.strip()
        link = link.strip()

        if title == "":

            st.error("Please enter a journal title.")

        else:

            add_journal(
                username,
                title,
                description,
                year,
                link
            )

            st.success("✅ Journal added successfully!")

            st.rerun()

    # =====================================================
    # Load Journals
    # =====================================================

    journal_df = get_journals(username)

    # =====================================================
    # Journal Table
    # =====================================================

    st.subheader("📋 My Journals")

    if journal_df.empty:

        st.info("No journals added yet.")

    else:

        # ---------- Header ----------

        h1, h2, h3, h4, h5, h6 = st.columns([2,4,1,2,2,1])

        h1.markdown("**Title**")
        h2.markdown("**Description**")
        h3.markdown("**Year**")
        h4.markdown("**Link**")
        h5.markdown("**Created**")
        h6.markdown("**Action**")

        st.divider()

        # ---------- Journal Rows ----------

        for _, row in journal_df.iterrows():

            c1, c2, c3, c4, c5, c6 = st.columns([2,4,1,2,2,1])

            c1.write(row["title"])

            c2.write(row["description"])

            c3.write(int(row["year"]))

            if str(row["link"]).strip():

                c4.markdown(
                    f"[Open]({row['link']})",
                    unsafe_allow_html=True
                )

            else:

                c4.write("-")

            c5.write(row["created_at"][:10])

            with c6:

                if st.button(
                    "🗑️",
                    key=f"delete_journal_{row['id']}"
                ):

                    delete_journal(row["id"])

                    st.success("Journal deleted successfully!")

                    st.rerun()

            

    # =====================================================
    # Journal Progress by Year
    # =====================================================
    

    if not journal_df.empty:

        st.subheader("📈 Journal Progress by Year")

        yearly = (
            journal_df
            .groupby("year")
            .size()
            .reset_index(name="Total Journals")
            .sort_values("year")
        )

        yearly = yearly.set_index("year")

        st.line_chart(
            yearly,
            use_container_width=True
        )

        # =====================================================
        # Subject Time Allocation
        # =====================================================
        

        st.subheader("🥧 Subject Time Allocation")
        st.divider()

        alloc_df = subject_df.copy()

        alloc_df["Percent Share"] = (
            alloc_df["Original Video Hours"]
            / alloc_df["Original Video Hours"].sum()
        ) * 100

        # Center the chart
        left, center, right = st.columns([1, 3, 1])

        with center:

            fig, ax = plt.subplots(
                figsize=(5.5, 5),      # Fixed size
                constrained_layout=True  # Better centering
            )

            ax.pie(
                alloc_df["Original Video Hours"],
                labels=alloc_df.index,
                autopct="%1.1f%%",
                startangle=90,
                textprops={"fontsize": 9},
                radius=0.95
            )

            ax.set_title(
                "Study Time Allocation (Original Hours)",
                fontsize=12,
                pad=15
            )

            ax.set_aspect("equal")   # Keep it perfectly circular

            st.pyplot(
                fig,
                clear_figure=True,
                use_container_width=False
            )

    # =====================================================
    # 🔥 Study Activity Heatmap
    # =====================================================

    import streamlit.components.v1 as components
    from datetime import date, timedelta
    # =====================================================
    # GitHub Style Heatmap
    # =====================================================

    st.subheader("🔥 Study Activity streak this year")

    activity = get_activity(username)

    activity_dict = {}

    for _, row in activity.iterrows():
        activity_dict[row["activity_date"]] = row["completed_sessions"]

    today = date.today()

    days = [
    today - timedelta(days=i)
    for i in range(364, -1, -1)
    ]

    html = """
    <!DOCTYPE html>
    <html>

    <head>

    <style>

    body{
    font-family:Arial;
    margin:0;
    padding:10px;
    }

    .github-grid{
    display:flex;
    gap:4px;
    overflow-x:auto;
    padding-bottom:10px;
    }

    .week{
    display:flex;
    flex-direction:column;
    gap:4px;
    }

    .square{
    width:14px;
    height:14px;
    border-radius:2px;
    }

    .legend{
    display:flex;
    justify-content:flex-end;
    align-items:center;
    gap:6px;
    margin-top:12px;
    font-size:12px;
    }

    </style>

    </head>

    <body>

    <div class="github-grid">
    """

    weeks = []

    for i in range(0, len(days), 7):
        weeks.append(days[i:i+7])

    for week in weeks:

        html += '<div class="week">'

        for day in week:

            value = activity_dict.get(day.strftime("%Y-%m-%d"), 0)

            if value == 0:
                color = "#ebedf0"
            elif value == 1:
                color = "#9be9a8"
            elif value == 2:
                color = "#40c463"
            elif value == 3:
                color = "#30a14e"
            else:
                color = "#216e39"

            html += f"""
            <div
                class="square"
                title="{day.strftime('%d %b %Y')} : {value} completed"
                style="background:{color};">
            </div>
            """

        html += "</div>"

    html += """
    </div>

    <div class="legend">

    <span>Less</span>

    <div class="square" style="background:#ebedf0"></div>
    <div class="square" style="background:#9be9a8"></div>
    <div class="square" style="background:#40c463"></div>
    <div class="square" style="background:#30a14e"></div>
    <div class="square" style="background:#216e39"></div>

    <span>More</span>

    </div>

    </body>
    </html>
    """

    components.html(
        html,
        height=180,
        scrolling=True,
    )

    # =====================================================
    # Reset All Progress
    # =====================================================

    st.divider()

    st.subheader("🔁 Reset Study Progress")

    if st.button("🔁 Reset All Progress", use_container_width=True):

        # Reset checkbox values in session state
        st.session_state[f"checkboxes_{username}"] = [
            [False for _ in session_cols]
            for _ in range(len(schedule_df))
        ]

        # Remove checkbox widget states
        for i in range(len(schedule_df)):
            for j in range(len(session_cols)):
                widget_key = f"grid_{i}_{j}"
                if widget_key in st.session_state:
                    del st.session_state[widget_key]

        # Save reset values to database
        for i in range(len(schedule_df)):
            for j in range(len(session_cols)):
                save_progress(
                    username,
                    i,
                    j,
                    False,
                )

        st.success("✅ All study progress has been reset.")

        st.rerun()


        