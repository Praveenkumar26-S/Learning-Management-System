frappe.ui.form.on('Enrollment', {
    refresh(frm) {
        if (frm.doc.status === 'Enrolled') {
            frm.add_custom_button(__('Mark as Completed'), function () {
                frappe.call({
                    method: 'lms.lms.doctype.enrollment.enrollment.mark_course_complete',
                    args: {
                        student_id: frm.doc.student,
                        course_id: frm.doc.course
                    },
                    callback: function (r) {
                        if (r.message) {
                            frappe.msgprint(__(r.message.message));
                            if (r.message.status) {
                                frm.reload_doc();
                            }
                        }
                    }
                });
            }).addClass("btn-primary");
        }
    },

    student(frm) {
        if (frm.doc.student) {
            frappe.db.get_doc('Student', frm.doc.student).then(student => {
                if (student.email && frm.fields_dict.student_email) {
                    frm.set_value('student_email', student.email);
                }
            });
        }
    }
});
