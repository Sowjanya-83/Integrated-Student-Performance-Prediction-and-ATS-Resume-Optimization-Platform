"""
Script to update 50 BCA Semester 1 students with proper names:
- First name in full (like DHANUSHREE)
- Surname as initial (like DHANUSHREE H)
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
import random

# Indian first names (mix of boys and girls)
FIRST_NAMES = [
    "DHANUSHREE", "ARJUN", "PRIYA", "VIKRAM", "ANJALI", "RAHUL", "SNEHA", "KARTHIK",
    "DIVYA", "SURESH", "MEERA", "RAVI", "POOJA", "AMIT", "KAVYA", "VINAY", "SHALINI",
    "SANDEEP", "NANDINI", "MANOJ", "SWATI", "RAJESH", "ANITA", "KUMAR", "SARITA",
    "PRAVEEN", "LAVANYA", "SUNIL", "MADHURI", "ASHISH", "KIRAN", "RAMESH", "SUNITA",
    "VIJAY", "REKHA", "SACHIN", "GEETHA", "NARESH", "INDIRA", "MAHESH", "USHA",
    "GANESH", "LATA", "JAYESH", "SAVITA", "RAJENDRA", "KAMALA", "SURENDRA", "RADHA",
    "BHASKAR", "SUMITRA", "CHANDRA", "ANIL", "SUDHA", "DEVENDRA", "KAVITA", "RAJIV",
    "SHARADA", "MOHAN", "LEELA", "PRAKASH", "VIMALA", "SHANKAR", "NIRMALA", "RAGHAV",
    "SULABHA", "VISHAL", "KAMINI", "SANTOSH", "PADMA", "DINESH", "SAVITHRI", "HARISH",
    "JAYALAKSHMI", "BALAJI", "SUNDARI", "CHANDRASHEKAR", "LAKSHMI", "VENKATESH", "SARASWATI",
    "MADHAV", "ANUSHA", "KRISHNA", "BHAVANA", "SHIVARAM", "KANCHANA", "NARAYAN", "SULAKSHANA"
]

# Indian surname initials (common family name initials)
SURNAME_INITIALS = [
    "K", "S", "R", "P", "M", "N", "G", "V", "J", "D", "B", "C", "T", "H", "L", "A", "Y", "F", "W", "Z"
]

def generate_proper_name():
    """Generate a name in format: FIRSTNAME SURNAME_INITIAL"""
    first_name = random.choice(FIRST_NAMES)
    surname_initial = random.choice(SURNAME_INITIALS)
    return f"{first_name} {surname_initial}"

def update_names():
    """Update all BCA Sem 1 students with proper names"""
    with app.app_context():
        # Get all BCA Sem 1 students
        bca_students = Student.query.filter_by(degree='BCA', semester='1').all()

        print(f"🔄 Updating {len(bca_students)} BCA Semester 1 students...")
        print(f"   • Converting initials to proper names")
        print(f"   • Format: FIRSTNAME SURNAME_INITIAL (e.g., DHANUSHREE H)\n")

        try:
            # Shuffle names to randomize assignment
            names_list = [generate_proper_name() for _ in range(len(bca_students))]
            random.shuffle(names_list)

            for index, student in enumerate(bca_students):
                old_name = student.name
                student.name = names_list[index]

                if (index + 1) % 10 == 0:
                    print(f"   ✓ Updated {index + 1}/50 students...")
                    if index < 3:  # Show examples
                        print(f"     Example: {old_name} → {student.name}")

            db.session.commit()

            print(f"\n✅ Successfully updated 50 students!")
            print(f"\n📋 Updated Sample Data:")
            print('─' * 80)

            # Show first 10 updated students
            updated = Student.query.filter_by(degree='BCA', semester='1').limit(10).all()
            for i, s in enumerate(updated, 1):
                print(f"{i}. {s.name:25} | Enrollment: {s.enrollment_number}")

            print('─' * 80)
            print(f"\n✨ Name Format: Full first name + Surname initial")
            print(f"   Example: DHANUSHREE H, ARJUN K, PRIYA S")

        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error: {str(e)}")
            raise

if __name__ == "__main__":
    update_names()
