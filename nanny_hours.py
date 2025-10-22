#!/usr/bin/env python3
"""
Nanny Hours Tracking and Gap Time Calculator

This interactive tool helps you:
1. Review and approve nanny hours from Accura timesheets
2. Calculate gap hours between shifts (same day only)
3. Calculate gap pay at $17/hour
"""

import re
import json
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from pathlib import Path


class NannyHoursTracker:
    GAP_RATE = 17.00  # $/hour for gap time

    def __init__(self):
        self.week_data = []
        self.approved_weeks = []

    def welcome(self):
        """Display welcome message"""
        print("\n" + "="*70)
        print("  NANNY HOURS TRACKER & GAP TIME CALCULATOR")
        print("="*70)
        print("\nThis tool helps you:")
        print("  - Review nanny hours from Accura timesheets")
        print("  - Calculate gap hours between shifts on the same day")
        print(f"  - Calculate gap pay at ${self.GAP_RATE:.2f}/hour")
        print("\n" + "="*70 + "\n")

    def parse_time(self, time_str: str) -> datetime:
        """Parse time string in various formats"""
        time_str = time_str.strip().lower()

        # Common formats: 7:30a, 7:30am, 730a, 7:30 AM, etc.
        # Remove spaces
        time_str = time_str.replace(' ', '')

        # Try to extract hour, minute, and am/pm
        patterns = [
            r'(\d{1,2}):(\d{2})\s*(a|p|am|pm)',  # 7:30am, 7:30a
            r'(\d{1,2})(\d{2})\s*(a|p|am|pm)',   # 730am, 730a
            r'(\d{1,2}):(\d{2})',                # 7:30 (24-hour)
            r'(\d{1,2})()(a|p|am|pm)',           # 7am, 7a
        ]

        for pattern in patterns:
            match = re.match(pattern, time_str)
            if match:
                hour = int(match.group(1))
                minute = int(match.group(2)) if match.group(2) else 0
                meridiem = match.group(3) if len(match.groups()) >= 3 else None

                if meridiem:
                    # Convert to 24-hour
                    if meridiem.startswith('p') and hour != 12:
                        hour += 12
                    elif meridiem.startswith('a') and hour == 12:
                        hour = 0

                # Use a dummy date - we only care about time
                return datetime(2024, 1, 1, hour, minute)

        raise ValueError(f"Could not parse time: {time_str}")

    def calculate_duration(self, start: datetime, end: datetime) -> float:
        """Calculate duration in hours between two times"""
        duration = end - start
        return duration.total_seconds() / 3600

    def parse_day_entry(self, entry: str) -> Dict:
        """Parse a single day's entry

        Expected formats:
        - Monday: in 7:30a, out 9:30a, in 11:30a, out 5:30p
        - Tuesday: in 730a out 930a in 1130a out 530p
        - Wednesday: 7:30am-9:30am, 11:30am-5:30pm
        """
        entry = entry.strip()

        # Extract day name
        day_match = re.match(r'([A-Za-z]+)[\s:]+(.+)', entry)
        if not day_match:
            raise ValueError(f"Could not parse day from entry: {entry}")

        day_name = day_match.group(1)
        times_str = day_match.group(2)

        # Extract all times (in/out pairs)
        # Look for patterns like "in 7:30a" or "7:30am-9:30am"
        shifts = []

        # Method 1: Find "in" and "out" keywords
        in_pattern = r'in\s+([0-9:apm\s]+)'
        out_pattern = r'out\s+([0-9:apm\s]+)'

        in_times = re.findall(in_pattern, times_str, re.IGNORECASE)
        out_times = re.findall(out_pattern, times_str, re.IGNORECASE)

        if in_times and out_times:
            for in_time, out_time in zip(in_times, out_times):
                try:
                    shifts.append({
                        'in': self.parse_time(in_time),
                        'out': self.parse_time(out_time)
                    })
                except ValueError as e:
                    print(f"Warning: {e}")
        else:
            # Method 2: Look for time ranges (7:30am-9:30am)
            range_pattern = r'([0-9:apm]+)\s*-\s*([0-9:apm]+)'
            ranges = re.findall(range_pattern, times_str, re.IGNORECASE)

            for start, end in ranges:
                try:
                    shifts.append({
                        'in': self.parse_time(start),
                        'out': self.parse_time(end)
                    })
                except ValueError as e:
                    print(f"Warning: {e}")

        return {
            'day': day_name,
            'shifts': shifts
        }

    def calculate_gaps(self, day_data: Dict) -> List[Dict]:
        """Calculate gaps between shifts on a single day"""
        shifts = day_data['shifts']
        gaps = []

        # Sort shifts by start time
        shifts.sort(key=lambda x: x['in'])

        # Calculate gaps between consecutive shifts
        for i in range(len(shifts) - 1):
            gap_start = shifts[i]['out']
            gap_end = shifts[i + 1]['in']

            gap_hours = self.calculate_duration(gap_start, gap_end)

            if gap_hours > 0:
                gaps.append({
                    'start': gap_start,
                    'end': gap_end,
                    'hours': gap_hours,
                    'pay': gap_hours * self.GAP_RATE
                })

        return gaps

    def format_time(self, dt: datetime) -> str:
        """Format datetime as readable time string"""
        return dt.strftime('%I:%M%p').lstrip('0').lower()

    def display_day_summary(self, day_data: Dict, gaps: List[Dict]):
        """Display summary for a single day"""
        print(f"\n{day_data['day']}:")
        print("-" * 50)

        if not day_data['shifts']:
            print("  No shifts recorded")
            return

        # Display shifts
        for i, shift in enumerate(day_data['shifts'], 1):
            duration = self.calculate_duration(shift['in'], shift['out'])
            print(f"  Shift {i}: {self.format_time(shift['in'])} - {self.format_time(shift['out'])} " +
                  f"({duration:.2f} hours)")

        # Display gaps
        if gaps:
            print(f"\n  Gap Time:")
            total_gap_hours = 0
            total_gap_pay = 0

            for i, gap in enumerate(gaps, 1):
                print(f"    Gap {i}: {self.format_time(gap['start'])} - {self.format_time(gap['end'])} " +
                      f"({gap['hours']:.2f} hours = ${gap['pay']:.2f})")
                total_gap_hours += gap['hours']
                total_gap_pay += gap['pay']

            print(f"  Total Gap: {total_gap_hours:.2f} hours = ${total_gap_pay:.2f}")
        else:
            print(f"\n  No gap time (single shift or no breaks)")

    def input_week_data(self):
        """Interactive input for week's timesheet data"""
        print("\nEnter timesheet data for the week.")
        print("\nYou can enter data in any of these formats:")
        print("  - Monday: in 7:30a, out 9:30a, in 11:30a, out 5:30p")
        print("  - Tuesday: in 730a out 930a in 1130a out 530p")
        print("  - Wednesday: 7:30am-9:30am, 11:30am-5:30pm")
        print("\nPaste all days at once, or enter line by line.")
        print("Type 'done' when finished, or press Ctrl+D on an empty line.\n")

        entries = []

        print("Enter timesheet data:")
        try:
            while True:
                line = input("> ").strip()

                if line.lower() == 'done':
                    break

                if line:
                    entries.append(line)
        except EOFError:
            # Ctrl+D pressed
            pass

        # Parse entries
        self.week_data = []
        for entry in entries:
            try:
                day_data = self.parse_day_entry(entry)
                if day_data['shifts']:  # Only add days with shifts
                    self.week_data.append(day_data)
            except Exception as e:
                print(f"Error parsing entry '{entry}': {e}")
                print("Please re-enter this day:")
                retry = input("> ").strip()
                try:
                    day_data = self.parse_day_entry(retry)
                    if day_data['shifts']:
                        self.week_data.append(day_data)
                except Exception as e2:
                    print(f"Error again: {e2}. Skipping this entry.")

    def review_and_approve(self):
        """Display summary and get approval"""
        if not self.week_data:
            print("\nNo data to review!")
            return False

        print("\n" + "="*70)
        print("  WEEKLY SUMMARY")
        print("="*70)

        total_gap_hours = 0
        total_gap_pay = 0

        for day_data in self.week_data:
            gaps = self.calculate_gaps(day_data)
            self.display_day_summary(day_data, gaps)

            for gap in gaps:
                total_gap_hours += gap['hours']
                total_gap_pay += gap['pay']

        print("\n" + "="*70)
        print(f"  WEEKLY TOTAL")
        print("="*70)
        print(f"  Total Gap Hours: {total_gap_hours:.2f}")
        print(f"  Total Gap Pay: ${total_gap_pay:.2f}")
        print("="*70 + "\n")

        # Get approval
        while True:
            response = input("Do you approve this timesheet? (yes/no): ").strip().lower()

            if response in ['yes', 'y']:
                return True
            elif response in ['no', 'n']:
                return False
            else:
                print("Please enter 'yes' or 'no'")

    def save_approved_data(self):
        """Save approved timesheet data"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"nanny_timesheet_{timestamp}.json"

        # Calculate summary
        total_gap_hours = 0
        total_gap_pay = 0

        week_summary = []
        for day_data in self.week_data:
            gaps = self.calculate_gaps(day_data)

            day_summary = {
                'day': day_data['day'],
                'shifts': [
                    {
                        'in': shift['in'].strftime('%I:%M%p').lstrip('0').lower(),
                        'out': shift['out'].strftime('%I:%M%p').lstrip('0').lower()
                    }
                    for shift in day_data['shifts']
                ],
                'gaps': [
                    {
                        'start': gap['start'].strftime('%I:%M%p').lstrip('0').lower(),
                        'end': gap['end'].strftime('%I:%M%p').lstrip('0').lower(),
                        'hours': gap['hours'],
                        'pay': gap['pay']
                    }
                    for gap in gaps
                ]
            }

            week_summary.append(day_summary)

            for gap in gaps:
                total_gap_hours += gap['hours']
                total_gap_pay += gap['pay']

        data = {
            'timestamp': timestamp,
            'approved': True,
            'gap_rate': self.GAP_RATE,
            'week_summary': week_summary,
            'totals': {
                'gap_hours': total_gap_hours,
                'gap_pay': total_gap_pay
            }
        }

        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)

        print(f"\nApproved timesheet saved to: {filename}")

    def run(self):
        """Main interactive loop"""
        self.welcome()

        while True:
            self.input_week_data()

            if not self.week_data:
                print("\nNo data entered. Exiting.")
                break

            approved = self.review_and_approve()

            if approved:
                print("\nTimesheet approved!")
                self.save_approved_data()

                # Ask if they want to process another week
                another = input("\nProcess another week? (yes/no): ").strip().lower()
                if another not in ['yes', 'y']:
                    print("\nThank you! Goodbye.")
                    break
            else:
                print("\nTimesheet not approved.")
                retry = input("Would you like to re-enter the data? (yes/no): ").strip().lower()
                if retry not in ['yes', 'y']:
                    print("\nExiting without saving.")
                    break


def main():
    tracker = NannyHoursTracker()
    tracker.run()


if __name__ == "__main__":
    main()
