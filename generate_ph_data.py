import os
import pandas as pd
import numpy as np
import random
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()

BASE_DIR = r"d:\Elective Module TLM\Excel_Skills_Module"
DATA_DIR = os.path.join(BASE_DIR, "data")
# Ensure directories exist (in case they were deleted, though they shouldn't be)
os.makedirs(DATA_DIR, exist_ok=True)

# --- 1. Messy Health Worker Survey (Data Cleaning) ---
def generate_health_survey(num_rows=60):
    data = []
    villages = ['Rampur', '  Rampur', 'Rampur  ', 'SHIVPUR', 'Shivpur', 'shivpur', 'Beladei', 'Beladei_North']
    
    for _ in range(num_rows):
        name = fake.name()
        # Create messy case for names
        if random.random() < 0.3: name = name.lower()
        elif random.random() < 0.3: name = name.upper()
        
        row = {
            'Survey_ID': fake.unique.bothify(text='SRV-####'),
            'Worker Name': f"   {name} " if random.random() < 0.4 else name,
            'Village Name': random.choice(villages),
            'Households Surveyed': f"{random.randint(10, 50)} homes", # Messy text mixed with numbers
            'Date of Visit': fake.date_between(start_date='-1y', end_date='today').strftime('%d-%m-%Y') if random.random() < 0.5 else fake.date_between(start_date='-1y', end_date='today').strftime('%Y/%m/%d')
        }
        data.append(row)
    
    df = pd.DataFrame(data)
    df.to_csv(os.path.join(DATA_DIR, 'health_worker_messy.csv'), index=False)
    print("health_worker_messy.csv created.")

# --- 2. Child Immunization Records (Formulas & Logic) ---
def generate_immunization(num_rows=50):
    data = []
    
    for _ in range(num_rows):
        # Child DOB approx 0-2 years ago
        dob = fake.date_between(start_date='-2y', end_date='today')
        # Calculate age in months roughly for logic, but we'll let Excel do it
        
        # Random vaccination status
        bcg = random.choice(['Yes', 'No'])
        opv1 = random.choice(['Yes', 'No'])
        opv2 = random.choice(['Yes', 'No'])
        opv3 = random.choice(['Yes', 'No'])
        measles = random.choice(['Yes', 'No'])
        
        row = {
            'Child Name': fake.first_name(),
            'Mother Name': fake.first_name(),
            'DOB': dob,
            'BCG_Given': bcg,
            'OPV_1_Given': opv1,
            'OPV_2_Given': opv2,
            'OPV_3_Given': opv3,
            'Measles_Given': measles,
            'Weight_kg': round(random.uniform(3.0, 12.0), 1)
        }
        data.append(row)
        
    df = pd.DataFrame(data)
    df.to_csv(os.path.join(DATA_DIR, 'child_immunization.csv'), index=False)
    print("child_immunization.csv created.")

# --- 3. Disease Surveillance (Pivot Tables & Charts) ---
def generate_surveillance(num_rows=200):
    data = []
    diseases = ['Dengue', 'Malaria', 'Typhoid', 'Chikungunya', 'Cholera']
    districts = ['North District', 'South District', 'East District', 'West District', 'Central']
    
    for _ in range(num_rows):
        # Seasonal trends simulation (not perfect, but illustrative)
        date = fake.date_between(start_date='-1y', end_date='today')
        month = date.month
        
        disease = random.choice(diseases)
        # Maybe more dengue in monsoon (months 6-9)
        if 6 <= month <= 9 and random.random() < 0.4:
            disease = 'Dengue'
            
        row = {
            'Case ID': fake.unique.random_number(digits=6),
            'Date Reported': date,
            'Week Number': date.isocalendar()[1],
            'District': random.choice(districts),
            'Disease': disease,
            'Patient Age': random.randint(1, 80),
            'Gender': random.choice(['M', 'F']),
            'Outcome': random.choice(['Recovered', 'Recovered', 'Recovered', 'Referred', 'Death'])
        }
        data.append(row)
        
    df = pd.DataFrame(data)
    df.to_csv(os.path.join(DATA_DIR, 'disease_surveillance.csv'), index=False)
    print("disease_surveillance.csv created.")

if __name__ == "__main__":
    generate_health_survey()
    generate_immunization()
    generate_surveillance()
