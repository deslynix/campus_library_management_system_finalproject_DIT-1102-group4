class Borrowing:

    def __init__(self, student_id, book_id, librarian_id,
                 borrow_date, due_date, return_date=None,
                 status="Borrowed"):

        self.student_id = student_id
        self.book_id = book_id
        self.librarian_id = librarian_id
        self.borrow_date = borrow_date
        self.due_date = due_date
        self.return_date = return_date
        self.status = status

    def return_book(self):
        self.status = "Returned"