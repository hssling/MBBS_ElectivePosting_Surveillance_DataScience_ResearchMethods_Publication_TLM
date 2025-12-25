import os
import pandas as pd
import numpy as np
import random
from faker import Faker

fake = Faker()

BASE_DIR = r"d:\Elective Module TLM\Excel_Skills_Module"
DATA_DIR = os.path.join(BASE_DIR, "data")
CONTENT_DIR = os.path.join(BASE_DIR, "content")
WEB_DIR = os.path.join(BASE_DIR, "web")

# Ensure directories exist
for d in [DATA_DIR, CONTENT_DIR, WEB_DIR]:
    os.makedirs(d, exist_ok=True)

print("Directories created.")

# --- Generate Sales Data ---
def generate_sales_data(num_rows=100):
    data = []
    categories = {
        'Furniture': ['Chairs', 'Tables', 'Bookcases', 'Furnishings'],
        'Office Supplies': ['Binders', 'Paper', 'Storage', 'Art'],
        'Technology': ['Phones', 'Accessories', 'Copiers', 'Machines']
    }
    regions = ['North', 'South', 'East', 'West']
    
    for _ in range(num_rows):
        cat = random.choice(list(categories.keys()))
        sub_cat = random.choice(categories[cat])
        
        row = {
            'Order ID': fake.bothify(text='ORD-####-????'),
            'Order Date': fake.date_between(start_date='-2y', end_date='today'),
            'Customer Name': fake.name(),
            'Region': random.choice(regions),
            'Category': cat,
            'Sub-Category': sub_cat,
            'Sales': round(random.uniform(10, 5000), 2),
            'Quantity': random.randint(1, 10),
            'Discount': random.choice([0, 0.1, 0.2, 0.3]),
        }
        row['Profit'] = round(row['Sales'] * random.uniform(-0.2, 0.4), 2)
        data.append(row)
    
    df = pd.DataFrame(data)
    df.to_csv(os.path.join(DATA_DIR, 'sales_data.csv'), index=False)
    print("sales_data.csv created.")

# --- Generate Messy HR Data ---
def generate_hr_data(num_rows=50):
    data = []
    depts = ['Sales', 'HR', 'IT', 'Marketing', 'Finance']
    
    for _ in range(num_rows):
        name = fake.name()
        # Messy name formats
        if random.random() < 0.3:
            name = name.lower()
        elif random.random() < 0.3:
            name = name.upper()
            
        row = {
            'EmpID': fake.unique.random_number(digits=5),
            'Full Name': f"  {name}  " if random.random() < 0.5 else name, # Add random whitespace
            'Department': random.choice(depts),
            'Salary': f"${random.randint(40000, 120000):,}", # String format with currency
            'Join Date': fake.date_between(start_date='-5y', end_date='today').strftime('%m/%d/%Y')
        }
        data.append(row)
    
    df = pd.DataFrame(data)
    df.to_csv(os.path.join(DATA_DIR, 'hr_messy_data.csv'), index=False)
    print("hr_messy_data.csv created.")

# --- Generate Student Grades ---
def generate_student_data(num_rows=40):
    data = []
    for _ in range(num_rows):
        row = {
            'Student Name': fake.name(),
            'Math': random.randint(40, 100),
            'Science': random.randint(35, 100),
            'English': random.randint(50, 100),
            'History': random.randint(45, 100)
        }
        data.append(row)
    
    df = pd.DataFrame(data)
    df.to_csv(os.path.join(DATA_DIR, 'student_grades.csv'), index=False)
    print("student_grades.csv created.")

if __name__ == "__main__":
    generate_sales_data()
    generate_hr_data()
    generate_student_data()
