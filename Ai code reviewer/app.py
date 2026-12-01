import streamlit as st
import os
from datetime import time, date
from auth import show_authentication, send_email_notification
from multi_analyzer import analyze_code
from ai_reviewer import get_ai_review
from code_runner import run_code
from apscheduler.schedulers.background import BackgroundScheduler


# =========================================================
# DAILY CODING LESSON EMAIL
# =========================================================

LESSONS = {
    "Python": [
        "Python variables store values.\n\nExample:\nname = 'Student'\nprint(name)",
        "Python lists store multiple values.\n\nExample:\nnumbers = [10, 20, 30]\nprint(numbers[0])",
        "A Python loop repeats instructions.\n\nExample:\nfor i in range(5):\n    print(i)",
        "Functions help reuse code.\n\nExample:\ndef greet():\n    print('Hello!')\ngreet()",
    "Learn conditional statements.\n\nExample:\nif 10 > 5:\n    print('True')"
    ],

    "JavaScript": [
        "Variables:\nlet name = 'Student';\nconsole.log(name);",
        "Arrays:\nlet numbers = [10, 20, 30];\nconsole.log(numbers[0]);",
        "Loops:\nfor (let i = 0; i < 5; i++) {\n console.log(i);\n}",
        "Functions:\nfunction greet() {\n console.log('Hello');\n}\ngreet();"
    ],

    "C": [
        "Learn variables:\nint age = 20;\nprintf('%d', age);",
        "Learn loops:\nfor(int i=0; i<5; i++) {\n printf('%d', i);\n}",
        "Learn functions:\nint add(int a, int b) {\n return a+b;\n}"
    ],

    "C++": [
        "Variables:\nint number = 10;\ncout << number;",
        "Loops:\nfor(int i=0; i<5; i++) {\n cout << i;\n}",
        "Functions:\nint add(int a, int b) {\n return a+b;\n}"
    ],

    "Java": [
        "Variables:\nint age = 20;\nSystem.out.println(age);",
        "Loops:\nfor(int i=0; i<5; i++) {\n System.out.println(i);\n}",
        "Methods:\nstatic int add(int a, int b) {\n return a+b;\n}"
    ]
}


def send_daily_lesson(recipient, language):

    topics = LESSONS.get(language, LESSONS["Python"])

    lesson_number = date.today().toordinal() % len(topics)

    lesson = topics[lesson_number]

    email_body = f"""
Hello Beginner! 👋

Your Daily Coding Learning Alert

Programming Language: {language}

Today's Beginner Lesson:

{lesson}

Practice Challenge:
Try modifying this code and run it yourself.

Keep learning coding every day! 🚀

AI Code Reviewer - Daily Learning Assistant
"""

    send_email_notification(
        recipient,
        f"Daily {language} Coding Lesson 🚀",
        email_body
    )


@st.cache_resource
def get_scheduler():

    scheduler = BackgroundScheduler(
        timezone="Asia/Kolkata"
    )

    scheduler.start()

    return scheduler
# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AI Code Reviewer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)
# =========================================================
# USER AUTHENTICATION
# =========================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user_email" not in st.session_state:
    st.session_state.user_email = ""

if not show_authentication():
    st.stop()

# =========================================================
# SESSION STATE
# =========================================================

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "ai_review" not in st.session_state:
    st.session_state.ai_review = ""

if "run_result" not in st.session_state:
    st.session_state.run_result = None

if "last_code" not in st.session_state:
    st.session_state.last_code = ""

if "last_language" not in st.session_state:
    st.session_state.last_language = ""


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
<style>

.stApp {
    background-color: #0e1117;
    color: #f1f5f9;
}

section[data-testid="stSidebar"] {
    background-color: #151922;
    border-right: 1px solid #2a2f3a;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 5px;
    color: #ffffff;
}

.subtitle {
    font-size: 17px;
    color: #9ca3af;
    margin-bottom: 25px;
}

