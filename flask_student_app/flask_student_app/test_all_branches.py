#!/usr/bin/env python
"""Test that all 5 degree branches show in the dashboard."""

from app import app, DEGREE_ORDER

def test_all_branches():
    with app.test_client() as client:
        response = client.get('/')
        if response.status_code == 200:
            response_text = response.data.decode()
            
            print("Checking for all 5 degree branches in dashboard...")
            missing = []
            for degree in DEGREE_ORDER:
                if degree in response_text:
                    print(f"✓ {degree} found")
                else:
                    print(f"✗ {degree} NOT found")
                    missing.append(degree)
            
            if not missing:
                print("\n✓ All 5 branches (BA, BCA, BCOM, BSC, BBA) are displayed!")
                print("  Dashboard now shows all branches even with 0 students")
                return True
            else:
                print(f"\n✗ Missing branches: {missing}")
                return False
        else:
            print(f"✗ Dashboard failed: {response.status_code}")
            return False

if __name__ == '__main__':
    test_all_branches()
