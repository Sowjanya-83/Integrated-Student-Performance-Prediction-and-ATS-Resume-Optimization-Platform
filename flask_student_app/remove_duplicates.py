"""
Script to remove duplicate names from BCA Semester 1 students
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
import random

# Additional Indian first names to replace duplicates
ADDITIONAL_NAMES = [
    "KARTHIK", "PRIYA", "VIKRAM", "ANJALI", "RAHUL", "SNEHA", "ROHIT", "POOJA",
    "AKASH", "NEHA", "VARUN", "SHWETA", "GAURAV", "RITU", "SAURABH", "MONIKA",
    "NITIN", "KAVITA", "PRAVIN", "MADHAVI", "SUNIL", "LAXMI", "VINOD", "USHA",
    "MAHESH", "RADHIKA", "SURESH", "ANITA", "RAJESH", "SUMAN", "VIJAY", "KIRTI",
    "ANAND", "SHEETAL", "PRAKASH", "ARCHANA", "DINESH", "SANGEETA", "BALU", "MANJU",
    "CHANDRAKANT", "SAVITA", "GOPAL", "KANCHANA", "SHANKAR", "VIMALA", "NAGESH", "SARALA",
    "KRISHNA", "LAKSHMI", "VISHNU", "PADMA", "BHIMA", "SITA", "ARUNA", "KALYANI",
    "MADAN", "SULOCHANA", "RAMAN", "INDIRA", "SIVAN", "KAMAKSHI", "VENUGOPAL", "MEENAKSHI",
    "GURU", "SARASWATI", "HANUMAN", "TULSI", "GANAPATI", "PARVATI", "SHIVA", "DURGA"
]

def remove_duplicate_names():
    """Remove duplicate names and assign unique names to all BCA Sem 1 students"""
    with app.app_context():
        # Get all BCA Sem 1 students
        bca_students = Student.query.filter_by(degree='BCA', semester='1').order_by(Student.enrollment_number).all()

        print(f"🔄 Checking {len(bca_students)} BCA Semester 1 students for duplicates...")

        # Find duplicates
        name_counts = {}
        duplicates = []

        for student in bca_students:
            name = student.name
            if name in name_counts:
                name_counts[name] += 1
                duplicates.append(student)
            else:
                name_counts[name] = 1

        duplicate_names = [name for name, count in name_counts.items() if count > 1]
        print(f"   • Found {len(duplicates)} duplicate entries for {len(duplicate_names)} names")
        print(f"   • Duplicate names: {', '.join(duplicate_names)}\n")

        # Create list of available names (original names + additional names)
        used_names = set(student.name for student in bca_students if student not in duplicates)
        available_names = [name for name in ADDITIONAL_NAMES if name not in used_names]

        print(f"   • Available replacement names: {len(available_names)}")

        try:
            # Replace duplicate names
            for index, student in enumerate(duplicates):
                old_name = student.name
                if available_names:
                    new_name = available_names.pop(0)
                    student.name = new_name
                    print(f"   ✓ {old_name} → {new_name} (Enrollment: {student.enrollment_number})")
                else:
                    # If we run out of names, generate a unique one
                    new_name = f"STUDENT{student.enrollment_number[-4:]}"
                    student.name = new_name
                    print(f"   ✓ {old_name} → {new_name} (Enrollment: {student.enrollment_number})")

            db.session.commit()

            print(f"\n✅ Successfully removed all duplicate names!")
            print(f"\n📋 Final Student List (All Unique Names):")
            print('─' * 70)

            # Show all students with unique names
            final_students = Student.query.filter_by(degree='BCA', semester='1').order_by(Student.enrollment_number).all()
            for i, s in enumerate(final_students, 1):
                print(f"{i:2}. {s.name:20} | {s.enrollment_number}")

            print('─' * 70)

            # Verify no duplicates
            final_names = [s.name for s in final_students]
            unique_names = set(final_names)
            print(f"\n✨ Verification: {len(final_names)} students, {len(unique_names)} unique names")
            if len(final_names) == len(unique_names):
                print("   ✅ All names are now unique!")
            else:
                print("   ❌ Still have duplicates - please check")

        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error: {str(e)}")
            raise

if __name__ == "__main__":
    remove_duplicate_names()
