#!/usr/bin/env python
"""Test that successful login redirects the user to the correct dashboard."""

import uuid
from app import app, db
from models.student import Student, Admin


def _create_admin(username, password):
    admin = Admin(name="Test Admin", username=username, password=password)
    db.session.add(admin)
    db.session.commit()
    return admin


def _create_student(enrollment_number, password):
    student = Student(
        name="Test Student",
        degree="BCA",
        semester="1",
        enrollment_number=enrollment_number,
        password=password,
        attendance=85,
        percentage=72.5,
        result="Pass",
    )
    db.session.add(student)
    db.session.commit()
    return student


def _cleanup_record(model, record_id):
    if record_id is None:
        return
    existing = db.session.get(model, record_id)
    if existing:
        db.session.delete(existing)
        db.session.commit()


def test_successful_admin_login_redirects_to_dashboard():
    app.config["TESTING"] = True
    admin_id = None
    admin_username = None
    try:
        with app.app_context():
            admin = _create_admin(f"test_admin_{uuid.uuid4().hex[:8]}", "secret123")
            admin_id = admin.id
            admin_username = admin.username

        with app.test_client() as client:
            response = client.post(
                "/login",
                data={
                    "role": "admin",
                    "username": admin_username,
                    "password": "secret123",
                },
                follow_redirects=False,
            )

            assert response.status_code == 302, f"Expected redirect, got {response.status_code}"
            assert response.headers["Location"].endswith("/dashboard"), (
                f"Expected redirect to /dashboard, got {response.headers['Location']}"
            )
            print("✓ Admin login redirects to /dashboard")
    finally:
        with app.app_context():
            _cleanup_record(Admin, admin_id)


def test_successful_student_login_redirects_to_student_dashboard():
    app.config["TESTING"] = True
    student_id = None
    student_enrollment = None
    try:
        with app.app_context():
            student = _create_student(f"EN{uuid.uuid4().hex[:10]}", "pass123")
            student_id = student.id
            student_enrollment = student.enrollment_number

        with app.test_client() as client:
            response = client.post(
                "/login",
                data={
                    "role": "student",
                    "enrollment_number": student_enrollment,
                    "password": "pass123",
                },
                follow_redirects=False,
            )

            assert response.status_code == 302, f"Expected redirect, got {response.status_code}"
            assert response.headers["Location"].endswith("/student_dashboard"), (
                f"Expected redirect to /student_dashboard, got {response.headers['Location']}"
            )
            print("✓ Student login redirects to /student_dashboard")
    finally:
        with app.app_context():
            _cleanup_record(Student, student_id)


if __name__ == '__main__':
    test_successful_admin_login_redirects_to_dashboard()
    test_successful_student_login_redirects_to_student_dashboard()
