import pandas as pd
import os

BASE_DIR = r"d:\Elective Module TLM\Excel_Skills_Module"
DATA_DIR = os.path.join(BASE_DIR, "data")
SOLVED_DIR = os.path.join(BASE_DIR, "solutions")

os.makedirs(SOLVED_DIR, exist_ok=True)

# 1. Solve Health Worker Survey
try:
    survey_df = pd.read_csv(os.path.join(DATA_DIR, 'health_worker_messy.csv'))
    # Clean Worker Name
    survey_df['Worker Name'] = survey_df['Worker Name'].str.strip().str.title()
    # Clean Village Name
    survey_df['Village Name'] = survey_df['Village Name'].str.strip().str.title()
    # Extract number from Households Surveyed
    survey_df['Households Surveyed'] = survey_df['Households Surveyed'].astype(str).str.extract('(\d+)').astype(float)
    # Standardize Date (simple constraint in Python, tough in Excel but result shows desired output)
    survey_df['Date of Visit'] = pd.to_datetime(survey_df['Date of Visit'], errors='coerce').dt.strftime('%d-%b-%y')
    
    survey_df.to_csv(os.path.join(SOLVED_DIR, 'health_worker_cleaned_solution.csv'), index=False)
except Exception as e:
    print(f"Error solving Module 1: {e}")

# 2. Solve Immunization
try:
    imm_df = pd.read_csv(os.path.join(DATA_DIR, 'child_immunization.csv'))
    # Helper to check 'Yes'
    def check_imm(row):
        cols = ['BCG_Given', 'OPV_1_Given', 'OPV_2_Given', 'OPV_3_Given', 'Measles_Given']
        if all(row[c] == 'Yes' for c in cols):
            return "Fully Immunized"
        return "Partial"
    
    imm_df['Status'] = imm_df.apply(check_imm, axis=1)
    imm_df.to_csv(os.path.join(SOLVED_DIR, 'immunization_status_solution.csv'), index=False)
except Exception as e:
    print(f"Error solving Module 2: {e}")

# 3. Solve Surveillance (Summary)
try:
    surv_df = pd.read_csv(os.path.join(DATA_DIR, 'disease_surveillance.csv'))
    # Group by District and Disease
    pivot_summary = surv_df.groupby(['District', 'Disease']).size().reset_index(name='Case Count')
    pivot_summary.to_csv(os.path.join(SOLVED_DIR, 'disease_surveillance_summary_solution.csv'), index=False)
except Exception as e:
    print(f"Error solving Module 3: {e}")

print("Public Health Solutions generated.")
