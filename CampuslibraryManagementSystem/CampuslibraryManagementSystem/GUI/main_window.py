from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QLineEdit, QMessageBox,
    QFormLayout, QDialog, QComboBox, QSpinBox,
    QDateEdit, QGroupBox
)
from PyQt6.QtCore import QDate

from database.library_db import LibraryDB


# ==================================================
# PROFESSIONAL APPLICATION DESIGN
# ==================================================

APP_STYLE = """
QMainWindow, QWidget {
    background-color: #EAF0F7;
    color: #24364B;
    font-family: Arial;
    font-size: 10pt;
}

QTabWidget::pane {
    border: 1px solid #D1DCE8;
    background-color: #FFFFFF;
    border-radius: 8px;
}

QTabBar::tab {
    background-color: #DCE5EF;
    color: #24364B;
    padding: 12px 25px;
    margin-right: 3px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}

QTabBar::tab:selected {
    background-color: #14243A;
    color: white;
}

QPushButton {
    background-color: #2878D0;
    color: white;
    border: none;
    border-radius: 5px;
    padding: 10px 15px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #185DAA;
}

QLineEdit, QSpinBox, QComboBox, QDateEdit {
    background-color: white;
    color: #24364B;
    border: 1px solid #C7D3E0;
    border-radius: 5px;
    padding: 8px;
}

QTableWidget {
    background-color: white;
    alternate-background-color: #F1F5FA;
    color: #24364B;
    gridline-color: #DCE5EF;
    border: 1px solid #D1DCE8;
    border-radius: 6px;
    selection-background-color: #D5E7FA;
    selection-color: #14243A;
}

QHeaderView::section {
    background-color: #14243A;
    color: white;
    padding: 10px;
    border: none;
    font-weight: bold;
}

QLabel {
    color: #14243A;
    font-weight: bold;
}

QGroupBox {
    background-color: white;
    border: 1px solid #D1DCE8;
    border-radius: 7px;
    margin-top: 15px;
    padding: 12px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 5px;
    color: #2878D0;
}

QMessageBox {
    background-color: #EAF0F7;
}
"""


# ==================================================
# BOOK DIALOG
# ==================================================

