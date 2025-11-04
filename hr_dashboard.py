"""
HR Analytics Dashboard
----------------------
Generates a synthetic HR dataset, cleans and analyzes it with Pandas,
visualizes key HR metrics using Matplotlib/Seaborn, and exports an Excel report.

Usage:
    python hr_dashboard.py --employees 400 --seed 42 --save-plots

Outputs:
    - data/synthetic_employees.csv
    - reports/HR_Analytics_Summary.xlsx
    - visuals/*.png (if --save-plots is provided)

Each section of the code includes comments to explain what it does.
"""

import argparse
import os
import random
from typing import Tuple

import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


def ensure_dirs(paths: Tuple[str, ...]) -> None:
    """Ensure that all provided directories exist, create them if not."""
    for p in paths:
        os.makedirs(p, exist_ok=True)


def generate_synthetic_data(n_employees: int, seed: int = 42) -> pd.DataFrame:
    """Generate a synthetic HR dataset with realistic distributions.

    The function creates columns for EmployeeID, Department, Age, Gender,
    Salary, PerformanceScore, AttendanceRate, and AttritionStatus.
    """
    random.seed(seed)
    np.random.seed(seed)

    # Define departments and department-specific salary baselines
    departments = [
        "HR", "Engineering", "Sales", "Finance",
        "Operations", "Marketing", "IT", "Support"
    ]

    # Department salary baselines (mean, std)
    salary_baseline = {
        "HR": (65000, 8000),
        "Engineering": (95000, 15000),
        "Sales": (70000, 12000),
        "Finance": (90000, 13000),
        "Operations": (72000, 9000),
        "Marketing": (75000, 10000),
        "IT": (85000, 12000),
        "Support": (60000, 8000),
    }

    # Generate basic attributes
    dept = np.random.choice(departments, size=n_employees, replace=True)
    age = np.clip(np.random.normal(loc=35, scale=8, size=n_employees).round().astype(int), 21, 60)
    gender = np.random.choice(["Male", "Female"], size=n_employees, p=[0.52, 0.48])

    # Generate salary per department with noise, enforce positive values
    salary = []
    for d in dept:
        mean, std = salary_baseline[d]
        s = np.random.normal(loc=mean, scale=std)
        salary.append(max(30000, s))  # ensure reasonable lower bound
    salary = np.array(salary).round(2)

    # Performance score: 1.0 - 5.0, with Engineering/Finance slightly higher
    perf_bias = {
        "Engineering": 0.3,
        "Finance": 0.2,
        "IT": 0.1,
        "HR": 0.0,
        "Sales": -0.1,
        "Operations": 0.0,
        "Marketing": 0.0,
        "Support": -0.2,
    }
    performance = []
    for d in dept:
        base = np.random.normal(loc=3.2 + perf_bias[d], scale=0.6)
        performance.append(float(np.clip(base, 1.0, 5.0)))
    performance = np.array(performance)

    # Attendance rate: 0.70 - 1.00, with Support/Sales slightly lower
    att_bias = {
        "Engineering": 0.05,
        "Finance": 0.05,
        "IT": 0.03,
        "HR": 0.02,
        "Sales": -0.05,
        "Operations": 0.00,
        "Marketing": 0.00,
        "Support": -0.07,
    }
    attendance = []
    for d in dept:
        base = np.random.normal(loc=0.88 + att_bias[d], scale=0.06)
        attendance.append(float(np.clip(base, 0.70, 1.00)))
    attendance = np.array(attendance)

    # Attrition probability influenced by lower performance and attendance
    # Logistic-like transformation for probability between 0 and 1
    attrition_prob = 1 / (1 + np.exp(5 * (performance - 3.0))) * (1 - attendance + 0.1)
    attrition = np.where(np.random.rand(n_employees) < attrition_prob, "Yes", "No")

    # Construct EmployeeID as a readable unique string
    employee_id = [f"E{1000 + i}" for i in range(n_employees)]

    df = pd.DataFrame({
        "EmployeeID": employee_id,
        "Department": dept,
        "Age": age,
        "Gender": gender,
        "Salary": salary,
        "PerformanceScore": performance.round(2),
        "AttendanceRate": attendance.round(3),
        "AttritionStatus": attrition,
    })

    # Introduce a small amount of missingness for cleaning demonstration
    missing_mask = np.random.rand(n_employees) < 0.03  # ~3% missing attendance
    df.loc[missing_mask, "AttendanceRate"] = np.nan

    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the dataset by handling missing values, types, and duplicates."""
    cleaned = df.copy()

    # Standardize string columns (strip whitespace), ensure categorical-like consistency
    cleaned["Department"] = cleaned["Department"].str.strip()
    cleaned["Gender"] = cleaned["Gender"].str.strip()
    cleaned["AttritionStatus"] = cleaned["AttritionStatus"].str.strip()

    # Handle missing AttendanceRate by filling with department mean
    cleaned["AttendanceRate"] = cleaned.groupby("Department")["AttendanceRate"].transform(
        lambda s: s.fillna(s.mean())
    )
    # If any remain NaN (all-NaN department group), fill with overall mean
    cleaned["AttendanceRate"].fillna(cleaned["AttendanceRate"].mean(), inplace=True)

    # Clip ranges and enforce reasonable bounds
    cleaned["Age"] = cleaned["Age"].clip(18, 65)
    cleaned["PerformanceScore"] = cleaned["PerformanceScore"].clip(1.0, 5.0)
    cleaned["AttendanceRate"] = cleaned["AttendanceRate"].clip(0.70, 1.00)

    # Drop duplicates on EmployeeID if any
    cleaned = cleaned.drop_duplicates(subset=["EmployeeID"])

    return cleaned


def analyze_data(df: pd.DataFrame) -> dict:
    """Compute key HR analytics: averages and attrition rates."""
    # Average performance by department
    avg_perf_by_dept = df.groupby("Department")["PerformanceScore"].mean().sort_values(ascending=False)

    # Average salary by department
    avg_salary_by_dept = df.groupby("Department")["Salary"].mean().sort_values(ascending=False)

    # Attrition rate by age group (bins)
    age_bins = [18, 24, 34, 44, 54, 65]
    age_labels = ["18-24", "25-34", "35-44", "45-54", "55-65"]
    df["AgeGroup"] = pd.cut(df["Age"], bins=age_bins, labels=age_labels, include_lowest=True)
    attrition_by_age_group = (
        df.groupby("AgeGroup")["AttritionStatus"].apply(lambda s: (s == "Yes").mean()).rename("AttritionRate")
    )

    # Correlation between Attendance and Performance
    corr_att_perf = df["AttendanceRate"].corr(df["PerformanceScore"])  # Pearson by default

    return {
        "avg_perf_by_dept": avg_perf_by_dept,
        "avg_salary_by_dept": avg_salary_by_dept,
        "attrition_by_age_group": attrition_by_age_group,
        "corr_att_perf": corr_att_perf,
    }


def plot_attrition_by_department(df: pd.DataFrame, save_dir: str | None = None) -> None:
    """Create bar chart for attrition rate by department."""
    # Compute attrition rate per department
    attr_by_dept = df.groupby("Department")["AttritionStatus"].apply(lambda s: (s == "Yes").mean())
    attr_by_dept = attr_by_dept.sort_values(ascending=False)

    plt.figure(figsize=(10, 6))
    sns.barplot(x=attr_by_dept.index, y=attr_by_dept.values, palette="Reds")
    plt.title("Attrition Rate by Department")
    plt.xlabel("Department")
    plt.ylabel("Attrition Rate")
    plt.ylim(0, 1)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    if save_dir:
        plt.savefig(os.path.join(save_dir, "attrition_by_department.png"), dpi=150)
    plt.close()


def plot_avg_salary_by_department(df: pd.DataFrame, save_dir: str | None = None) -> None:
    """Create bar chart for average salary by department."""
    avg_salary = df.groupby("Department")["Salary"].mean().sort_values(ascending=False)
    plt.figure(figsize=(10, 6))
    sns.barplot(x=avg_salary.index, y=avg_salary.values, palette="Blues")
    plt.title("Average Salary by Department")
    plt.xlabel("Department")
    plt.ylabel("Average Salary ($)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    if save_dir:
        plt.savefig(os.path.join(save_dir, "average_salary_by_department.png"), dpi=150)
    plt.close()


def plot_attendance_vs_performance(df: pd.DataFrame, corr_value: float, save_dir: str | None = None) -> None:
    """Scatter plot showing correlation between attendance and performance."""
    plt.figure(figsize=(8, 6))
    sns.regplot(x="AttendanceRate", y="PerformanceScore", data=df, scatter_kws={"alpha": 0.6})
    plt.title(f"Attendance vs Performance (Corr={corr_value:.2f})")
    plt.xlabel("Attendance Rate")
    plt.ylabel("Performance Score")
    plt.tight_layout()
    if save_dir:
        plt.savefig(os.path.join(save_dir, "attendance_vs_performance.png"), dpi=150)
    plt.close()


def export_to_excel(analysis: dict, output_excel_path: str) -> None:
    """Export analysis outputs to a multi-sheet Excel file."""
    with pd.ExcelWriter(output_excel_path, engine="openpyxl") as writer:
        # Convert Series to DataFrame so they're written with column names
        analysis["avg_perf_by_dept"].to_frame(name="AveragePerformance").to_excel(writer, sheet_name="AvgPerformanceByDept")
        analysis["avg_salary_by_dept"].to_frame(name="AverageSalary").to_excel(writer, sheet_name="AvgSalaryByDept")
        analysis["attrition_by_age_group"].to_frame(name="AttritionRate").to_excel(writer, sheet_name="AttritionByAgeGroup")

        # Correlation sheet
        pd.DataFrame({"Metric": ["Attendance-Performance"], "Correlation": [analysis["corr_att_perf"]]}).to_excel(
            writer, sheet_name="Correlations", index=False
        )


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for the dashboard script."""
    parser = argparse.ArgumentParser(description="HR Analytics Dashboard (Synthetic Data)")
    parser.add_argument("--employees", type=int, default=400, help="Number of employees to generate")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    parser.add_argument("--save-plots", action="store_true", help="Save visualization PNGs to visuals/")
    parser.add_argument("--output-data", type=str, default=os.path.join("data", "synthetic_employees.csv"), help="Path to save CSV dataset")
    parser.add_argument(
        "--output-excel",
        type=str,
        default=os.path.join("reports", "HR_Analytics_Summary.xlsx"),
        help="Path to save Excel summary report",
    )
    return parser.parse_args()


