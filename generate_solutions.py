import pandas as pd
import os

BASE_DIR = r"d:\Elective Module TLM\Excel_Skills_Module"
DATA_DIR = os.path.join(BASE_DIR, "data")
SOLVED_DIR = os.path.join(BASE_DIR, "solutions")

os.makedirs(SOLVED_DIR, exist_ok=True)

# 1. Solve HR Data
hr_df = pd.read_csv(os.path.join(DATA_DIR, 'hr_messy_data.csv'))
# Clean
hr_df['Full Name'] = hr_df['Full Name'].str.strip().str.title()
# Clean Salary (remove $ and ,)
hr_df['Salary'] = hr_df['Salary'].replace({'\$': '', ',': ''}, regex=True).astype(float)
# Date is already string, but in Excel it would be formatted. content matches text.
hr_df.to_csv(os.path.join(SOLVED_DIR, 'hr_cleaned_solution.csv'), index=False)

# 2. Solve Student Grades
grades_df = pd.read_csv(os.path.join(DATA_DIR, 'student_grades.csv'))
grades_df['Total'] = grades_df[['Math', 'Science', 'English', 'History']].sum(axis=1)
grades_df['Average'] = grades_df[['Math', 'Science', 'English', 'History']].mean(axis=1)
grades_df['Result'] = grades_df['Average'].apply(lambda x: 'Pass' if x > 50 else 'Fail')
grades_df.to_csv(os.path.join(SOLVED_DIR, 'student_grades_solution.csv'), index=False)

# 3. Solve Sales Data (Summary)
sales_df = pd.read_csv(os.path.join(DATA_DIR, 'sales_data.csv'))
# Group by Region and Category
pivot_summary = sales_df.groupby(['Region', 'Category'])[['Sales', 'Profit']].sum().reset_index()
pivot_summary.to_csv(os.path.join(SOLVED_DIR, 'sales_pivot_summary_solution.csv'), index=False)

print("Solutions generated.")
