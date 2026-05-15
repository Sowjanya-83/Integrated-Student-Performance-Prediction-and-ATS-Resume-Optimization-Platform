"""
Script to ensure each semester has both pass and fail students (roughly 20 pass, 5 fail)
"""
import sys
import os
import random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
from degrees import DEGREE_ORDER

def ensure_pass_fail_mix():
    """Ensure each semester has approximately 20 pass and 5 fail students"""
    with app.app_context():
        for degree in DEGREE_ORDER:
            for semester in range(1, 7):
                semester_str = str(semester)

                # Get all students for this degree/semester
                students = Student.query.filter_by(degree=degree, semester=semester_str).all()

                # Count current pass/fail
                pass_students = [s for s in students if s.result == 'Pass']
                fail_students = [s for s in students if s.result == 'Fail']

                print(f"{degree} Sem {semester}: {len(pass_students)} pass, {len(fail_students)} fail")

                # If we need more fail students, convert some pass students to fail
                target_fail = 5
                if len(fail_students) < target_fail:
                    students_to_fail = target_fail - len(fail_students)

                    # Randomly select pass students to convert to fail
                    candidates = pass_students[:]
                    random.shuffle(candidates)
                    to_convert = candidates[:students_to_fail]

                    for student in to_convert:
                        # Set percentage to failing range (35-49)
                        student.percentage = round(random.uniform(35, 49), 1)
                        student.result = 'Fail'

                        # Update marks to reflect lower percentage
                        if student.marks:
                            marks_dict = student.marks
                            subjects = list(marks_dict.keys())
                            # Lower some subject marks
                            for subject in subjects[:3]:  # Lower first 3 subjects
                                if not subject.startswith('1st_Internal') and not subject.startswith('2nd_Internal'):
                                    marks_dict[subject] = round(random.uniform(35, 49), 0)
                            student.marks = marks_dict

                    print(f"   → Converted {len(to_convert)} students to fail")

        db.session.commit()
        print("\n✅ Updated student results to ensure pass/fail mix!")

        # Verify final distribution
        print("\n📊 Final pass/fail distribution:")
        from sqlalchemy import func
        results = db.session.query(
            Student.degree,
            Student.semester,
            func.sum(Student.query.filter_by(result='Pass').count()),
            func.sum(Student.query.filter_by(result='Fail').count())
        ).group_by(Student.degree, Student.semester).order_by(Student.degree, Student.semester).all()

        for degree, semester, pass_count, fail_count in results:
            print(f"   {degree} Sem {semester}: {pass_count} pass, {fail_count} fail")

if __name__ == '__main__':
    ensure_pass_fail_mix()