"""
Script to update enrollment numbers to U05VC25BCA# format
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student

def update_enrollment_format():
    """Update all BCA Sem 1 students to U05VC25BCA# format"""
    with app.app_context():
        # Get all BCA Sem 1 students
        bca_students = Student.query.filter_by(degree='BCA', semester='1').all()

        print(f"🔄 Updating {len(bca_students)} BCA Semester 1 students to U05VC25BCA# format...")
        print(f"   • Current format: 4UV25S#")
        print(f"   • New format: U05VC25BCA# (continuous numbering)\n")

        try:
            for index, student in enumerate(bca_students, 1):
                # Create new enrollment format: U05VC25BCA1, U05VC25BCA2, etc.
                new_enrollment = f"U05VC25BCA{index}"

                old_enrollment = student.enrollment_number
                student.enrollment_number = new_enrollment

                if index <= 10:  # Show first 10 examples
                    print(f"   ✓ {old_enrollment} → {new_enrollment}")

            db.session.commit()

            print(f"\n✅ Successfully updated all enrollment numbers to U05VC25BCA# format!")
            print(f"\n📋 Updated Student List with New Enrollment Numbers:")
            print('─' * 75)

            # Show all students with new enrollment format
            updated_students = Student.query.filter_by(degree='BCA', semester='1').order_by(Student.enrollment_number).all()
            for i, s in enumerate(updated_students, 1):
                print(f"{i:2}. {s.name:20} | Enrollment: {s.enrollment_number}")

            print('─' * 75)

            # Verify the format
            enrollment_pattern = [s.enrollment_number for s in updated_students[:10]]
            print(f"\n✨ New Enrollment Format Details:")
            print(f"   • Format: U05VC25BCA#")
            print(f"   • U05 = University Code")
            print(f"   • VC = College Code")
            print(f"   • 25 = Academic Year")
            print(f"   • BCA = Degree Code")
            print(f"   • # = Continuous Serial Number (1-50)")
            print(f"\n   Examples: {', '.join(enrollment_pattern)}")

        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error: {str(e)}")
            raise

if __name__ == "__main__":
    update_enrollment_format()
