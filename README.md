# campus_library_management_system_finalproject_DIT-1102-group4
Campus Library Management System

1. Project Overview

The Campus Library Management System (CLMS) is a desktop-based application developed to help manage library activities within a campus environment.

The system provides a simple way to manage books, students, and borrowing records. It uses Python for application development, PyQt6 for the graphical user interface, and PostgreSQL for database management.

This project was developed as part of the Object-Oriented Programming (OOP) and Database Systems coursework.

2. Project Objectives

The main objectives are to:

- Digitize basic library management activities.
- Manage book and student records.
- Record book borrowing and returning.
- Maintain accurate book availability.
- Store library information in a relational database.
- Demonstrate object-oriented programming concepts.
- Integrate a Python desktop application with PostgreSQL.

3. Technologies Used

Technology| Purpose
Python| Application programming
PyQt6| Graphical user interface
PostgreSQL| Relational database
pgAdmin 4| Database administration
PyCharm| Development environment
GitHub| Project version control and collaboration

4. Main Features

- Add, edit, delete, and search book records.
- Add, edit, delete, and search student records.
- Record book borrowing transactions.
- Record returned books.
- Automatically update available book copies.
- Display borrowing records.
- Connect the desktop application to PostgreSQL.

5. Project Folder Structure

CampusLibraryManagementSystem/
│
├── database/
│   ├── connection.py
│   ├── library_db.py
│   └── __init__.py
│
├── models/
│   ├── person.py
│   ├── book.py
│   ├── student.py
│   ├── librarian.py
│   ├── borrowing.py
│   └── __init__.py
│
├── gui/
│   ├── main_window.py
│   └── __init__.py
│
├── main.py
├── README.md
└── requirements.txt

Note: The folder structure above describes the main application files. Additional SQL scripts, screenshots, and documentation can be added as the database project progresses.

6. OOP Concepts Applied

The project demonstrates the following object-oriented programming concepts:

- Classes and Objects: Classes such as Book, Student, Librarian, and Borrowing represent different entities in the system.
- Encapsulation: Related data and methods are organized within classes.
- Inheritance: Student and Librarian inherit common attributes and methods from the Person class.
- Polymorphism: Student and Librarian provide their own implementations of the "get_role()" method.
- Abstraction: The Person abstract class defines a common structure for its subclasses.

7. Database Design

The application uses PostgreSQL as its relational database management system.

The database is named:

"campus_library_db"

The main database tables are:

- "books"
- "students"
- "librarians"
- "borrowings"
- "categories"

The database uses primary keys and foreign keys to organize records and establish relationships between tables.

8. Installation and Setup

Requirements

Install the following software:

- Python 3
- PostgreSQL
- pgAdmin 4
- PyCharm or another Python IDE

Step 1: Clone or Download the Repository

Clone the project:

git clone YOUR_GITHUB_REPOSITORY_URL

Alternatively, download the repository as a ZIP file and extract it.

Step 2: Install Dependencies

Open the project terminal and run:

pip install PyQt6 psycopg2-binary

Step 3: Create the Database

Open pgAdmin 4 and create a PostgreSQL database named:

campus_library_db

Run the project's database SQL scripts to create the required tables and insert sample data. The scripts should be added to the repository before the project is shared.

Step 4: Configure Database Connection

Open:

"database/connection.py"

Configure the PostgreSQL connection using your own local database username and password.

Important: Never upload your actual database password to GitHub.

Step 5: Run the Application

Open the project in PyCharm and execute:

python main.py

9. Testing

The application has been tested for the following operations:

- Application launch and GUI display.
- Adding, editing, searching, and deleting books.
- Adding, editing, searching, and deleting students.
- Borrowing books.
- Returning borrowed books.
- Updating book availability after a return.

10. Project Team

This project was developed collaboratively by a group of three students.

Institution: [Insert Institution Name]

Faculty: Faculty of Information and Communication Technology

Academic Session: September 2026 – February 2027

Coursework: Object-Oriented Programming and Database Systems

11. Future Improvements

Possible future improvements include:

- User authentication and role-based access.
- Overdue book notifications.
- Fine calculation.
- Advanced search and reporting.
- Improved database security.
- Additional library management features.

12. Conclusion

The Campus Library Management System demonstrates how Python, object-oriented programming, PyQt6, and PostgreSQL can be integrated to develop a practical desktop application.

The project provides a foundation for managing campus library records and demonstrates the application of programming and relational database concepts in a real-world scenario.

---

Project: Campus Library Management System
Repository: GitHub
Language: Python
Database: PostgreSQL
