"""Student management app. Run with: streamlit run app.py"""

import streamlit as st

CITIES = ["Tbilisi", "Batumi", "Kutaisi", "Rustavi", "Zugdidi", "Gori", "Telavi"]
LANGUAGES = ["Python", "JavaScript", "Java", "C++", "C#"]


def init_state():
    """Create the student list once per session."""
    if "students" not in st.session_state:
        st.session_state.students = []  # list of dictionaries


def get_scores():
    return [student["score"] for student in st.session_state.students]


def average(scores):
    return sum(scores) / len(scores) if scores else 0


def validate(name, age, score):
    """Return a list of error messages (empty list means valid data)."""
    errors = []
    if not name.strip():
        errors.append("Full name must not be empty.")
    if not 10 <= age <= 100:
        errors.append("Age must be between 10 and 100.")
    if not 0 <= score <= 100:
        errors.append("Score must be between 0 and 100.")
    return errors


def to_table(students):
    """Convert students to rows with readable column names."""
    return [
        {
            "Full name": s["name"],
            "Age": s["age"],
            "City": s["city"],
            "Language": s["language"],
            "Score": s["score"],
            "Comment": s["comment"],
        }
        for s in students
    ]


def home_page():
    st.title("🎓 Student Management App")
    st.markdown(
        "Add students, browse the **list** and check the **statistics**. "
        "Use the sidebar to switch pages."
    )

    scores = get_scores()
    col1, col2, col3 = st.columns(3)
    col1.metric("Students", len(scores))
    col2.metric("Average score", f"{average(scores):.1f}")
    col3.metric("Best score", max(scores, default=0))


def add_student_page():
    st.title("➕ Add student")

    with st.form("student_form"):
        name = st.text_input("Full name")
        # Wider limits than 10-100, so that validate() can show st.error
        age = st.number_input("Age", min_value=0, max_value=150, value=18, step=1)
        city = st.selectbox("City", CITIES)
        language = st.radio("Programming language", LANGUAGES, horizontal=True)
        score = st.slider("Score (0-100)", 0, 100, 50)
        comment = st.text_area("Additional comment")
        submitted = st.form_submit_button("Add student")

    if submitted:
        errors = validate(name, age, score)
        if errors:
            for error in errors:
                st.error(error)
        else:
            st.session_state.students.append(
                {
                    "name": name.strip(),
                    "age": int(age),
                    "city": city,
                    "language": language,
                    "score": score,
                    "comment": comment.strip(),
                }
            )
            st.success(f"{name.strip()} was added successfully.")


def student_list_page():
    st.title("📋 Student list")
    students = st.session_state.students

    if not students:
        st.info("No students yet. Add one on the 'Add student' page.")
        return

    cities = sorted({s["city"] for s in students})
    selected = st.selectbox("Filter by city", ["All cities"] + cities)
    if selected != "All cities":
        students = [s for s in students if s["city"] == selected]

    st.dataframe(to_table(students), hide_index=True)

    st.subheader("Details and scores")
    for s in students:
        with st.expander(f"{s['name']} - score: {s['score']}"):
            st.write("Age:", s["age"])
            st.write("City:", s["city"])
            st.write("Programming language:", s["language"])
            st.write("Comment:", s["comment"] or "No comment")


def statistics_page():
    st.title("📊 Statistics")
    students = st.session_state.students

    if not students:
        st.info("No data yet. Add at least one student first.")
        return

    scores = get_scores()
    top_count = len([score for score in scores if score >= 90])

    col1, col2 = st.columns(2)
    col1.metric("Average score", f"{average(scores):.1f}")
    col2.metric("Students with 90+", top_count)
    col3, col4 = st.columns(2)
    col3.metric("Highest score", max(scores))
    col4.metric("Lowest score", min(scores))

    st.subheader("Scores in the order students were added")
    st.line_chart({"Score": scores})

    st.subheader("Score of each student")
    # The number keeps students with the same name as separate bars
    chart_data = {
        "Student": [f"{i:03d}. {s['name']}" for i, s in enumerate(students, 1)],
        "Score": scores,
    }
    st.bar_chart(chart_data, x="Student", y="Score")


def main():
    st.set_page_config(page_title="Students", page_icon="🎓")
    init_state()

    pages = {
        "Home": home_page,
        "Add student": add_student_page,
        "Student list": student_list_page,
        "Statistics": statistics_page,
    }
    choice = st.sidebar.radio("Navigation", list(pages))
    pages[choice]()


main()