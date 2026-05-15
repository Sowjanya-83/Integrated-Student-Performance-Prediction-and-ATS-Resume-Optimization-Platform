"""
Update BA student names and enrollment numbers by semester.

Sem 1: BA101, BA102, ...
Sem 2: BA201, BA202, ...
Sem 3: BA301, BA302, ...
Sem 4: BA401, BA402, ...
Sem 5: BA501, BA502, ...
Sem 6: BA601, BA602, ...
"""
import os
import sys
import random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student

INDIAN_NAMES = [
    'Aarav', 'Arjun', 'Rohan', 'Aditya', 'Vikram', 'Amit', 'Rahul', 'Karan', 'Nikhil', 'Vivek',
    'Siddharth', 'Raghav', 'Mayank', 'Harsh', 'Ankit', 'Ritesh', 'Kunal', 'Ishan', 'Rohit', 'Tejas',
    'Aniket', 'Sahil', 'Manish', 'Yash', 'Pranav', 'Aman', 'Neeraj', 'Sanjay', 'Karthik', 'Dev',
    'Sumit', 'Rajat', 'Aakash', 'Ravi', 'Abhinav', 'Sameer', 'Shivam', 'Pavan', 'Gaurav', 'Deepak',
    'Kiran', 'Lokesh', 'Mukul', 'Nitin', 'Pranay', 'Rakesh', 'Vishal', 'Yuvraj', 'Darshan', 'Bhavesh',
    'Charan', 'Dhanush', 'Girish', 'Hardeep', 'Jai', 'Kishore', 'Lalit', 'Mohit', 'Mohan', 'Tarun',
    'Uday', 'Varun', 'Yogesh', 'Akash', 'Bharat', 'Chirag', 'Dinesh', 'Gautam', 'Himanshu', 'Jatin',
    'Kamal', 'Lakshay', 'Milan', 'Om', 'Parth', 'Tushar', 'Umesh', 'Vipul', 'Ashwin', 'Bhupen',
    'Chandan', 'Darsh', 'Hitesh', 'Kabir', 'Mahesh', 'Naveen', 'Omkar', 'Puneet', 'Rajan', 'Shiv',
    'Tanuj', 'Uttam', 'Arun', 'Chetan', 'Dilip', 'Gagan', 'Harish', 'Jayant', 'Manav', 'Nirav',
    'Priyesh', 'Saket', 'Udayan', 'Adarsh', 'Bhuvan', 'Chayan', 'Gopal', 'Hardik', 'Ishaan', 'Kanishk',
    'Vijay', 'Yashraj', 'Armaan', 'Darshit', 'Vedant', 'Devansh', 'Hitendra', 'Ishwar', 'Jaspal', 'Laxman',
    'Prasenjit', 'Ranjit', 'Siddhant', 'Kabir', 'Bhargav', 'Devansh', 'Farhan', 'Hitesh', 'Ishant', 'Nirav',
    'Pritesh', 'Rohan', 'Shubham', 'Tanish', 'Vikram', 'Yash', 'Arun', 'Barun', 'Chirag', 'Dilip',
    'Aanya', 'Ananya', 'Aditi', 'Anika', 'Anjali', 'Asha', 'Avni', 'Divya', 'Diya', 'Isha',
    'Jiya', 'Kavya', 'Kriti', 'Meera', 'Mira', 'Neha', 'Nisha', 'Nikita', 'Pooja', 'Priya',
    'Pallavi', 'Riya', 'Ritika', 'Sakshi', 'Shreya', 'Simran', 'Sneha', 'Sonali', 'Swati', 'Tanvi',
    'Tanya', 'Trisha', 'Vandana', 'Veena', 'Yamini', 'Yashika', 'Zara', 'Aaradhya', 'Bhavya', 'Charu',
    'Devika', 'Esha', 'Farah', 'Gauri', 'Harsha', 'Ira', 'Jhanvi', 'Kiran', 'Lata', 'Madhavi',
    'Megha', 'Nandini', 'Priyanka', 'Radhika', 'Rani', 'Rekha', 'Ritu', 'Sahana', 'Sandhya', 'Sarika',
    'Seema', 'Shalini', 'Shruti', 'Shweta', 'Smita', 'Sonia', 'Supriya', 'Swara', 'Tanushree', 'Tara',
    'Usha', 'Varsha', 'Vidya', 'Zeenat', 'Aishwarya', 'Bhumika', 'Chandni', 'Deepa', 'Ekta', 'Falguni',
    'Gitanjali', 'Hema', 'Indira', 'Khushi', 'Lekha', 'Malini', 'Nidhi', 'Padma', 'Reva', 'Savita',
    'Tulika', 'Urmila', 'Vaishali', 'Yashoda', 'Aarti', 'Bela', 'Diksha', 'Gargi', 'Juhi', 'Mitali',
    'Naina', 'Priti', 'Richa', 'Sakshi', 'Udita', 'Vaishali', 'Zoya', 'Bhavana', 'Chitra', 'Gayatri',
    'Hema', 'Ila', 'Khushi', 'Leela', 'Minal', 'Naina', 'Preeti', 'Richa', 'Sakshi', 'Sneha',
    'Swati', 'Tanya', 'Vandana', 'Zoya', 'Aditi', 'Bhavana', 'Chitra', 'Divya', 'Esha', 'Gayatri',
    'Hema', 'Ila', 'Juhi', 'Kajal', 'Leela', 'Mitali', 'Nisha', 'Ranjana', 'Sangeeta', 'Sarita',
    'Sonia', 'Tulika', 'Urmi', 'Zoya', 'Neelam', 'Rida', 'Kavita', 'Aesha', 'Nayantara', 'Yamini',
    'Sunita', 'Nupur', 'Nikita', 'Snehal', 'Nivedita', 'Sonal', 'Akriti', 'Navya', 'Aarti', 'Rhea',
    'Meghna', 'Ira', 'Nysa', 'Anvi', 'Sanya', 'Myra', 'Kaira', 'Diya', 'Sara', 'Riya',
    'Ishita', 'Prisha', 'Aarohi', 'Anaya', 'Kiara', 'Rhea', 'Samaira', 'Sia', 'Avni', 'Mira',
    'Ishani', 'Nisha', 'Samaira', 'Tanya', 'Navya', 'Aarohi', 'Aanya', 'Aisha'
]


