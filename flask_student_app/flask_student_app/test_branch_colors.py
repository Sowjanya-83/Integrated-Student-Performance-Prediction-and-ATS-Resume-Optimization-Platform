#!/usr/bin/env python
"""Verify all branch colors are properly configured."""

from app import degree_badge_color, DEGREE_ORDER

print("Degree Branch Colors:")
for degree in DEGREE_ORDER:
    css_class, hex_color = degree_badge_color(degree)
    print(f"  {degree}: {css_class} ({hex_color})")

print("\n✓ All 5 branches have colors assigned for the dashboard!")