class BookDialog(QDialog):

    def __init__(self, db, book_data=None):
        super().__init__()

        self.db = db
        self.book_data = book_data

        self.setWindowTitle(
            "Edit Book" if book_data else "Add New Book"
        )
        self.setMinimumWidth(400)

        layout = QFormLayout()

        self.isbn_input = QLineEdit()
        self.title_input = QLineEdit()
        self.author_input = QLineEdit()
        self.publisher_input = QLineEdit()

        self.year_input = QSpinBox()
        self.year_input.setRange(1000, 2100)
        self.year_input.setValue(2026)

        self.category_input = QComboBox()
        self.load_categories()

        self.copies_input = QSpinBox()
        self.copies_input.setRange(1, 1000)

        layout.addRow("ISBN:", self.isbn_input)
        layout.addRow("Book Title:", self.title_input)
        layout.addRow("Author:", self.author_input)
        layout.addRow("Publisher:", self.publisher_input)
        layout.addRow("Publication Year:", self.year_input)
        layout.addRow("Category:", self.category_input)
        layout.addRow("Total Copies:", self.copies_input)

        save_button = QPushButton(
            "Update Book" if book_data else "Save Book"
        )
        save_button.clicked.connect(self.save_book)

        layout.addRow(save_button)
        self.setLayout(layout)

        if book_data:
            self.fill_book_details()
        else:
            self.copies_input.setValue(1)

    def load_categories(self):

        cursor = self.db.connection.cursor()

        try:
            cursor.execute("""
                SELECT category_id, category_name
                FROM categories
                ORDER BY category_name;
            """)

            for category_id, name in cursor.fetchall():
                self.category_input.addItem(name, category_id)

        finally:
            cursor.close()

    def fill_book_details(self):

        data = self.book_data

        self.isbn_input.setText(str(data[1]))
        self.title_input.setText(str(data[2]))
        self.author_input.setText(str(data[3]))
        self.publisher_input.setText(str(data[4]))
        self.year_input.setValue(data[5])
        self.copies_input.setValue(data[7])

        index = self.category_input.findData(data[6])

        if index >= 0:
            self.category_input.setCurrentIndex(index)

    def save_book(self):

        isbn = self.isbn_input.text().strip()
        title = self.title_input.text().strip()
        author = self.author_input.text().strip()
        publisher = self.publisher_input.text().strip()

        if not isbn or not title or not author:
            QMessageBox.warning(
                self, "Missing Information",
                "ISBN, title and author are required."
            )
            return

        if self.category_input.currentIndex() < 0:
            QMessageBox.warning(
                self, "Missing Category",
                "Please select a category."
            )
            return

        values = (
            isbn, title, author, publisher,
            self.year_input.value(),
            self.category_input.currentData(),
            self.copies_input.value()
        )

        cursor = self.db.connection.cursor()

        try:

            if self.book_data:

                book_id = self.book_data[0]

                cursor.execute("""
                    SELECT total_copies, available_copies
                    FROM books
                    WHERE book_id = %s
                    FOR UPDATE;
                """, (book_id,))

                result = cursor.fetchone()

                if result is None:
                    raise Exception("Book not found.")

                old_total, available = result
                borrowed = old_total - available
                new_total = self.copies_input.value()

                if new_total < borrowed:
                    QMessageBox.warning(
                        self, "Invalid Copies",
                        "Total copies cannot be less than "
                        "the number of borrowed copies."
                    )
                    self.db.connection.rollback()
                    return

                cursor.execute("""
                    UPDATE books
                    SET isbn = %s,
                        title = %s,
                        author = %s,
                        publisher = %s,
                        publication_year = %s,
                        category_id = %s,
                        total_copies = %s,
                        available_copies = %s
                    WHERE book_id = %s;
                """, (
                    *values,
                    new_total - borrowed,
                    book_id
                ))

                message = "Book updated successfully!"

            else:

                cursor.execute("""
                    INSERT INTO books
                    (isbn, title, author, publisher,
                     publication_year, category_id,
                     total_copies, available_copies)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                """, (*values, values[6]))

                message = "Book added successfully!"

            self.db.connection.commit()

            QMessageBox.information(
                self, "Success", message
            )

            self.accept()

        except Exception as e:

            self.db.connection.rollback()

            QMessageBox.critical(
                self, "Database Error", str(e)
            )

        finally:
            cursor.close()


# ==================================================
# STUDENT DIALOG
# ==================================================

class StudentDialog(QDialog):

    def __init__(self, db, student_data=None):
        super().__init__()

        self.db = db
        self.student_data = student_data

        self.setWindowTitle(
            "Edit Student" if student_data else "Add New Student"
        )
        self.setMinimumWidth(400)

        layout = QFormLayout()

        self.number_input = QLineEdit()
        self.first_name_input = QLineEdit()
        self.last_name_input = QLineEdit()

        self.gender_input = QComboBox()
        self.gender_input.addItems([
            "Male", "Female", "Other"
        ])

        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.department_input = QLineEdit()

        layout.addRow("Student Number:", self.number_input)
        layout.addRow("First Name:", self.first_name_input)
        layout.addRow("Last Name:", self.last_name_input)
        layout.addRow("Gender:", self.gender_input)
        layout.addRow("Email:", self.email_input)
        layout.addRow("Phone:", self.phone_input)
        layout.addRow("Department:", self.department_input)

        save_button = QPushButton(
            "Update Student" if student_data else "Save Student"
        )

        save_button.clicked.connect(self.save_student)

        layout.addRow(save_button)
        self.setLayout(layout)

        if student_data:
            self.fill_student_details()

    def fill_student_details(self):

        data = self.student_data

        self.number_input.setText(str(data[1]))
        self.first_name_input.setText(str(data[2]))
        self.last_name_input.setText(str(data[3]))

        index = self.gender_input.findText(str(data[4]))

        if index >= 0:
            self.gender_input.setCurrentIndex(index)

        self.email_input.setText(str(data[5]))
        self.phone_input.setText(str(data[6]))
        self.department_input.setText(str(data[7]))

    def save_student(self):

        student_number = self.number_input.text().strip()
        first_name = self.first_name_input.text().strip()
        last_name = self.last_name_input.text().strip()
        gender = self.gender_input.currentText()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        department = self.department_input.text().strip()

        if not all([
            student_number, first_name, last_name,
            email, phone, department
        ]):
            QMessageBox.warning(
                self, "Missing Information",
                "Please complete all student fields."
            )
            return

        cursor = self.db.connection.cursor()

        try:

            if self.student_data:

                student_id = self.student_data[0]

                cursor.execute("""
                    UPDATE students
                    SET student_number = %s,
                        first_name = %s,
                        last_name = %s,
                        gender = %s,
                        email = %s,
                        phone = %s,
                        department = %s
                    WHERE student_id = %s;
                """, (
                    student_number, first_name,
                    last_name, gender, email,
                    phone, department, student_id
                ))

                message = "Student updated successfully!"

            else:

                cursor.execute("""
                    INSERT INTO students
                    (student_number, first_name, last_name,
                     gender, email, phone, department,
                     registration_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s,
                            CURRENT_DATE);
                """, (
                    student_number, first_name,
                    last_name, gender, email,
                    phone, department
                ))

                message = "Student added successfully!"

            self.db.connection.commit()

            QMessageBox.information(
                self, "Success", message
            )

            self.accept()

        except Exception as e:

            self.db.connection.rollback()

            QMessageBox.critical(
                self, "Database Error", str(e)
            )

        finally:
            cursor.close()


