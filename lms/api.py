import frappe
from frappe import _


@frappe.whitelist()
def get_questions_for_assessment(assessment_id):
    doc = frappe.get_doc('Assessment', assessment_id)
    return {
        "question": doc.question,
        "option_1": doc.option_1,
        "option_2": doc.option_2
    }



