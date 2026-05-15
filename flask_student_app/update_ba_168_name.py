import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))
from app import app
from models import db
from models.student import Student

with app.app_context():
    student = Student.query.filter_by(degree='BA', enrollment_number='BA6168').first()
    if student:
        student.name = 'Aarav Sharma'
        student.grade = 'A'
        student.result = 'Pass'
        student.behavior_score = student.behavior_score or 90
        print('Updated:', student.id, student.enrollment_number, student.name, student.grade, student.result)
        db.session.add(student)
        db.session.commit()
    else:
        print('Student BA6168 not found')