import os
import sys

root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(root, 'flask_student_app', 'flask_student_app'))

from app import app
from models.student import Student

with app.app_context():
    s = Student.query.order_by(Student.id.desc()).first()
    print('Student', s.name, s.degree, s.semester)
    print('Marks:', s.marks)
