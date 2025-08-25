import frappe
from frappe.model.document import Document

class Enrollment(Document):
    def validate(self):
        course = frappe.get_doc("Course", self.course)
        current_enrollments = frappe.db.count(
            "Enrollment",
            {
                "course": self.course,
                "status": ["not in", ["Dropped"]]
            }
        )

        if current_enrollments >= course.capacity:
            frappe.throw("Course has reached its maximum capacity.")


def send_enrollment_email(doc, method):
    student = frappe.get_doc("Student", doc.student)
    frappe.sendmail(
        recipients=[student.email],
        subject="Enrollment Confirmation",
        message=f"""
        Dear {student.full_name},<br><br>
        You have successfully enrolled in the course <b>{doc.course}</b>.<br><br>
        Thank you,<br>LMS Team
        """
    )


def send_completion_certificate(enrollment):
    pdf = frappe.get_print(
        doctype="Enrollment",
        name=enrollment.name,
        print_format="Course Completion Certificate",
        as_pdf=True
    )
    student = frappe.get_doc("Student", enrollment.student)

    frappe.sendmail(
        recipients=[student.email],
        subject="Congratulations! Your Course Completion Certificate",
        message=f"""
        Dear {student.full_name},<br><br>
        Congratulations on completing the course <b>{enrollment.course}</b>! 🎉<br><br>
        Please find your certificate attached.<br><br>
        Best regards,<br>LMS Team
        """,
        attachments=[{
            "fname": f"Certificate - {enrollment.course}.pdf",
            "fcontent": pdf
        }]
    )

@frappe.whitelist()
def mark_course_complete(student_id, course_id):

    assessment_done = frappe.db.exists(
        "Sample",
        {
            "student": student_id,
            "course": course_id,
            "status": "Completed"  
        }
    )
  
    if not assessment_done:
        return {
            "status": False,
            "message": "Assessment not completed for this course."
        }

    score = frappe.db.get_value(
        "Sample",
        {"student": student_id, "course": course_id},
        "marks"
    )

    enrollment_name = frappe.db.get_value(
        "Enrollment",
        {"student": student_id, "course": course_id}
    )

    if not enrollment_name:
        return {
            "status": False,
            "message": "Enrollment not found."
        }

    enrollment = frappe.get_doc("Enrollment", enrollment_name)

    if enrollment.status != "Completed":
        enrollment.progress = 100
        enrollment.status = "Completed"
        enrollment.save(ignore_permissions=True)
        frappe.db.commit()

        send_assessment_score_email(student_id, course_id, score)
        send_completion_certificate(enrollment)


        return {
            "status": True,
            "message": "Course marked as completed and certificate sent."
        }
    else:
        return {
            "status": False,
            "message": "Course already marked as completed."
        }
    

def send_assessment_score_email(student_id, course_id, score):
    student = frappe.get_doc("Student", student_id)
    course = frappe.get_doc("Course", course_id)

    frappe.sendmail(
        recipients=[student.email],
        subject="Your Assessment Score",
        message=f"""
        Dear {student.full_name},<br><br>
        Your assessment for the course <b>{course.course_name}</b> has been graded.<br>
        Your score: <b>{score}</b><br><br>
        Thank you for your participation!<br><br>
        Best regards,<br>LMS Team
        """
    )