.metric-card {
    background: #171b24;
    border: 1px solid #2a303c;
    border-radius: 12px;
    padding: 18px;
    text-align: center;
    margin-bottom: 10px;
}

.metric-title {
    color: #9ca3af;
    font-size: 14px;
}

.metric-value {
    color: #ffffff;
    font-size: 28px;
    font-weight: 700;
}

.section-title {
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
    margin-top: 10px;
    margin-bottom: 12px;
}

.footer {
    text-align: center;
    color: #64748b;
    padding: 25px;
    font-size: 13px;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    min-height: 45px;
}

</style>
""",
    unsafe_allow_html=True
)


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">🔍 AI Code Reviewer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Run, analyze and improve your code using intelligent code review.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
        # =====================================================
        # PROJECT SETTINGS
        # =====================================================

    st.divider()

    st.header("⚙️ Project Settings")

    language = st.selectbox(
        "Programming Language",
        ["Python", "JavaScript", "C", "C++", "Java"],
        key="project_language"
    )

    st.divider()

    st.subheader("✨ Features")

    st.write("▶️ Run Code")
    st.write("📊 Code Metrics")
    st.write("🚨 Issue Detection")
    st.write("🤖 AI Code Review")
    st.write("📄 Download Report")
    st.header("📧 Daily Coding Alerts")
    st.write("Receive beginner coding lessons every day.")

    if st.session_state.user_email:
        st.success(f"Logged in: {st.session_state.user_email}")
    else:
        st.warning("No logged-in email was found.")

    daily_alert = st.checkbox(
        "Enable Daily Learning Emails",
        key="daily_alert_enabled"
    )

    daily_language = st.selectbox(
        "Choose Learning Language",
        ["Python", "JavaScript", "C", "C++", "Java"],
        key="daily_learning_language"
    )

    # =====================================================
    # USER SELECTS TIME (AM / PM)
    # =====================================================

st.write("⏰ Choose your notification time")

col_hour, col_minute, col_ampm = st.columns(3)

with col_hour:
    selected_hour = st.selectbox(
        "Hour",
        list(range(1, 13)),
        index=7
    )

with col_minute:
    selected_minute = st.selectbox(
        "Minute",
        [0, 15, 30, 45],
        index=0
    )

with col_ampm:
    selected_ampm = st.selectbox(
        "AM / PM",
        ["AM", "PM"],
        index=0
    )

# Convert selected time to 24-hour format
if selected_ampm == "AM":
    schedule_hour = 0 if selected_hour == 12 else selected_hour
else:
    schedule_hour = 12 if selected_hour == 12 else selected_hour + 12


# =====================================================
# SCHEDULE DAILY EMAIL
# =====================================================

if daily_alert and st.session_state.user_email:

    scheduler = get_scheduler()

    recipient = st.session_state.user_email

    job_id = f"daily_lesson_{recipient}"

    scheduler.add_job(
        send_daily_lesson,
        trigger="cron",
        hour=schedule_hour,
        minute=selected_minute,
        timezone="Asia/Kolkata",
        args=[recipient, daily_language],
        id=job_id,
        replace_existing=True
    )

    st.success("✅ Daily alert enabled!")

    st.info(
        f"📅 Scheduled for {selected_hour}:{selected_minute:02d} {selected_ampm} IST"
    )

else:

    # Remove the scheduled job when alerts are disabled
    try:
        scheduler = get_scheduler()

        job_id = f"daily_lesson_{st.session_state.user_email}"

        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)

    except Exception:
        pass

    st.divider()
    st.header("⚙️ Project Settings")

    language = st.selectbox(
        "Programming Language",
        ["Python", "JavaScript", "C", "C++", "Java"],
        key="project_language"
    )

    st.divider()
    st.subheader("✨ Features")
    st.write("▶️ Run Code")
    st.write("📊 Code Metrics")
    st.write("🚨 Issue Detection")
    st.write("🤖 AI Code Review")
    st.write("📄 Download Report")

    st.divider()
    st.info("Supported languages:\n\nPython • JavaScript • C • C++ • Java")


# =========================================================

# CODE INPUT
# =========================================================

st.markdown(
    '<div class="section-title">💻 Code Editor</div>',
    unsafe_allow_html=True
)

input_method = st.radio(
    "Input method",
    ["Paste Code", "Upload File"],
    horizontal=True
)

code = ""


# =========================================================
# DEFAULT CODE
# =========================================================

default_code = {

    "Python":
"""def add(a, b):
    return a + b

