# Nanny Hours Tracker & Gap Time Calculator

An interactive tool to help you review nanny timesheets from Accura and calculate gap time pay.

## What It Does

This tool helps you:
1. Review and approve nanny hours from Accura timesheets
2. Identify gaps between shifts on the same day
3. Calculate gap pay at your agreed rate ($17/hour by default)
4. Save approved timesheets for your records

## How to Use

### 1. Get Your Timesheet Data

1. Login to https://portal.accurafms.com/signin
2. Go to Timesheets
3. Look at the past week's data
4. Note the clock in/out times for each day

### 2. Run the Tool

```bash
python3 nanny_hours.py
```

### 3. Enter Timesheet Data

When prompted, enter the timesheet data for each day. You can use any of these formats:

**Format 1: With "in" and "out" keywords**
```
Monday: in 7:30a, out 9:30a, in 11:30a, out 5:30p
```

**Format 2: Compact format**
```
Tuesday: in 730a out 930a in 1130a out 530p
```

**Format 3: Time ranges with dashes**
```
Wednesday: 7:30am-9:30am, 11:30am-5:30pm
```

You can mix and match formats, and the tool is flexible with:
- AM/PM indicators: `a`, `p`, `am`, `pm`, `AM`, `PM`
- Time separators: `7:30` or `730`
- Spacing and punctuation

### 4. Review the Summary

The tool will show you:
- Each day's shifts with durations
- Gap hours between shifts
- Gap pay calculations
- Weekly totals

### 5. Approve or Reject

- Type `yes` to approve and save the timesheet
- Type `no` to reject and optionally re-enter data

### 6. Saved Records

Approved timesheets are saved as JSON files with timestamps:
```
nanny_timesheet_2024-10-22_14-30-15.json
```

## Example Session

```
Enter timesheet data:
> Monday: in 7:30a, out 9:30a, in 11:30a, out 5:30p
> Tuesday: in 8:00am out 10:00am in 12:00pm out 4:00pm
> Wednesday: 7:30am-9:30am, 11:30am-5:30pm
> done

======================================================================
  WEEKLY SUMMARY
======================================================================

Monday:
--------------------------------------------------
  Shift 1: 7:30am - 9:30am (2.00 hours)
  Shift 2: 11:30am - 5:30pm (6.00 hours)

  Gap Time:
    Gap 1: 9:30am - 11:30am (2.00 hours = $34.00)
  Total Gap: 2.00 hours = $34.00

Tuesday:
--------------------------------------------------
  Shift 1: 8:00am - 10:00am (2.00 hours)
  Shift 2: 12:00pm - 4:00pm (4.00 hours)

  Gap Time:
    Gap 1: 10:00am - 12:00pm (2.00 hours = $34.00)
  Total Gap: 2.00 hours = $34.00

Wednesday:
--------------------------------------------------
  Shift 1: 7:30am - 9:30am (2.00 hours)
  Shift 2: 11:30am - 5:30pm (6.00 hours)

  Gap Time:
    Gap 1: 9:30am - 11:30am (2.00 hours = $34.00)
  Total Gap: 2.00 hours = $34.00

======================================================================
  WEEKLY TOTAL
======================================================================
  Total Gap Hours: 6.00
  Total Gap Pay: $102.00
======================================================================

Do you approve this timesheet? (yes/no):
```

## Customizing the Gap Rate

To change the gap pay rate, edit line 20 in `nanny_hours.py`:

```python
GAP_RATE = 17.00  # Change this to your rate
```

## Requirements

- Python 3.6 or higher (no additional packages needed)

## Notes

- The tool only calculates gaps between shifts on the **same day**
- Gaps across different days (e.g., Monday evening to Tuesday morning) are not counted
- All approved timesheets are saved with timestamps for your records
- You can verify times against your Ring camera before entering them