# ==================================================
# MAIN WINDOW
# ==================================================

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.db = LibraryDB()

        self.setWindowTitle(
            "Campus Library Management System"
        )
        self.setMinimumSize(1100, 700)

        # Apply professional design
        self.setStyleSheet(APP_STYLE)

        self.tabs = QTabWidget()

        self.create_books_tab()
        self.create_students_tab()
        self.create_borrowings_tab()

        self.setCentralWidget(self.tabs)

        self.load_books()
        self.load_students()
        self.load_borrowings()

    # ==================================================
    # BOOK MANAGEMENT
    # ==================================================

    def create_books_tab(self):

        page = QWidget()
        layout = QVBoxLayout()

        layout.addWidget(QLabel("BOOK MANAGEMENT"))

        buttons = QHBoxLayout()

        self.book_search_input = QLineEdit()
        self.book_search_input.setPlaceholderText(
            "Search by title or author..."
        )
        self.book_search_input.textChanged.connect(
            self.search_books
        )

        buttons.addWidget(self.book_search_input)

        add_button = QPushButton("Add New Book")
        add_button.clicked.connect(self.open_add_book)
        buttons.addWidget(add_button)

        edit_button = QPushButton("Edit Selected Book")
        edit_button.clicked.connect(self.edit_book)
        buttons.addWidget(edit_button)

        delete_button = QPushButton("Delete Selected Book")
        delete_button.clicked.connect(self.delete_book)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

        self.books_table = QTableWidget()
        self.books_table.setColumnCount(6)

        self.books_table.setHorizontalHeaderLabels([
            "Book ID", "Title", "Author",
            "ISBN", "Total Copies", "Available Copies"
        ])

        self.books_table.setAlternatingRowColors(True)
        self.books_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.books_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        layout.addWidget(self.books_table)

        page.setLayout(layout)
        self.tabs.addTab(page, "Books")

    def load_books(self):

        books = self.db.get_all_books()

        self.books_table.setRowCount(0)

        for row, book in enumerate(books):

            self.books_table.insertRow(row)

            for column, value in enumerate(book):

                self.books_table.setItem(
                    row, column,
                    QTableWidgetItem(str(value))
                )

        self.books_table.resizeColumnsToContents()

    def search_books(self):

        search = self.book_search_input.text().lower()

        for row in range(self.books_table.rowCount()):

            title = self.books_table.item(row, 1).text().lower()
            author = self.books_table.item(row, 2).text().lower()

            self.books_table.setRowHidden(
                row,
                search not in title and search not in author
            )

    def get_selected_book_id(self):

        row = self.books_table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "No Selection",
                "Please select a book first."
            )
            return None

        return int(self.books_table.item(row, 0).text())

    def open_add_book(self):

        dialog = BookDialog(self.db)

        if dialog.exec():
            self.load_books()

    def edit_book(self):

        book_id = self.get_selected_book_id()

        if book_id is None:
            return

        cursor = self.db.connection.cursor()

        try:
            cursor.execute("""
                SELECT book_id, isbn, title, author,
                       publisher, publication_year,
                       category_id, total_copies
                FROM books
                WHERE book_id = %s;
            """, (book_id,))

            book_data = cursor.fetchone()

        finally:
            cursor.close()

        if book_data:

            dialog = BookDialog(self.db, book_data)

            if dialog.exec():
                self.load_books()

    def delete_book(self):

        book_id = self.get_selected_book_id()

        if book_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deletion",
            "Are you sure you want to delete this book?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        cursor = self.db.connection.cursor()

        try:

            cursor.execute("""
                DELETE FROM books
                WHERE book_id = %s;
            """, (book_id,))

            self.db.connection.commit()

            QMessageBox.information(
                self, "Success",
                "Book deleted successfully!"
            )

            self.load_books()

        except Exception:

            self.db.connection.rollback()

            QMessageBox.warning(
                self, "Cannot Delete",
                "This book has borrowing records "
                "and cannot be deleted."
            )

        finally:
            cursor.close()

    # ==================================================
    # STUDENT MANAGEMENT
    # ==================================================

    def create_students_tab(self):

        page = QWidget()
        layout = QVBoxLayout()

        layout.addWidget(QLabel("STUDENT MANAGEMENT"))

        buttons = QHBoxLayout()

        self.student_search_input = QLineEdit()
        self.student_search_input.setPlaceholderText(
            "Search by student number, name or department..."
        )
        self.student_search_input.textChanged.connect(
            self.search_students
        )

        buttons.addWidget(self.student_search_input)

        add_button = QPushButton("Add New Student")
        add_button.clicked.connect(self.open_add_student)
        buttons.addWidget(add_button)

        edit_button = QPushButton("Edit Selected Student")
        edit_button.clicked.connect(self.edit_student)
        buttons.addWidget(edit_button)

        delete_button = QPushButton("Delete Selected Student")
        delete_button.clicked.connect(self.delete_student)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

        self.students_table = QTableWidget()
        self.students_table.setColumnCount(8)

        self.students_table.setHorizontalHeaderLabels([
            "Student ID", "Student Number",
            "First Name", "Last Name",
            "Gender", "Email", "Phone", "Department"
        ])

        self.students_table.setAlternatingRowColors(True)
        self.students_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.students_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        layout.addWidget(self.students_table)

        page.setLayout(layout)
        self.tabs.addTab(page, "Students")

    def load_students(self):

        cursor = self.db.connection.cursor()

        try:
            cursor.execute("""
                SELECT student_id, student_number,
                       first_name, last_name, gender,
                       email, phone, department
                FROM students
                ORDER BY student_id;
            """)

            students = cursor.fetchall()

            self.students_table.setRowCount(0)

            for row, student in enumerate(students):

                self.students_table.insertRow(row)

                for column, value in enumerate(student):

                    display = "" if value is None else str(value)

                    self.students_table.setItem(
                        row, column,
                        QTableWidgetItem(display)
                    )

            self.students_table.resizeColumnsToContents()

        finally:
            cursor.close()

    def search_students(self):

        search = self.student_search_input.text().lower()

        for row in range(self.students_table.rowCount()):

            values = []

            for column in range(1, 8):
                item = self.students_table.item(row, column)
                values.append(item.text().lower())

            match = any(search in value for value in values)

            self.students_table.setRowHidden(row, not match)

    def get_selected_student_id(self):

        row = self.students_table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "No Selection",
                "Please select a student first."
            )
            return None

        return int(
            self.students_table.item(row, 0).text()
        )

    def open_add_student(self):

        dialog = StudentDialog(self.db)

        if dialog.exec():
            self.load_students()

    def edit_student(self):

        student_id = self.get_selected_student_id()

        if student_id is None:
            return

        cursor = self.db.connection.cursor()

        try:
            cursor.execute("""
                SELECT student_id, student_number,
                       first_name, last_name, gender,
                       email, phone, department
                FROM students
                WHERE student_id = %s;
            """, (student_id,))

            student_data = cursor.fetchone()

        finally:
            cursor.close()

        if student_data:

            dialog = StudentDialog(self.db, student_data)

            if dialog.exec():
                self.load_students()

    def delete_student(self):

        student_id = self.get_selected_student_id()

        if student_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deletion",
            "Are you sure you want to delete this student?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        cursor = self.db.connection.cursor()

        try:

            cursor.execute("""
                DELETE FROM students
                WHERE student_id = %s;
            """, (student_id,))

            self.db.connection.commit()

            QMessageBox.information(
                self, "Success",
                "Student deleted successfully!"
            )

            self.load_students()

        except Exception:

            self.db.connection.rollback()

            QMessageBox.warning(
                self, "Cannot Delete",
                "This student has borrowing records "
                "and cannot be deleted."
            )

        finally:
            cursor.close()

    # ==================================================
    # BORROWING AND RETURNING
    # ==================================================

    def create_borrowings_tab(self):

        page = QWidget()
        layout = QVBoxLayout()

        layout.addWidget(
            QLabel("BOOK BORROWING AND RETURNING")
        )

        self.borrowings_table = QTableWidget()
        self.borrowings_table.setColumnCount(8)

        self.borrowings_table.setHorizontalHeaderLabels([
            "Borrowing ID", "Student Name", "Book Title",
            "Librarian", "Borrow Date", "Due Date",
            "Return Date", "Status"
        ])

        self.borrowings_table.setAlternatingRowColors(True)
        self.borrowings_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.borrowings_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        layout.addWidget(self.borrowings_table)

        group = QGroupBox("Borrow a Book")
        form = QFormLayout()

        self.student_id_input = QSpinBox()
        self.student_id_input.setRange(1, 100000)

        self.book_id_input = QSpinBox()
        self.book_id_input.setRange(1, 100000)

        self.librarian_id_input = QSpinBox()
        self.librarian_id_input.setRange(1, 100000)

        self.due_date_input = QDateEdit()
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setMinimumDate(
            QDate.currentDate().addDays(1)
        )
        self.due_date_input.setDate(
            QDate.currentDate().addDays(14)
        )

        form.addRow("Student ID:", self.student_id_input)
        form.addRow("Book ID:", self.book_id_input)
        form.addRow("Librarian ID:", self.librarian_id_input)
        form.addRow("Due Date:", self.due_date_input)

        group.setLayout(form)
        layout.addWidget(group)

        buttons = QHBoxLayout()

        borrow_button = QPushButton("Borrow Book")
        borrow_button.clicked.connect(
            self.borrow_selected_book
        )

        return_button = QPushButton("Return Selected Book")
        return_button.clicked.connect(
            self.return_selected_book
        )

        buttons.addWidget(borrow_button)
        buttons.addWidget(return_button)

        layout.addLayout(buttons)

        page.setLayout(layout)
        self.tabs.addTab(page, "Borrowings")

    def load_borrowings(self):

        borrowings = self.db.get_all_borrowings()

        self.borrowings_table.setRowCount(0)

        for row, borrowing in enumerate(borrowings):

            self.borrowings_table.insertRow(row)

            for column, value in enumerate(borrowing):

                display = "" if value is None else str(value)

                self.borrowings_table.setItem(
                    row, column,
                    QTableWidgetItem(display)
                )

        self.borrowings_table.resizeColumnsToContents()

    def borrow_selected_book(self):

        success = self.db.borrow_book(
            self.student_id_input.value(),
            self.book_id_input.value(),
            self.librarian_id_input.value(),
            self.due_date_input.date().toString("yyyy-MM-dd")
        )

        if success:

            QMessageBox.information(
                self, "Success",
                "Book borrowed successfully!"
            )

            self.load_books()
            self.load_borrowings()

        else:

            QMessageBox.warning(
                self, "Borrowing Failed",
                "Check the IDs and book availability."
            )

    def return_selected_book(self):

        row = self.borrowings_table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "No Selection",
                "Please select a borrowing record first."
            )
            return

        borrowing_id = int(
            self.borrowings_table.item(row, 0).text()
        )

        success = self.db.return_book(borrowing_id)

        if success:

            QMessageBox.information(
                self, "Success",
                "Book returned successfully!"
            )

            self.load_borrowings()
            self.load_books()

        else:

            QMessageBox.warning(
                self, "Return Failed",
                "This book may already have been returned."
            )

    # ==================================================
    # CLOSE APPLICATION
    # ==================================================

    def closeEvent(self, event):

        if self.db:
            self.db.close_connection()

        event.accept()