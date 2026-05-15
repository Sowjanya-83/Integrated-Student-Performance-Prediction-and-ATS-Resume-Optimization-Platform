import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))
from app import app
from models.student import Student

with app.app_context():
    placeholders = Student.query.filter(Student.name.like('Student %')).all()
    print('placeholder count', len(placeholders))
    for s in placeholders[:50]:
        print(s.id, s.degree, repr(s.name), s.enrollment_number, s.grade, s.result)
    empties = Student.query.filter((Student.name == None) | (Student.name == '')).all()
    print('empty count', len(empties))
    for s in empties[:20]:
        print(s.id, s.degree, repr(s.name), s.enrollment_number, s.grade, s.result)
