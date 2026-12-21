import json
import os
import pandas as pd
import streamlit as st

FILE_NAME = "students.json"

# --- Data & Logic Functions ---
def load_students():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    return {}


def save_students(students):
    with open(FILE_NAME, "w") as file:
        json.dump(students, file, indent=4)


def calculate_grade(average):
    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    else:
        return "F"


# --- Page Config & Session State ---
st.set_page_config(page_title="Student Grade Manager", page_icon="🎓", layout="wide")

if "students" not in st.session_state:
    st.session_state.students = load_students()

students = st.session_state.students

st.title("🎓 Student Grade Manager")

# --- Sidebar Navigation ---
menu = st.sidebar.radio(
    "Navigation",
    ["Add Student", "View Student Report", "View All Students", "Search Student"],
)

# --- 1. Add Student ---
if menu == "Add Student":
    st.header("Add New Student")

    col1, col2 = st.columns(2)
    with col1:
        student_id = st.text_input("Student ID").strip()
        name = st.text_input("Student Name").strip()
    with col2:
        subject_count = st.number_input(
            "Number of Subjects", min_value=1, max_value=20, value=3, step=1
        )

    # Check duplicate name warning dynamically
    name_exists = any(
        s["name"].strip().lower() == name.lower() for s in students.values()
    ) if name else False

    allow_duplicate_name = True
    if name_exists:
        st.warning(f"The name **'{name}'** already exists in the records.")
        allow_duplicate_name = st.checkbox("Confirm adding student with the same name")

    st.subheader("Subject Marks")
    subjects = {}
    duplicate_subject = False

    with st.form("add_student_form"):
        for i in range(int(subject_count)):
            c1, c2 = st.columns([2, 1])
            with c1:
                subj_name = st.text_input(f"Subject {i + 1} Name", key=f"subj_{i}").strip()
            with c2:
                marks = st.number_input(
                    f"Marks (0–100)", min_value=0.0, max_value=100.0, value=0.0, step=1.0, key=f"marks_{i}"
                )

            if subj_name:
                if subj_name in subjects:
                    duplicate_subject = True
                subjects[subj_name] = marks

        submitted = st.form_submit_button("Save Student", type="primary")

        if submitted:
            if not student_id:
                st.error("Student ID cannot be empty.")
            elif student_id in students:
                st.error("Student ID already exists!")
            elif not name:
                st.error("Student name cannot be empty.")
            elif name_exists and not allow_duplicate_name:
                st.error("Please confirm the duplicate name checkbox or enter a different name.")
            elif duplicate_subject:
                st.error("Duplicate subject names are not allowed!")
            elif len(subjects) != int(subject_count):
                st.error("Please fill in all subject names.")
            else:
                total = sum(subjects.values())
                average = total / len(subjects)
                grade = calculate_grade(average)

                students[student_id] = {
                    "name": name,
                    "subjects": subjects,
                    "total": total,
                    "average": average,
                    "grade": grade,
                }
                save_students(students)
                st.success(f"Student **{name}** (ID: `{student_id}`) added successfully! Grade: **{grade}**")

# --- 2. View Student Report ---
elif menu == "View Student Report":
    st.header("Student Report")

    if not students:
        st.info("No student records available.")
    else:
        selected_id = st.selectbox(
            "Select Student ID",
            options=list(students.keys()),
            format_func=lambda sid: f"{sid} — {students[sid]['name']}",
        )

        student = students[selected_id]

        st.subheader(f"{student['name']} (`{selected_id}`)")

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Marks", f"{student['total']:.2f}")
        m2.metric("Average", f"{student['average']:.2f}%")
        m3.metric("Grade", student["grade"])

        st.write("### Subject Breakdown")
        df_subjects = pd.DataFrame(
            list(student["subjects"].items()), columns=["Subject", "Marks"]
        )
        st.dataframe(df_subjects, use_container_width=True, hide_index=True)

# --- 3. View All Students ---
elif menu == "View All Students":
    st.header("All Student Records")

    if not students:
        st.info("No student records available.")
    else:
        records = [
            {
                "Student ID": sid,
                "Name": data["name"],
                "Subjects": len(data["subjects"]),
                "Total": round(data["total"], 2),
                "Average": round(data["average"], 2),
                "Grade": data["grade"],
            }
            for sid, data in students.items()
        ]
        df_all = pd.DataFrame(records)
        st.dataframe(df_all, use_container_width=True, hide_index=True)

# --- 4. Search Student ---
elif menu == "Search Student":
    st.header("Search Student")

    search_id = st.text_input("Enter Student ID to search").strip()

    if search_id:
        if search_id in students:
            s = students[search_id]
            st.success(f"Student found: **{s['name']}**")
            st.json(s)
        else:
            st.error("Student not found!")