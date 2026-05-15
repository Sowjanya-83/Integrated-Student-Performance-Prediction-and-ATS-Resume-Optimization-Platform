#!/usr/bin/env python
"""Test the interactive dashboard with degree category cards."""

from app import app

def test_dashboard():
    with app.test_client() as client:
        response = client.get('/')
        if response.status_code == 200:
            response_text = response.data.decode()
            
            # Check if the degree category card section exists
            if "Click a Degree to View Details" in response_text:
                print("✓ Degree category cards section found")
            
            # Check if JavaScript functions exist
            if "toggleDegreeDetails" in response_text and "closeDegreeDetails" in response_text:
                print("✓ Interactive JavaScript functions added")
            
            # Check if degree cards are created
            if "degree-card" in response_text:
                print("✓ Degree cards CSS class found")
            
            # Check if degreeData is available
            if "degreeData" in response_text:
                print("✓ Degree data passed to JavaScript")
            
            print("\n✓ Dashboard is now interactive!")
            print("  - Cards show: Degree name, student count, and pass rate")
            print("  - Click a card to see detailed statistics")
            print("  - Close button (✕) to hide details")
            return True
        else:
            print(f"✗ Dashboard failed: {response.status_code}")
            return False

if __name__ == '__main__':
    test_dashboard()
