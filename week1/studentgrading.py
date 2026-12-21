
import json
import os

FILE_NAME = "students.json"

# Load student records
def load_students():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    return {}

# Save student records
def save_students(students):
    with open(FILE_NAME, "w") as file:
        json.dump(students, file, indent=4)

# Calculate grade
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

# Add student
def add_student(students):
    student_id = input("Enter Student ID: ").strip()

    if student_id in students:
        print("Student ID already exists!")
        return

    # Check for duplicate student name
    while True:
        name = input("Enter Student Name: ").strip()
        
        if not name:
            print("Student name cannot be empty.")
            continue

        # Check if name already exists (case-insensitive)
        name_exists = any(
            student["name"].strip().lower() == name.lower() 
            for student in students.values()
        )

        if name_exists:
            print(f"The name '{name}' already exists!")
            choice = input("Would you like to enter a different name? (y/n): ").strip().lower()
            if choice != "y":
                print("Student addition cancelled.")
                return
        else:
            break

    subjects = {}

    try:
        count = int(input("Enter number of subjects: "))

        if count <= 0:
            print("Number of subjects must be positive.")
            return

        for i in range(count):
            subject = input(f"Enter subject {i+1} name: ").strip()

            if subject in subjects:
                print("Subject already entered!")
                return

            marks = float(input(f"Enter marks for {subject}: "))

            if not 0 <= marks <= 100:
                print("Marks must be between 0 and 100.")
                return

            subjects[subject] = marks

        total = sum(subjects.values())
        average = total / len(subjects)
        grade = calculate_grade(average)

        students[student_id] = {
            "name": name,
            "subjects": subjects,
            "total": total,
            "average": average,
            "grade": grade
        }

        save_students(students)
        print("Student added successfully!")

    except ValueError:
        print("Please enter valid numeric values.")

# Display one student
def display_student(students):
    student_id = input("Enter Student ID: ")

    if student_id not in students:
        print("Student not found!")
        return

    student = students[student_id]

    print("\n--- Student Report ---")
    print("ID:", student_id)
    print("Name:", student["name"])
    print("Subjects and Marks:")

    for subject, marks in student["subjects"].items():
        print(f"{subject}: {marks}")

    print("Total:", student["total"])
    print("Average:", round(student["average"], 2))
    print("Grade:", student["grade"])

# Display all students
def display_all_students(students):
    if not students:
        print("No student records available.")
        return

    print("\n--- All Student Records ---")

    print(f"{'ID':<12}{'Name':<20}{'Average':<12}{'Grade'}")
    print("-" * 55)

    for student_id, student in students.items():
        print(
            f"{student_id:<12}"
            f"{student['name']:<20}"
            f"{student['average']:<12.2f}"
            f"{student['grade']}"
        )

# Main menu
def main():
    students = load_students()

    while True:
        print("\n==============================")
        print("     STUDENT GRADE MANAGER")
        print("==============================")
        print("1. Add Student")
        print("2. View Student Report")
        print("3. View All Students")
        print("4. Search Student")
        print("5. Exit")
        print("==============================")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_student(students)

        elif choice == "2":
            display_student(students)

        elif choice == "3":
            display_all_students(students)

        elif choice == "4":
            student_id = input("Enter Student ID: ")

            if student_id in students:
                print("Student found:", students[student_id]["name"])
            else:
                print("Student not found!")

        elif choice == "5":
            save_students(students)
            print("Thank you for using Student Grade Manager!")
            break

        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    main()
