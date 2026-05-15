import os
import sys
root = os.path.dirname(os.path.abspath(__file__))
app_dir = os.path.join(root, 'flask_student_app', 'flask_student_app')
os.chdir(app_dir)
sys.path.insert(0, app_dir)

from app import app, db
from models.student import Student

with app.test_client() as client:
    with client.session_transaction() as sess:
        sess['logged_in'] = True
        sess['role'] = 'admin'

    data = {
        'name': 'Test Student',
        'degree': 'BSC',
        'semester': '3',
        'attendance': '95',
        'enrollment_number': 'TST001'
    }
    subjects = [
        'Microbiology', 'Genetics', 'Analytical Chemistry', 'Ecology', 'Biophysics'
    ]
    for subj in subjects:
        data[f'mark_{subj}'] = '88'

    response = client.post('/students/add', data=data, follow_redirects=True)
    print('Status code:', response.status_code)
    with app.app_context():
        student = Student.query.filter_by(enrollment_number='TST001').first()
        print('Student found:', bool(student))
        if student:
            print('Marks:', student.marks)
            print('Percentage:', student.percentage)
            print('Result:', student.result)
