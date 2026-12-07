class Book:

    def __init__(self, isbn, title, author, publisher,
                 publication_year, category_id, total_copies,
                 available_copies):

        self.isbn = isbn
        self.title = title
        self.author = author
        self.publisher = publisher
        self.publication_year = publication_year
        self.category_id = category_id
        self.total_copies = total_copies
        self.available_copies = available_copies

    def is_available(self):
        return self.available_copies > 0