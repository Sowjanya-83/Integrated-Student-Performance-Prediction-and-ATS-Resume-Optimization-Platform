"""
Script to set different numbers of fail students for each degree
"""
import sys
import os
import random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
from degrees import DEGREE_ORDER

# Different fail counts for each degree
FAIL_COUNTS = {
    "BA": 3,    # 3 fail students per semester
    "BCA": 5,   # 5 fail students per semester
    "BCOM": 4,  # 4 fail students per semester
    "BSC": 6,   # 6 fail students per semester
    "BBA": 2,   # 2 fail students per semester
}

def set_different_fail_counts():
    """Set different numbers of fail students for each degree"""
    with app.app_context():
        for degree in DEGREE_ORDER:
            fail_target = FAIL_COUNTS[degree]

            for semester in range(1, 7):
                semester_str = str(semester)

                # Get all students for this degree/semester
                students = Student.query.filter_by(degree=degree, semester=semester_str).all()

                # Count current pass/fail
                pass_students = [s for s in students if s.result == 'Pass']
                fail_students = [s for s in students if s.result == 'Fail']

                current_fail = len(fail_students)
                print(f"{degree} Sem {semester}: Currently {len(pass_students)} pass, {current_fail} fail")

                if current_fail < fail_target:
                    # Need to convert more pass students to fail
                    students_to_fail = fail_target - current_fail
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

                    print(f"   → Converted {len(to_convert)} more students to fail (target: {fail_target})")

                elif current_fail > fail_target:
                    # Need to convert some fail students back to pass
                    students_to_pass = current_fail - fail_target
                    candidates = fail_students[:]
                    random.shuffle(candidates)
                    to_convert = candidates[:students_to_pass]

                    for student in to_convert:
                        # Set percentage to passing range (50-85)
                        student.percentage = round(random.uniform(50, 85), 1)
                        student.result = 'Pass'

                        # Update marks to reflect higher percentage
                        if student.marks:
                            marks_dict = student.marks
                            subjects = list(marks_dict.keys())
                            # Raise some subject marks
                            for subject in subjects[:3]:  # Raise first 3 subjects
                                if not subject.startswith('1st_Internal') and not subject.startswith('2nd_Internal'):
                                    marks_dict[subject] = round(random.uniform(50, 85), 0)
                            student.marks = marks_dict

                    print(f"   → Converted {len(to_convert)} fail students back to pass (target: {fail_target})")

        db.session.commit()
        print("\n✅ Updated fail student counts for each degree!")

        # Verify final distribution
        print("\n📊 Final pass/fail distribution by degree:")
        for degree in DEGREE_ORDER:
            fail_target = FAIL_COUNTS[degree]
            total_pass = 0
            total_fail = 0

            for semester in range(1, 7):
                semester_str = str(semester)
                students = Student.query.filter_by(degree=degree, semester=semester_str).all()
                pass_count = len([s for s in students if s.result == 'Pass'])
                fail_count = len([s for s in students if s.result == 'Fail'])
                total_pass += pass_count
                total_fail += fail_count

            print(f"   {degree}: {total_pass} pass, {total_fail} fail (target: {fail_target} fail per semester)")

if __name__ == '__main__':
    set_different_fail_counts()