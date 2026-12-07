from .connection import connect_db


class LibraryDB:

    def __init__(self):
        self.connection = connect_db()

    # Retrieve all books
    def get_all_books(self):
        if self.connection:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT book_id, title, author, isbn,
                       total_copies, available_copies
                FROM books ORDER BY book_id;
            """)
            books = cursor.fetchall()
            cursor.close()
            return books
        return []

    # Retrieve all students
    def get_all_students(self):
        if self.connection:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT student_id, student_number,
                       first_name, last_name, email, department
                FROM students ORDER BY student_id;
            """)
            students = cursor.fetchall()
            cursor.close()
            return students
        return []

    # Retrieve borrowing records
    def get_all_borrowings(self):
        if self.connection:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT
                    b.borrowing_id,
                    s.first_name || ' ' || s.last_name,
                    bk.title,
                    l.first_name || ' ' || l.last_name,
                    b.borrow_date,
                    b.due_date,
                    b.return_date,
                    b.status
                FROM borrowings b
                JOIN students s ON b.student_id = s.student_id
                JOIN books bk ON b.book_id = bk.book_id
                JOIN librarians l ON b.librarian_id = l.librarian_id
                ORDER BY b.borrowing_id;
            """)
            borrowings = cursor.fetchall()
            cursor.close()
            return borrowings
        return []

    # Borrow a book
    def borrow_book(self, student_id, book_id, librarian_id, due_date):
        if not self.connection:
            return False

        cursor = self.connection.cursor()

        try:
            cursor.execute("""
                SELECT available_copies FROM books
                WHERE book_id = %s FOR UPDATE;
            """, (book_id,))

            result = cursor.fetchone()

            if result is None or result[0] <= 0:
                self.connection.rollback()
                return False

            cursor.execute("""
                INSERT INTO borrowings
                (student_id, book_id, librarian_id,
                 borrow_date, due_date, status)
                VALUES (%s, %s, %s, CURRENT_DATE, %s, 'Borrowed');
            """, (student_id, book_id, librarian_id, due_date))

            cursor.execute("""
                UPDATE books
                SET available_copies = available_copies - 1
                WHERE book_id = %s;
            """, (book_id,))

            self.connection.commit()
            return True

        except Exception as e:
            self.connection.rollback()
            print("Borrowing failed:", e)
            return False

        finally:
            cursor.close()

    # Return a borrowed book
    def return_book(self, borrowing_id):
        if not self.connection:
            return False

        cursor = self.connection.cursor()

        try:
            cursor.execute("""
                SELECT book_id, status
                FROM borrowings
                WHERE borrowing_id = %s
                FOR UPDATE;
            """, (borrowing_id,))

            result = cursor.fetchone()

            if result is None or result[1] != "Borrowed":
                self.connection.rollback()
                return False

            book_id = result[0]

            cursor.execute("""
                UPDATE borrowings
                SET return_date = CURRENT_DATE,
                    status = 'Returned'
                WHERE borrowing_id = %s;
            """, (borrowing_id,))

            cursor.execute("""
                UPDATE books
                SET available_copies = available_copies + 1
                WHERE book_id = %s;
            """, (book_id,))

            self.connection.commit()
            return True

        except Exception as e:
            self.connection.rollback()
            print("Return failed:", e)
            return False

        finally:
            cursor.close()

    # Close database connection
    def close_connection(self):
        if self.connection:
            self.connection.close()
            print("Database connection closed.")