def ensure_name_pool(count, used_names):
    unique_names = [name for name in INDIAN_NAMES if name not in used_names]
    if len(unique_names) < count:
        # If needed, extend with indexed variants while keeping first name style
        suffix = 1
        while len(unique_names) < count:
            for name in INDIAN_NAMES:
                candidate = f"{name}{suffix}"
                if candidate not in used_names and candidate not in unique_names:
                    unique_names.append(candidate)
                if len(unique_names) >= count:
                    break
            suffix += 1
    return unique_names[:count]


def fix_ba_names():
    with app.app_context():
        placeholder_students = Student.query.filter(Student.degree == 'BA', Student.name.like('Student %')).order_by(Student.semester, Student.name).all()
        if not placeholder_students:
            print('No BA placeholder names found.')
            return

        existing_names = set(
            s.name for s in Student.query.filter(Student.degree == 'BA', ~Student.name.like('Student %')).all()
        )
        needed = len(placeholder_students)
        available_names = ensure_name_pool(needed, existing_names)

        # Sort the chosen names alphabetically so enrollment ordering remains consistent.
        chosen_names = sorted(available_names[:needed])

        for student, name in zip(placeholder_students, chosen_names):
            student.name = name

        db.session.commit()
        print(f"✅ Updated {needed} BA placeholder names")


def update_ba_enrollment():
    with app.app_context():
        total_updated = 0
        for sem in range(1, 7):
            sem_str = str(sem)
            students = Student.query.filter_by(degree='BA', semester=sem_str).order_by(Student.name).all()
            base_prefix = f"BA{sem}"
            print(f"Updating BA semester {sem}: {len(students)} students")
            for index, student in enumerate(students, start=1):
                student.enrollment_number = f"{base_prefix}{index:02d}"
                total_updated += 1
            db.session.commit()
        print(f"✅ Updated {total_updated} BA enrollments across 6 semesters")


if __name__ == '__main__':
    fix_ba_names()
    update_ba_enrollment()
