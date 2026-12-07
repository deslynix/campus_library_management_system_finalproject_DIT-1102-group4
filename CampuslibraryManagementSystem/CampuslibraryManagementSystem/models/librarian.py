from models.person import Person


class Librarian(Person):

    def __init__(self, employee_number, first_name, last_name,
                 email, phone, username):

        super().__init__(first_name, last_name, email, phone)

        self.employee_number = employee_number
        self.username = username

    def get_role(self):
        return "Librarian"