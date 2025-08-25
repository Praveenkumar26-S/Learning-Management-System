import frappe
from frappe.utils import today, add_days

def send_weekly_assessment_reminders():
    upcoming = frappe.get_all("Assessment", filters={
        "due_date": [">=", today()],
        "due_date": ["<=", add_days(today(), 7)]
    }, fields=["name", "course", "due_date"])

    for a in upcoming:
        enrollments = frappe.get_all("Enrollment", filters={"course": a.course}, fields=["student"])
        for e in enrollments:
            student = frappe.get_doc("Student", e.student)
            frappe.sendmail(
                recipients=[student.email],
                subject=f"Upcoming Assessment Reminder: {a.name}",
                message=f"""
                Dear {student.full_name},<br><br>
                Please note that your assessment <b>{a.name}</b> for course <b>{a.course}</b> is due on <b>{a.due_date}</b>.<br><br>
                LMS Team
                """
            )
