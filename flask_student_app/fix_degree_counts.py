"""
Script to enforce exact student counts per degree matching the dashboard image.
"""
import os
import sys
import random
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
from degrees import get_subjects

TARGET_COUNTS = {
    'BA': 346,
    'BCA': 351,
    'BCOM': 300,
    'BSC': 300,
    'BBA': 300,
}

BASE_NAMES = [
    'Aarav Kumar', 'Arjun Sharma', 'Rohan Singh', 'Aditya Patel', 'Vikram Desai',
    'Amit Nair', 'Rahul Reddy', 'Karan Gupta', 'Nikhil Verma', 'Vivek Joshi',
    'Siddharth Mishra', 'Raghav Chopra', 'Mayank Yadav', 'Harsh Saxena', 'Ankit Chatterjee',
    'Ritesh Malhotra', 'Kunal Kumar', 'Ishan Iyer', 'Rohit Menon', 'Tejas Bhat',
    'Aniket Singh', 'Sahil Rao', 'Manish Kulkarni', 'Yash Verma', 'Pranav Dwivedi',
    'Priya Sharma', 'Anjali Gupta', 'Divya Patel', 'Sneha Nair', 'Pooja Desai',
    'Isha Singh', 'Neha Verma', 'Ananya Reddy', 'Riya Joshi', 'Shreya Saxena',
    'Kritika Chatterjee', 'Anu Malhotra', 'Sakshi Kumar', 'Meera Iyer', 'Aisha Menon',
    'Aanya Singh', 'Aditi Roy', 'Anika Das', 'Avni Nair', 'Bhavna Joshi', 'Deepa Singh',
    'Esha Saxena', 'Farah Patel', 'Gauri Kumar', 'Hina Sharma', 'Ira Gupta', 'Jiya Rao',
    'Kavya Verma', 'Lata Nair', 'Megha Reddy', 'Nisha Desai', 'Pallavi Menon', 'Radhika Joshi',
    'Sakshi Iyer', 'Swati Singh', 'Tanvi Sharma', 'Tanya Patel', 'Usha Raj', 'Vidya Kaur',
    'Zara Khan', 'Vandana Roy', 'Rita Kapoor', 'Seema Shah', 'Nandini Mishra', 'Priyanka Verma',
    'Manisha Singh', 'Ritu Gupta', 'Sunita Reddy', 'Divya Shah', 'Ankit Jain', 'Pooja Mehta',
    'Neha Kulkarni', 'Shweta Nair', 'Kiran Rao', 'Sunil Reddy', 'Rajeev Gupta', 'Rakesh Sharma',
    'Mitali Shah', 'Shruti Patel', 'Sneha Iyer', 'Niharika Singh', 'Shalini Rao', 'Vikas Kumar',
    'Pavan Desai', 'Devika Thakur', 'Sejal Mehta', 'Harish Nair', 'Mona Reddy', 'Jaspreet Kaur',
    'Pranjal Sharma', 'Deepak Verma', 'Tanushree Rao', 'Diksha Patel', 'Shobha Nair', 'Kavita Joshi',
]

GRADE_NAMES = [
    'BA', 'BCA', 'BCOM', 'BSC', 'BBA'
]

AVAILABLE_NAMES = BASE_NAMES.copy()
random.shuffle(AVAILABLE_NAMES)


def generate_name(index):
    if index < len(AVAILABLE_NAMES):
        return AVAILABLE_NAMES[index]
    return f"Student {index + 1}"


def generate_student(degree, semester, index):
    subjects = get_subjects(degree, semester)
    marks = {}
    for subject in subjects:
        marks[subject] = round(random.uniform(45, 98), 0)
        marks[f"1st_Internal_{subject}"] = round(random.uniform(18, 40), 0)
        marks[f"2nd_Internal_{subject}"] = round(random.uniform(18, 40), 0)

    percentage = round(sum(marks[subj] for subj in subjects) / len(subjects), 2)
    name = generate_name(index)
    enrollment_number = f"{degree}{semester}{index+1:03d}"

    student = Student(
        name=name,
        degree=degree,
        semester=str(semester),
        enrollment_number=enrollment_number,
        attendance=random.randint(70, 98),
        percentage=percentage,
        behavior_score=round(random.uniform(60, 95), 1),
        late_submissions=random.randint(0, 5),
        project_score=round(random.uniform(60, 95), 1),
        participation=round(random.uniform(60, 95), 1),
        assignment_quality=round(random.uniform(60, 95), 1),
        is_predicted=True,
        result='Pass' if percentage >= 50 else 'Fail',
    )
    student.marks = marks
    return student


def enforce_counts():
    with app.app_context():
        total_removed = 0
        total_added = 0

        for degree, target in TARGET_COUNTS.items():
            current_students = Student.query.filter_by(degree=degree).order_by(Student.id).all()
            current = len(current_students)
            print(f"Processing {degree}: current={current}, target={target}")

            if current > target:
                to_remove = current_students[target:]
                for student in to_remove:
                    db.session.delete(student)
                total_removed += len(to_remove)
                print(f"  Removed {len(to_remove)} excess {degree} students")

            elif current < target:
                missing = target - current
                print(f"  Adding {missing} {degree} students")
                for i in range(missing):
                    sem = (i % 6) + 1
                    student = generate_student(degree, sem, current + i)
                    db.session.add(student)
                total_added += missing

        db.session.commit()
        print(f"\nFinished. Removed: {total_removed}, Added: {total_added}")


if __name__ == '__main__':
    enforce_counts()
