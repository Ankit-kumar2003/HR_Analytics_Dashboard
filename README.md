# HR Analytics Dashboard (Python)

A Python-based HR Analytics Dashboard that generates a synthetic employee dataset, cleans and analyzes it using Pandas, visualizes key HR metrics with Matplotlib/Seaborn, and exports summary reports to Excel. Optionally, it saves visualization PNG files for use in Power BI.

## Project Goals
- Generate a synthetic dataset of at least 300 employees.
- Clean, filter, and analyze data using Pandas.
- Visualize:
  - Attrition by Department
  - Average Salary by Department
  - Correlation between Attendance and Performance
- Export summary reports to Excel.
- Optionally save visualizations as PNG for Power BI integration.

## Technologies Used
- Python 3.10+
- Pandas, NumPy
- Matplotlib, Seaborn
- OpenPyXL (Excel export)

## Quick Start
1. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
2. Run the dashboard script (generates data, analyses, plots, and Excel report):
   ```bash
   python hr_dashboard.py --employees 400 --seed 42 --save-plots
   ```

### Command-line Options
- `--employees` Number of employees to generate (default: 400)
- `--seed` Random seed for reproducibility (default: 42)
- `--save-plots` Flag to save PNG plots into `visuals/`
- `--output-data` Path to save CSV dataset (default: `data/synthetic_employees.csv`)
- `--output-excel` Path to save Excel report (default: `reports/HR_Analytics_Summary.xlsx`)

## Outputs
- `data/synthetic_employees.csv`: Generated dataset.
- `reports/HR_Analytics_Summary.xlsx`: Multi-sheet Excel report with:
  - Average Performance by Department
  - Attrition Rate by Age Group
  - Average Salary by Department
  - Attendance-Performance Correlation
- `visuals/` (if `--save-plots`):
  - `attrition_by_department.png`
  - `average_salary_by_department.png`
  - `attendance_vs_performance.png`

## Dataset Schema
- `EmployeeID` (string): Unique ID per employee
- `Department` (string): HR, Engineering, Sales, Finance, Operations, Marketing, IT, Support
- `Age` (int): 21–60 (approx.)
- `Gender` (string): Male/Female
- `Salary` (float): Department-based distribution
- `PerformanceScore` (float): 1.0–5.0
- `AttendanceRate` (float): 0.70–1.00
- `AttritionStatus` (string): Yes/No

## Insights (from synthetic data)
Because the dataset is synthetic, exact numbers change per run, but it is designed to reflect realistic tendencies:
- Engineering and Finance tend to have higher average salaries due to role complexity.
- Attrition is typically higher in Sales and Support, influenced by lower average attendance and performance.
- Performance positively correlates with attendance; you’ll often see a moderate positive correlation.
- Younger age groups may exhibit slightly higher attrition due to career mobility.

## Project Structure
```
HR_Analytics_Dashboard/
├─ hr_dashboard.py
├─ requirements.txt
├─ README.md
├─ data/
├─ reports/
└─ visuals/
```

## Notes
- If you use Power BI, import the PNG charts from `visuals/` and the Excel report from `reports/`.
- You can change department names or distributions in the code to model your own org.

## License
This project is provided for educational and demonstration purposes.