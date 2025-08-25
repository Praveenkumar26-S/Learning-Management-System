import frappe
from frappe.model.document import Document

class Sample(Document):
    def validate(self):
        if self.choose_answer and self.correct_answer:
            if self.choose_answer == self.correct_answer:
                self.result = "Correct"
                self.marks = 1
            else:
                self.result = "Incorrect"
                self.marks = 0