print(add(10, 20))
""",

    "JavaScript":
"""function add(a, b) {
    return a + b;
}

let result = add(10, 20);

console.log("Result:", result);
""",

    "C":
"""#include <stdio.h>

int main() {

    int a = 10;
    int b = 20;

    int result = a + b;

    printf("Result: %d\\n", result);

    return 0;
}
""",

    "C++":
"""#include <iostream>

using namespace std;

int main() {

    int a = 10;
    int b = 20;

    int result = a + b;

    cout << "Result: " << result << endl;

    return 0;
}
""",

    "Java":
"""public class Main {

    public static void main(String[] args) {

        int a = 10;
        int b = 20;

        int result = a + b;

        System.out.println("Result: " + result);
    }
}
"""
}


# =========================================================
# PASTE CODE
# =========================================================

if input_method == "Paste Code":

    code = st.text_area(
        "Write or paste your code:",
        value=default_code[language],
        height=430
    )


# =========================================================
# UPLOAD FILE
# =========================================================

else:

    uploaded_file = st.file_uploader(
        "Upload source code",
        type=[
            "py",
            "js",
            "c",
            "cpp",
            "java",
            "txt"
        ]
    )

    if uploaded_file:

        try:

            code = uploaded_file.read().decode(
                "utf-8"
            )

            st.success(
                f"✅ Uploaded: {uploaded_file.name}"
            )

            display_language = {
                "Python": "python",
                "JavaScript": "javascript",
                "C": "c",
                "C++": "cpp",
                "Java": "java"
            }[language]

            st.code(
                code,
                language=display_language
            )

        except UnicodeDecodeError:

            st.error(
                "❌ Unable to read this file."
            )


# =========================================================
# ACTION BUTTONS
# =========================================================

if code.strip():

    st.divider()

    st.markdown(
        '<div class="section-title">🚀 Actions</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)


    # =====================================================
    # RUN CODE BUTTON
    # =====================================================

    with col1:

        run_clicked = st.button(
            "▶️ Run Code",
            use_container_width=True,
            type="primary"
        )


    # =====================================================
    # ANALYZE BUTTON
    # =====================================================

    with col2:

        analyze_clicked = st.button(
            "🔎 Analyze Code",
            use_container_width=True
        )


    # =====================================================
    # AI REVIEW BUTTON
    # =====================================================

    with col3:

        ai_clicked = st.button(
            "🤖 AI Review",
            use_container_width=True
        )


    # =====================================================
    # RUN CODE
    # =====================================================

    if run_clicked:

        with st.spinner(
            f"Running {language} code..."
        ):

            result = run_code(
                code,
                language
            )

        st.session_state.run_result = result

        st.session_state.last_code = code
        st.session_state.last_language = language


    # =====================================================
    # ANALYZE CODE
    # =====================================================

    if analyze_clicked:

        with st.spinner(
            f"Analyzing {language} code..."
        ):

            analysis = analyze_code(
                code,
                language
            )

        st.session_state.analysis = analysis
        st.session_state.last_code = code
        st.session_state.last_language = language

        st.success(
            "✅ Code analysis completed!"
        )


    # =====================================================
    # AI REVIEW
    # =====================================================

    if ai_clicked:

        st.divider()

        st.markdown(
            '<div class="section-title">🤖 AI Code Review</div>',
            unsafe_allow_html=True
        )

        with st.spinner(
            f"Groq AI is reviewing your {language} code..."
        ):

            ai_result = get_ai_review(
                code,
                language
            )

        if not ai_result.get(
            "success",
            False
        ):

            st.error(
                "❌ AI review failed."
            )

            st.error(
                ai_result.get(
                    "error",
                    "Unknown error occurred."
                )
            )

        else:

            st.success(
                "✅ AI review completed!"
            )

            review = ai_result.get(
                "review",
                ""
            )

            st.session_state.ai_review = review
            st.session_state.last_code = code
            st.session_state.last_language = language

            if review:

                st.markdown(
                    review
                )

            else:

                st.warning(
                    "⚠️ No AI review was returned."
                )


# =========================================================
# DISPLAY PROGRAM OUTPUT
# =========================================================

if (
    st.session_state.run_result is not None
    and st.session_state.last_code == code
    and st.session_state.last_language == language
):

    result = st.session_state.run_result

    st.divider()

    st.markdown(
        '<div class="section-title">📤 Program Output</div>',
        unsafe_allow_html=True
    )

    if result["success"]:

        if result["returncode"] == 0:

            st.success(
                "✅ Program executed successfully!"
            )

        else:

            st.error(
                f"❌ Program exited with code "
                f"{result['returncode']}"
            )

        if result["stdout"].strip():

            st.code(
                result["stdout"],
                language="text"
            )

        else:

            st.info(
                "Program completed without producing output."
            )

        if result["stderr"].strip():

            st.markdown(
                "### ⚠️ Errors / Warnings"
            )

            st.code(
                result["stderr"],
                language="text"
            )

    else:

        st.error(
            "❌ Program could not be executed."
        )

        st.code(
            result["stderr"],
            language="text"
        )


# =========================================================
# DISPLAY CODE ANALYSIS
# =========================================================

if (
    st.session_state.analysis is not None
    and st.session_state.last_code == code
    and st.session_state.last_language == language
):

    analysis = st.session_state.analysis

    metrics = analysis["metrics"]

    st.divider()

    st.markdown(
        '<div class="section-title">📊 Code Metrics</div>',
        unsafe_allow_html=True
    )


    # =====================================================
    # FIRST METRIC ROW
    # =====================================================

    c1, c2, c3, c4 = st.columns(4)

    metric_data = [
        ("Total Lines", metrics["total_lines"]),
        ("Code Lines", metrics["code_lines"]),
        ("Functions", metrics["functions"]),
        ("Classes", metrics["classes"])
    ]

    for column, (title, value) in zip(
        [c1, c2, c3, c4],
        metric_data
    ):

        with column:

            st.markdown(
                f"""
