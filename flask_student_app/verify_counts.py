import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student

with app.app_context():
    # Count total students
    total = Student.query.count()
    print(f'Total students: {total}')

    # Count by degree
    degrees = ['BA', 'BCA', 'BCOM', 'BSC', 'BBA']
    for degree in degrees:
        count = Student.query.filter_by(degree=degree).count()
        pass_count = Student.query.filter_by(degree=degree, result='Pass').count()
        fail_count = Student.query.filter_by(degree=degree, result='Fail').count()
        print(f'{degree}: {count} total ({pass_count} Pass, {fail_count} Fail)')

    # Overall Pass/Fail counts
    pass_total = Student.query.filter_by(result='Pass').count()
    fail_total = Student.query.filter_by(result='Fail').count()
    print(f'\nOverall: {pass_total} Pass, {fail_total} Fail')