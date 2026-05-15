"""
Update BCA Semester 1 enrollment numbers in alphabetical order.

Sem 1: BCA101, BCA102, BCA103, ...
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student


def update_bca_sem1_enrollment():
    with app.app_context():
        students = Student.query.filter_by(degree='BCA', semester='1').order_by(Student.name).all()
        print(f"Found {len(students)} BCA Sem 1 students")
        if not students:
            print("No BCA Sem 1 students found.")
            return

        for index, student in enumerate(students, start=1):
            student.enrollment_number = f"BCA{index+100:03d}"

        db.session.commit()
        print(f"✅ Updated {len(students)} BCA Sem 1 enrollments to alphabetical order")


if __name__ == '__main__':
    update_bca_sem1_enrollment()