<div class="metric-card">
<div class="metric-title">{title}</div>
<div class="metric-value">{value}</div>
</div>
""",
                unsafe_allow_html=True
            )


    # =====================================================
    # SECOND METRIC ROW
    # =====================================================

    c5, c6 = st.columns(2)

    with c5:

        st.markdown(
            f"""
<div class="metric-card">
<div class="metric-title">Comment Lines</div>
<div class="metric-value">{metrics["comment_lines"]}</div>
</div>
""",
            unsafe_allow_html=True
        )

    with c6:

        st.markdown(
            f"""
<div class="metric-card">
<div class="metric-title">Blank Lines</div>
<div class="metric-value">{metrics["blank_lines"]}</div>
</div>
""",
            unsafe_allow_html=True
        )


    # =====================================================
    # ISSUE DETECTION
    # =====================================================

    st.divider()

    st.markdown(
        '<div class="section-title">🚨 Detected Issues</div>',
        unsafe_allow_html=True
    )

    issues = analysis["issues"]

    if not issues:

        st.success(
            "🎉 No basic issues detected!"
        )

    else:

        st.warning(
            f"Found {len(issues)} issue(s)."
        )

        for issue in issues:

            severity = issue["severity"]

            if severity == "High":

                st.error(
                    f"🔴 {issue['type']}"
                )

            elif severity == "Warning":

                st.warning(
                    f"🟡 {issue['type']}"
                )

            else:

                st.info(
                    f"🔵 {issue['type']}"
                )

            if issue.get("line"):

                st.caption(
                    f"Line {issue['line']}"
                )

            st.write(
                issue["message"]
            )


# =========================================================
# DOWNLOAD REPORT
# =========================================================

if (
    st.session_state.last_code == code
    and st.session_state.last_language == language
    and (
        st.session_state.analysis is not None
        or st.session_state.ai_review
    )
):

    st.divider()

    st.markdown(
        '<div class="section-title">📄 Review Report</div>',
        unsafe_allow_html=True
    )

    report = ""

    report += "AI CODE REVIEW REPORT\n"
    report += "=" * 60
    report += "\n\n"

    report += f"Programming Language: {language}\n\n"


    # =====================================================
    # CODE
    # =====================================================

    report += "SOURCE CODE\n"
    report += "-" * 60
    report += "\n"

    report += code

    report += "\n\n"


    # =====================================================
    # METRICS
    # =====================================================

    if st.session_state.analysis is not None:

        analysis = st.session_state.analysis

        metrics = analysis["metrics"]

        report += "CODE METRICS\n"
        report += "-" * 60
        report += "\n"

        report += (
            f"Total Lines: "
            f"{metrics['total_lines']}\n"
        )

        report += (
            f"Code Lines: "
            f"{metrics['code_lines']}\n"
        )

        report += (
            f"Comment Lines: "
            f"{metrics['comment_lines']}\n"
        )

        report += (
            f"Blank Lines: "
            f"{metrics['blank_lines']}\n"
        )

        report += (
            f"Functions: "
            f"{metrics['functions']}\n"
        )

        report += (
            f"Classes: "
            f"{metrics['classes']}\n"
        )

        report += "\n"


        # =================================================
        # ISSUES
        # =================================================

        report += "DETECTED ISSUES\n"
        report += "-" * 60
        report += "\n"

        issues = analysis["issues"]

        if not issues:

            report += "No issues detected.\n"

        else:

            for index, issue in enumerate(
                issues,
                start=1
            ):

                report += (
                    f"{index}. "
                    f"[{issue['severity']}] "
                    f"{issue['type']}\n"
                )

                if issue.get("line"):

                    report += (
                        f"   Line: "
                        f"{issue['line']}\n"
                    )

                report += (
                    f"   Message: "
                    f"{issue['message']}\n"
                )

                report += "\n"


    # =====================================================
    # AI REVIEW
    # =====================================================

    report += "\n"
    report += "AI CODE REVIEW\n"
    report += "-" * 60
    report += "\n"

    if st.session_state.ai_review:

        report += st.session_state.ai_review

    else:

        report += "AI review was not generated."


    report += "\n\n"
    report += "=" * 60
    report += "\n"
    report += "Generated by AI Code Reviewer\n"
    report += "Built with Streamlit + Groq AI\n"


    filename = (
        "ai_code_review_"
        + language.lower()
        .replace(" ", "_")
        .replace("+", "plus")
        + ".txt"
    )


    st.download_button(
        label="📄 Download Code Review Report",
        data=report,
        file_name=filename,
        mime="text/plain",
        use_container_width=True
    )

    st.caption(
        "The report contains your source code, "
        "metrics, detected issues and AI review."
    )


# =========================================================
# EMPTY STATE
# =========================================================

elif not code.strip():

    st.info(
        "👆 Enter or upload some code to get started."
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
<div class="footer">
🔍 AI Code Reviewer &nbsp;•&nbsp; Python • JavaScript • C • C++ • Java
<br>
Built with Streamlit + Groq AI
</div>
""",
    unsafe_allow_html=True
)