def main() -> None:
    """Main orchestration: generate data, clean, analyze, visualize, and export reports."""
    args = parse_args()

    # Ensure output directories exist
    ensure_dirs(("data", "reports", "visuals"))

    # 1) Generate synthetic dataset
    df = generate_synthetic_data(n_employees=args.employees, seed=args.seed)

    # 2) Clean the data
    df_clean = clean_data(df)

    # 3) Persist the dataset to CSV
    df_clean.to_csv(args.output_data, index=False)

    # 4) Perform analyses
    analysis = analyze_data(df_clean)

    # 5) Visualizations (optionally save as PNGs)
    save_dir = "visuals" if args.save_plots else None
    plot_attrition_by_department(df_clean, save_dir=save_dir)
    plot_avg_salary_by_department(df_clean, save_dir=save_dir)
    plot_attendance_vs_performance(df_clean, corr_value=analysis["corr_att_perf"], save_dir=save_dir)

    # 6) Export Excel summary
    export_to_excel(analysis, output_excel_path=args.output_excel)

    # 7) Inform the user where outputs are
    print(f"Dataset saved to: {args.output_data}")
    print(f"Excel report saved to: {args.output_excel}")
    if args.save_plots:
        print("Plots saved to: visuals/")
    else:
        print("Run with --save-plots to generate PNGs for Power BI.")


if __name__ == "__main__":
    main()