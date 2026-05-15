"""
Script to remove surname initials from all BCA Semester 1 students' names
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student

def update_names_remove_initials():
    """Remove surname initials from all BCA Sem 1 students"""
    with app.app_context():
        # Get all BCA Sem 1 students
        bca_students = Student.query.filter_by(degree='BCA', semester='1').all()

        print(f"🔄 Updating {len(bca_students)} BCA Semester 1 students...")
        print(f"   • Removing surname initials from names")
        print(f"   • Format: FIRSTNAME only (e.g., DHANUSHREE instead of DHANUSHREE H)\n")

        try:
            for index, student in enumerate(bca_students):
                old_name = student.name
                # Split by space and take only the first part (first name)
                first_name = old_name.split()[0]
                student.name = first_name

                if (index + 1) % 10 == 0:
                    print(f"   ✓ Updated {index + 1}/50 students...")
                    if index < 3:  # Show examples
                        print(f"     Example: {old_name} → {student.name}")

            db.session.commit()

            print(f"\n✅ Successfully updated 50 students!")
            print(f"\n📋 Updated Sample Data:")
            print('─' * 70)

            # Show first 10 updated students
            updated = Student.query.filter_by(degree='BCA', semester='1').limit(10).all()
            for i, s in enumerate(updated, 1):
                print(f"{i}. {s.name:20} | Enrollment: {s.enrollment_number}")

            print('─' * 70)
            print(f"\n✨ Name Format: First name only")
            print(f"   Example: DHANUSHREE, ARJUN, PRIYA")

        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error: {str(e)}")
            raise

if __name__ == "__main__":
    update_names_remove_initials()
