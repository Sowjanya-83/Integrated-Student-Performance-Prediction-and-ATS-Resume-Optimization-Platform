"""
Script to limit each semester to 25 students, keeping both pass and fail students
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
from degrees import DEGREE_ORDER

def limit_semester_students():
    """Limit each degree/semester combination to 25 students"""
    with app.app_context():
        total_removed = 0

        for degree in DEGREE_ORDER:
            for semester in range(1, 7):
                semester_str = str(semester)

                # Get all students for this degree/semester
                students = Student.query.filter_by(degree=degree, semester=semester_str).order_by(Student.name).all()

                if len(students) <= 25:
                    print(f"✅ {degree} Sem {semester}: Already {len(students)} students (≤25, skipping)")
                    continue

                # Keep only first 25 students (alphabetically sorted)
                students_to_keep = students[:25]
                students_to_remove = students[25:]

                # Count pass/fail in kept students
                pass_count = len([s for s in students_to_keep if s.result == 'Pass'])
                fail_count = len([s for s in students_to_keep if s.result == 'Fail'])

                print(f"📝 {degree} Sem {semester}: Keeping 25 students (Pass: {pass_count}, Fail: {fail_count}), removing {len(students_to_remove)}")

                # Remove excess students
                for student in students_to_remove:
                    db.session.delete(student)
                    total_removed += 1

        db.session.commit()
        print(f"\n✅ Successfully limited all semesters to 25 students!")
        print(f"   Total students removed: {total_removed}")

        # Verify final counts
        print("\n📊 Final student counts per degree/semester:")
        from sqlalchemy import func
        results = db.session.query(
            Student.degree,
            Student.semester,
            func.count(Student.id)
        ).group_by(Student.degree, Student.semester).order_by(Student.degree, Student.semester).all()

        for degree, semester, count in results:
            print(f"   {degree} Sem {semester}: {count} students")

if __name__ == '__main__':
    limit_semester_students()