
import sqlite3

# Connect to database
conn = sqlite3.connect("students.db")
cursor = conn.cursor()

# Create student table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    usn TEXT PRIMARY KEY,
    reg_no TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    semester INTEGER,
    email TEXT,
    phone TEXT
)
""")
conn.commit()


# Add student
def add_student():
    print("\n--- ADD STUDENT ---")

    usn = input("Enter USN: ").strip()
    reg_no = input("Enter Registration Number: ").strip()
    name = input("Enter Student Name: ").strip()
    department = input("Enter Department: ").strip()
    semester = input("Enter Semester: ").strip()
    email = input("Enter Email: ").strip()
    phone = input("Enter Phone Number: ").strip()

    if not all([usn, reg_no, name, department, semester]):
        print("Required fields cannot be empty.")
        return

    try:
        cursor.execute("""
        INSERT INTO students
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (usn, reg_no, name, department,
              int(semester), email, phone))

        conn.commit()
        print("Student added successfully!")

    except sqlite3.IntegrityError:
        print("USN or Registration Number already exists.")

    except ValueError:
        print("Semester must be a valid number.")


# View all students
def view_students():
    print("\n--- STUDENT RECORDS ---")

    cursor.execute("SELECT * FROM students")
    records = cursor.fetchall()

    if not records:
        print("No student records found.")
        return

    for student in records:
        print("-" * 50)
        print("USN:", student[0])
        print("Registration Number:", student[1])
        print("Name:", student[2])
        print("Department:", student[3])
        print("Semester:", student[4])
        print("Email:", student[5])
        print("Phone:", student[6])


# Update student
def update_student():
    print("\n--- UPDATE STUDENT ---")

    usn = input("Enter USN of student: ").strip()

    cursor.execute("SELECT * FROM students WHERE usn = ?", (usn,))
    student = cursor.fetchone()

    if student is None:
        print("Student not found.")
        return

    print("Leave a field blank to retain its current value.")

    name = input(f"Enter Name [{student[2]}]: ").strip()
    department = input(f"Enter Department [{student[3]}]: ").strip()
    semester = input(f"Enter Semester [{student[4]}]: ").strip()
    email = input(f"Enter Email [{student[5]}]: ").strip()
    phone = input(f"Enter Phone [{student[6]}]: ").strip()

    try:
        cursor.execute("""
        UPDATE students
        SET name = ?, department = ?, semester = ?,
            email = ?, phone = ?
        WHERE usn = ?
        """, (
            name or student[2],
            department or student[3],
            int(semester) if semester else student[4],
            email or student[5],
            phone or student[6],
            usn
        ))

        conn.commit()
        print("Student details updated successfully!")

    except ValueError:
        print("Semester must be a valid number.")


# Delete student
def delete_student():
    print("\n--- DELETE STUDENT ---")

    usn = input("Enter USN of student: ").strip()

    cursor.execute("SELECT * FROM students WHERE usn = ?", (usn,))

    if cursor.fetchone() is None:
        print("Student not found.")
        return

    cursor.execute("DELETE FROM students WHERE usn = ?", (usn,))
    conn.commit()

    print("Student record deleted successfully!")


# Search student
def search_student():
    print("\n--- SEARCH STUDENT ---")

    search_value = input(
        "Enter USN or Registration Number: "
    ).strip()

    cursor.execute("""
    SELECT * FROM students
    WHERE usn = ? OR reg_no = ?
    """, (search_value, search_value))

    student = cursor.fetchone()

    if student:
        print("\nStudent Found!")
        print("USN:", student[0])
        print("Registration Number:", student[1])
        print("Name:", student[2])
        print("Department:", student[3])
        print("Semester:", student[4])
        print("Email:", student[5])
        print("Phone:", student[6])
    else:
        print("No matching student found.")


# Main menu
def main():
    while True:
        print("\n========== STUDENT MANAGEMENT SYSTEM ==========")
        print("1. Add Student")
        print("2. View Students")
        print("3. Update Student")
        print("4. Delete Student")
        print("5. Search Student")
        print("6. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            update_student()
        elif choice == "4":
            delete_student()
        elif choice == "5":
            search_student()
        elif choice == "6":
            print("Exiting Student Management System.")
            break
        else:
            print("Invalid choice. Please try again.")

    conn.close()


if __name__ == "__main__":
    main()
