import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))
from app import app
from models.student import Student
with app.app_context():
    rows = Student.query.filter_by(degree='BA').order_by(Student.id).all()
    for r in rows[-20:]:
        print(r.id, r.name, r.enrollment_number, r.semester, r.grade, r.result)
