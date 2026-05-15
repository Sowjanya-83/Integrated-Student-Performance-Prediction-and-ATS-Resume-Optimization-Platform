"""
Script to update 50 BCA Semester 1 students with:
- Initials only (e.g., K S R H instead of Krishnan Suresh Raj Hari)
- New enrollment format: U05VC25S0001
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
import random

def convert_to_initials(full_name):
    """Convert full name to initials format"""
    parts = full_name.split()
    initials = ' '.join([part[0].upper() for part in parts])
    return initials

def generate_new_enrollment(index):
    """Generate enrollment number in format U05VC25S0001"""
    return f"U05VC25S{str(index+1).zfill(4)}"

def update_students():
    """Update all BCA Sem 1 students with initials and new enrollment format"""
    with app.app_context():
        # Get all BCA Sem 1 students
        bca_students = Student.query.filter_by(degree='BCA', semester='1').all()
        
        print(f"🔄 Updating {len(bca_students)} BCA Semester 1 students...")
        print(f"   • Converting names to initials")
        print(f"   • Updating enrollment numbers to U05VC25S#### format\n")
        
        try:
            for index, student in enumerate(bca_students):
                # Convert name to initials
                old_name = student.name
                student.name = convert_to_initials(old_name)
                
                # Update enrollment number
                old_enrollment = student.enrollment_number
                student.enrollment_number = generate_new_enrollment(index)
                
                if (index + 1) % 10 == 0:
                    print(f"   ✓ Updated {index + 1}/50 students...")
                    if index < 3:  # Show examples
                        print(f"     Example: {old_name} → {student.name} | {old_enrollment} → {student.enrollment_number}")
            
            db.session.commit()
            
            print(f"\n✅ Successfully updated 50 students!")
            print(f"\n📋 Updated Sample Data:")
            print('─' * 90)
            
            # Show first 5 updated students
            updated = Student.query.filter_by(degree='BCA', semester='1').limit(5).all()
            for i, s in enumerate(updated, 1):
                print(f"{i}. {s.name:15} | Enrollment: {s.enrollment_number} | CGPA: {s.cgpa}")
            
            print('─' * 90)
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error: {str(e)}")
            raise

if __name__ == "__main__":
    update_students()
