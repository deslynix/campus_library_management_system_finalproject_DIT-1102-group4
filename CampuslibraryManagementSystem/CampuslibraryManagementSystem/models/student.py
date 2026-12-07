from models.person import Person


class Student(Person):

    def __init__(self, student_number, first_name, last_name,
                 gender, email, phone, department):

        super().__init__(first_name, last_name, email, phone)

        self.student_number = student_number
        self.gender = gender
        self.department = department

    def get_role(self):
        return "Student"