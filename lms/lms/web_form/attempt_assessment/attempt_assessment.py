import frappe

def get_context(context):
    context.assessments = frappe.get_all(
        "Assessment",
        fields=["name", "title"]
    )
    return context