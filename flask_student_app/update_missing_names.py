import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))
from app import app
from models import db
from models.student import Student

INDIAN_NAMES = [
    "Aarav Sharma", "Vivaan Patel", "Aditya Singh", "Vihaan Kumar", "Arjun Gupta",
    "Reyansh Nair", "Sai Reddy", "Krishna Choudhary", "Arnav Desai", "Ishaan Mehta",
    "Karan Joshi", "Rohan Iyer", "Dhruv Malhotra", "Ayaan Verma", "Advait Rao",
    "Shaurya Sinha", "Ritvik Kapoor", "Aayush Srinivasan", "Neil Shah", "Kunal Bhatt",
    "Ritik Sen", "Mihir Khan", "Aryan Bhatia", "Tarun Chauhan", "Sahil Verma",
    "Neelesh Jain", "Rishabh Tiwari", "Shivam Prasad", "Amit Nambiar", "Pranav Menon",
    "Aniket Ghosh", "Harsh Patel", "Suraj Nair", "Nikhil Sood", "Mayank Deshmukh",
    "Yash Sharma", "Aniruddha Rao", "Tushar Singh", "Kartik Iyer", "Shreyas Reddy",
    "Aman Kulkarni", "Bhavin Shah", "Devansh Chatterjee", "Eeshaan Pillai", "Himanshu Joshi",
    "Jayant Narayan", "Kabir Singh", "Lakshay Bansal", "Manav Agarwal", "Naveen Rao",
    "Omkar Pandey", "Parth Mehra", "Rajan Thakur", "Samar Srivastava", "Tanay Dev",
    "Varun Shah", "Yuvraj Chawla", "Zain Malik", "Anshul Kapoor", "Arjit Ghosh",
    "Bharat Nanda", "Chirag Khanna", "Darshan Kaur", "Eshaan Raina", "Farhan Siddiqui",
    "Gaurang Nair", "Harish Bhat", "Ishaan Bhardwaj", "Jatin Yadav", "Kushal Roy",
    "Lokesh Venkatesh", "Mohan Chandra", "Naman Saxena", "Ojas Jain", "Pratik Agarwal",
    "Rajan Kumar", "Sahil Mistry", "Tejas Shah", "Uday Varma", "Vivek Dutta",
    "Wahid Khan", "Yogesh Mehta", "Zeeshan Ali", "Arhaan Sharma", "Dev Mehta",
    "Harshad Patel", "Ishaan Reddy", "Jayesh Desai", "Krish Malhotra", "Lakshya Rana",
    "Mayank Kapoor", "Nishant Bhardwaj", "Pranay Mishra", "Rajat Singh", "Sagar Naik",
    "Tanuj Gupta", "Utsav Srivastava", "Vikram Sinha", "Yashwant Rao", "Zaid Nadeem",
    "Aarush Chaturvedi", "Brijesh Patel", "Chaitanya Sharma", "Danish Khan", "Eklavya Singh",
    "Fayaz Ahmed", "Girish Nandan", "Hardeep Kaur", "Ikaansh Reddy", "Jaspreet Singh",
    "Kamal Nambiar", "Lakshman Rao", "Manish Grover", "Nitin Mehra", "Ojas Shah"
]

with app.app_context():
    used_names = {s.name for s in Student.query.filter(Student.name.isnot(None)).all() if s.name}
    placeholders = Student.query.filter(Student.name.like('Student %')).order_by(Student.id).all()
    empties = Student.query.filter((Student.name == None) | (Student.name == '')).order_by(Student.id).all()
    all_targets = placeholders + empties
    if not all_targets:
        print('No placeholder or empty names found.')
        sys.exit(0)

    available_names = [name for name in INDIAN_NAMES if name not in used_names]
    if len(available_names) < len(all_targets):
        raise ValueError('Not enough unique Indian names to assign to all placeholder records.')

    for idx, student in enumerate(all_targets):
        new_name = available_names[idx]
        print(f'Updating id={student.id}, old_name={repr(student.name)}, new_name={new_name}, degree={student.degree}, enrollment={student.enrollment_number}')
        student.name = new_name
        used_names.add(new_name)
        db.session.add(student)

    db.session.commit()
    print(f'Updated {len(all_targets)} student names.')
