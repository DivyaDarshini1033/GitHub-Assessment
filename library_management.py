
import sqlite3
from datetime import date

# Connect to database
conn = sqlite3.connect("library.db")
cursor = conn.cursor()

# Enable foreign key support
cursor.execute("PRAGMA foreign_keys = ON")

# Create books table
cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    book_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    publisher TEXT,
    quantity INTEGER NOT NULL,
    available INTEGER NOT NULL
)
""")

# Create issued books table
cursor.execute("""
CREATE TABLE IF NOT EXISTS issued_books (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL,
    student_usn TEXT NOT NULL,
    student_name TEXT NOT NULL,
    issue_date TEXT NOT NULL,
    return_date TEXT,
    FOREIGN KEY (book_id) REFERENCES books(book_id)
)
""")

conn.commit()


# Add book
def add_book():
    print("\n--- ADD BOOK ---")

    book_id = input("Enter Book ID: ").strip()
    title = input("Enter Book Title: ").strip()
    author = input("Enter Author Name: ").strip()
    publisher = input("Enter Publisher: ").strip()

    try:
        quantity = int(input("Enter Quantity: "))

        if not all([book_id, title, author]) or quantity < 0:
            print("Enter valid book details and quantity.")
            return

        cursor.execute("""
        INSERT INTO books
        VALUES (?, ?, ?, ?, ?, ?)
        """, (book_id, title, author, publisher,
              quantity, quantity))

        conn.commit()
        print("Book added successfully!")

    except sqlite3.IntegrityError:
        print("Book ID already exists.")

    except ValueError:
        print("Quantity must be a valid number.")


# View all books
def view_books():
    print("\n--- LIBRARY BOOK RECORDS ---")

    cursor.execute("SELECT * FROM books")
    records = cursor.fetchall()

    if not records:
        print("No books available.")
        return

    for book in records:
        print("-" * 50)
        print("Book ID:", book[0])
        print("Title:", book[1])
        print("Author:", book[2])
        print("Publisher:", book[3])
        print("Total Quantity:", book[4])
        print("Available Quantity:", book[5])


# Update book
def update_book():
    print("\n--- UPDATE BOOK ---")

    book_id = input("Enter Book ID: ").strip()

    cursor.execute(
        "SELECT * FROM books WHERE book_id = ?",
        (book_id,)
    )
    book = cursor.fetchone()

    if book is None:
        print("Book not found.")
        return

    print("Leave a field blank to retain its current value.")

    title = input(f"Enter Title [{book[1]}]: ").strip()
    author = input(f"Enter Author [{book[2]}]: ").strip()
    publisher = input(
        f"Enter Publisher [{book[3]}]: "
    ).strip()
    quantity = input(
        f"Enter Total Quantity [{book[4]}]: "
    ).strip()

    try:
        new_quantity = int(quantity) if quantity else book[4]

        issued_count = book[4] - book[5]

        if new_quantity < issued_count:
            print("Quantity cannot be less than books currently issued.")
            return

        available = new_quantity - issued_count

        cursor.execute("""
        UPDATE books
        SET title = ?, author = ?, publisher = ?,
            quantity = ?, available = ?
        WHERE book_id = ?
        """, (
            title or book[1],
            author or book[2],
            publisher or book[3],
            new_quantity,
            available,
            book_id
        ))

        conn.commit()
        print("Book details updated successfully!")

    except ValueError:
        print("Quantity must be a valid number.")


# Delete book
def delete_book():
    print("\n--- DELETE BOOK ---")

    book_id = input("Enter Book ID: ").strip()

    cursor.execute(
        "SELECT * FROM books WHERE book_id = ?",
        (book_id,)
    )

    if cursor.fetchone() is None:
        print("Book not found.")
        return

    cursor.execute("""
    SELECT COUNT(*) FROM issued_books
    WHERE book_id = ? AND return_date IS NULL
    """, (book_id,))

    active_issues = cursor.fetchone()[0]

    if active_issues > 0:
        print("Cannot delete. This book has active issues.")
        return

    cursor.execute(
        "DELETE FROM books WHERE book_id = ?",
        (book_id,)
    )

    conn.commit()
    print("Book deleted successfully!")


# Search book
def search_book():
    print("\n--- SEARCH BOOK ---")

    keyword = input(
        "Enter Book ID, Title or Author: "
    ).strip()

    cursor.execute("""
    SELECT * FROM books
    WHERE book_id = ?
    OR title LIKE ?
    OR author LIKE ?
    """, (keyword, f"%{keyword}%", f"%{keyword}%"))

    records = cursor.fetchall()

    if records:
        for book in records:
            print("-" * 40)
            print("Book ID:", book[0])
            print("Title:", book[1])
            print("Author:", book[2])
            print("Publisher:", book[3])
            print("Total Quantity:", book[4])
            print("Available:", book[5])
    else:
        print("No matching book found.")


# Issue book
def issue_book():
    print("\n--- ISSUE BOOK ---")

    book_id = input("Enter Book ID: ").strip()
    student_usn = input("Enter Student USN: ").strip()
    student_name = input("Enter Student Name: ").strip()

    if not all([book_id, student_usn, student_name]):
        print("All fields are required.")
        return

    cursor.execute(
        "SELECT available FROM books WHERE book_id = ?",
        (book_id,)
    )

    book = cursor.fetchone()

    if book is None:
        print("Book not found.")
        return

    if book[0] <= 0:
        print("Book is currently unavailable.")
        return

    cursor.execute("""
    INSERT INTO issued_books
    (book_id, student_usn, student_name, issue_date)
    VALUES (?, ?, ?, ?)
    """, (book_id, student_usn, student_name,
          str(date.today())))

    cursor.execute("""
    UPDATE books
    SET available = available - 1
    WHERE book_id = ?
    """, (book_id,))

    conn.commit()
    print("Book issued successfully!")


# Return book
def return_book():
    print("\n--- RETURN BOOK ---")

    issue_id = input("Enter Issue ID: ").strip()

    cursor.execute("""
    SELECT book_id FROM issued_books
    WHERE issue_id = ? AND return_date IS NULL
    """, (issue_id,))

    issue = cursor.fetchone()

    if issue is None:
        print("Active issue record not found.")
        return

    book_id = issue[0]

    cursor.execute("""
    UPDATE issued_books
    SET return_date = ?
    WHERE issue_id = ?
    """, (str(date.today()), issue_id))

    cursor.execute("""
    UPDATE books
    SET available = available + 1
    WHERE book_id = ?
    """, (book_id,))

    conn.commit()
    print("Book returned successfully!")


# View issued books
def view_issued_books():
    print("\n--- ISSUED BOOK RECORDS ---")

    cursor.execute("""
    SELECT issue_id, book_id, student_usn,
           student_name, issue_date, return_date
    FROM issued_books
    ORDER BY issue_id
    """)

    records = cursor.fetchall()

    if not records:
        print("No issue records found.")
        return

    for record in records:
        print("-" * 50)
        print("Issue ID:", record[0])
        print("Book ID:", record[1])
        print("Student USN:", record[2])
        print("Student Name:", record[3])
        print("Issue Date:", record[4])
        print("Return Date:", record[5] or "Not returned")


# Main menu
def main():
    while True:
        print("\n========== LIBRARY MANAGEMENT SYSTEM ==========")
        print("1. Add Book")
        print("2. View Books")
        print("3. Update Book")
        print("4. Delete Book")
        print("5. Search Book")
        print("6. Issue Book")
        print("7. Return Book")
        print("8. View Issued Books")
        print("9. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_book()
        elif choice == "2":
            view_books()
        elif choice == "3":
            update_book()
        elif choice == "4":
            delete_book()
        elif choice == "5":
            search_book()
        elif choice == "6":
            issue_book()
        elif choice == "7":
            return_book()
        elif choice == "8":
            view_issued_books()
        elif choice == "9":
            print("Exiting Library Management System.")
            break
        else:
            print("Invalid choice. Please try again.")

    conn.close()


if __name__ == "__main__":
    main()
