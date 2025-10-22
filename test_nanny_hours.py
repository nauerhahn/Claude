#!/usr/bin/env python3
"""
Test script for nanny_hours.py
"""

from nanny_hours import NannyHoursTracker


def test_parsing_and_calculation():
    """Test the parsing and calculation logic"""
    tracker = NannyHoursTracker()

    print("Testing Nanny Hours Tracker\n")
    print("="*70)

    # Test cases
    test_entries = [
        "Monday: in 7:30a, out 9:30a, in 11:30a, out 5:30p",
        "Tuesday: in 730a out 930a in 1130a out 530p",
        "Wednesday: 7:30am-9:30am, 11:30am-5:30pm",
        "Thursday: in 8:00am out 10:00am",  # Single shift - no gap
        "Friday: in 7:00a out 9:00a in 10:00a out 3:00p in 4:00p out 6:00p",  # 3 shifts
    ]

    # Parse test entries
    week_data = []
    for entry in test_entries:
        try:
            day_data = tracker.parse_day_entry(entry)
            week_data.append(day_data)
            print(f"✓ Successfully parsed: {entry}")
        except Exception as e:
            print(f"✗ Failed to parse: {entry}")
            print(f"  Error: {e}")

    print("\n" + "="*70)
    print("CALCULATION RESULTS")
    print("="*70)

    total_gap_hours = 0
    total_gap_pay = 0

    for day_data in week_data:
        gaps = tracker.calculate_gaps(day_data)
        tracker.display_day_summary(day_data, gaps)

        for gap in gaps:
            total_gap_hours += gap['hours']
            total_gap_pay += gap['pay']

    print("\n" + "="*70)
    print("WEEKLY TOTAL")
    print("="*70)
    print(f"Total Gap Hours: {total_gap_hours:.2f}")
    print(f"Total Gap Pay: ${total_gap_pay:.2f}")
    print("="*70)

    # Verify expected results
    print("\n" + "="*70)
    print("VERIFICATION")
    print("="*70)

    # Expected: Mon, Tue, Wed each have 2-hour gap = 6 hours total
    # Thurs has no gap (single shift)
    # Friday has 2 gaps: 1 hour (9am-10am) + 1 hour (3pm-4pm) = 2 hours
    # Total expected: 6 + 2 = 8 hours = $136
    expected_hours = 8.0
    expected_pay = 136.0

    if abs(total_gap_hours - expected_hours) < 0.01:
        print(f"✓ Gap hours calculation correct: {total_gap_hours:.2f} hours")
    else:
        print(f"✗ Gap hours mismatch: got {total_gap_hours:.2f}, expected {expected_hours:.2f}")

    if abs(total_gap_pay - expected_pay) < 0.01:
        print(f"✓ Gap pay calculation correct: ${total_gap_pay:.2f}")
    else:
        print(f"✗ Gap pay mismatch: got ${total_gap_pay:.2f}, expected ${expected_pay:.2f}")

    print("="*70)


if __name__ == "__main__":
    test_parsing_and_calculation()
