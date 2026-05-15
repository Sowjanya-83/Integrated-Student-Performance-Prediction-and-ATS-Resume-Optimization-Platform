#!/usr/bin/env python
"""Test script to verify the add student page renders without errors."""

from app import app

def test_add_student():
    with app.test_client() as client:
        response = client.get('/students/add')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("✓ Success! The add student page renders without errors.")
            return True
        else:
            print(f"✗ Error! Status code: {response.status_code}")
            print(f"Response: {response.data.decode()[:500]}")
            return False

if __name__ == '__main__':
    test_add_student()
