import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def create_advanced_excel_tool():
    """Create an Excel file with advanced analysis tools: sensitivity, solver, survival, scenario analysis"""

    # Set random seed for reproducible examples
    np.random.seed(42)
    random.seed(42)

    # Create output directory
    output_dir = "Excel_Skills_Module/tools"
    os.makedirs(output_dir, exist_ok=True)

    # Create Excel writer
    excel_file = os.path.join(output_dir, "advanced_analysis_tool.xlsx")

    with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:

        # Sheet 1: Instructions and Overview
        instructions_df = pd.DataFrame({
            'Advanced Excel Analysis Learning Tool': [''],
            'Purpose': ['Learn advanced Excel tools for public health decision-making and research'],
            'Contents': [''],
            '1. Sensitivity Analysis': ['Test how changes in inputs affect outcomes'],
            '2. Excel Solver': ['Optimization for resource allocation'],
            '3. Survival Analysis': ['Time-to-event analysis for clinical outcomes'],
            '4. Scenario Analysis': ['Compare different future scenarios'],
            '': [''],
            'Instructions': [''],
            '• Start with Sheet 2 (Health_Planning) to understand the data': [''],
            '• Follow the step-by-step guides in each sheet': [''],
            '• Use Excel Solver Add-in (enable it in Excel Options)': [''],
            '• Create charts to visualize results': ['']
        })

        instructions_df.to_excel(writer, sheet_name='Overview', index=False)

        # Sheet 2: Health Planning Data
        # Create data for health program planning
        districts = ['District A', 'District B', 'District C', 'District D', 'District E']
        population = [50000, 75000, 60000, 45000, 80000]
        current_coverage = [65, 72, 58, 45, 78]  # Vaccination coverage %
        disease_rate = [8.5, 6.2, 12.1, 15.3, 4.8]  # Disease incidence per 1000
        budget_per_person = 150  # Cost per person for intervention

        planning_data = pd.DataFrame({
            'District': districts,
            'Population': population,
            'Current_Vax_Coverage': current_coverage,
            'Disease_Rate_per_1000': disease_rate,
            'Budget_per_Person': [budget_per_person] * 5,
            'Total_Budget_Needed': [p * budget_per_person for p in population]
        })

        planning_data.to_excel(writer, sheet_name='Health_Planning', index=False)

        # Sheet 3: Sensitivity Analysis
        sensitivity_data = planning_data.copy()

        # Add sensitivity analysis columns
        sensitivity_instructions = pd.DataFrame({
            'Sensitivity Analysis - Impact of Coverage Changes': [''],
            'Purpose': ['Test how changes in vaccination coverage affect disease reduction'],
            '': [''],
            'Assumptions': [''],
            '• Each 10% increase in coverage reduces disease by 15%': [''],
            '• Formula: New_Rate = Current_Rate * (1 - Coverage_Increase * 0.15)': [''],
            '': [''],
            'Set up sensitivity table:': [''],
            '1. Enter coverage increases in row 10: 0%, 10%, 20%, 30%': [''],
            '2. Use Data > What-If Analysis > Data Table': [''],
            '3. Row input: Select coverage increase cell': [''],
            '4. Column input: Leave blank': [''],
            '': [''],
            'Expected Results:': [''],
            '• Higher coverage = lower disease rates': [''],
            '• Impact varies by current coverage level': [''],
            '• Helps prioritize districts for intervention': ['']
        })

        sensitivity_combined = pd.concat([sensitivity_data, pd.DataFrame({col: [''] for col in sensitivity_data.columns}, index=[0])], ignore_index=True)
        sensitivity_combined = pd.concat([sensitivity_combined, sensitivity_instructions], ignore_index=True)

        sensitivity_combined.to_excel(writer, sheet_name='Sensitivity_Analysis', index=False)

        # Sheet 4: Excel Solver - Resource Allocation
        solver_data = planning_data[['District', 'Population', 'Current_Vax_Coverage', 'Disease_Rate_per_1000']].copy()

        # Add optimization columns
        solver_data['Target_Coverage'] = ''
        solver_data['Budget_Allocated'] = ''
        solver_data['Cases_Prevented'] = ''
        solver_data['Efficiency_Ratio'] = ''

        solver_instructions = pd.DataFrame({
            'Excel Solver - Resource Allocation Optimization': [''],
            'Objective': ['Maximize total cases prevented with limited budget'],
            'Constraints': [''],
            '• Total budget ≤ ₹50 lakhs (5000000)': [''],
            '• Coverage increase ≤ 50% for each district': [''],
            '• Target coverage ≥ current coverage': [''],
            '': [''],
            'Setup Steps:': [''],
            '1. Define target coverage for each district (cells C2:C6)': [''],
            '2. Calculate budget: Population × Coverage_Increase × ₹150': [''],
            '3. Calculate cases prevented: Population × Disease_Rate × Coverage_Increase × 0.15': [''],
            '4. Total cases prevented = SUM of cases prevented': [''],
            '5. Total budget = SUM of budgets': [''],
            '': [''],
            'Solver Setup:': [''],
            '• Set Objective: Maximize total cases prevented': [''],
            '• By Changing: Target coverage cells': [''],
            '• Subject to: Total budget ≤ 5000000': [''],
            '• Subject to: Target coverage ≤ Current + 50%': [''],
            '• Subject to: Target coverage ≥ Current': [''],
            '': [''],
            'Run Solver and interpret results': ['']
        })

        solver_combined = pd.concat([solver_data, pd.DataFrame({col: [''] for col in solver_data.columns}, index=[0])], ignore_index=True)
        solver_combined = pd.concat([solver_combined, solver_instructions], ignore_index=True)

        solver_combined.to_excel(writer, sheet_name='Solver_Optimization', index=False)

        # Sheet 5: Survival Analysis
        # Create survival data for cancer patients
        n_patients = 50
        diagnosis_dates = [datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365)) for _ in range(n_patients)]
        survival_months = []
        censored = []

        for i in range(n_patients):
            # Simulate survival times (some censored)
            if random.random() < 0.8:  # 80% have events
                months = np.random.exponential(24)  # Mean survival 24 months
                survival_months.append(min(months, 36))  # Cap at 36 months
                censored.append(0)
            else:
                survival_months.append(random.uniform(6, 36))
                censored.append(1)

        survival_data = pd.DataFrame({
            'Patient_ID': range(1, n_patients + 1),
            'Diagnosis_Date': diagnosis_dates,
            'Survival_Months': [round(s, 1) for s in survival_months],
            'Status': ['Alive' if c else 'Died' for c in censored],
            'Censored': censored,
            'Treatment': np.random.choice(['Standard', 'New Drug'], n_patients),
            'Stage': np.random.choice(['Early', 'Advanced'], n_patients, p=[0.4, 0.6])
        })

        # Calculate Kaplan-Meier estimates manually (simplified)
        survival_instructions = pd.DataFrame({
            'Survival Analysis - Kaplan-Meier Estimation': [''],
            'Purpose': ['Estimate survival probability over time'],
            '': [''],
            'Key Concepts:': [''],
            '• Time-to-event: Months from diagnosis to death': [''],
            '• Censored: Patients still alive at end of study': [''],
            '• Survival probability: P(not dying by time t)': [''],
            '': [''],
            'Manual KM Calculation:': [''],
            '1. Sort by survival time': [''],
            '2. Calculate: S(t) = S(t-1) × (1 - deaths_at_t / at_risk_at_t)': [''],
            '3. Censored patients contribute to risk set but no event': [''],
            '': [''],
            'Compare by Treatment:': [''],
            '• Group patients by treatment type': [''],
            '• Calculate separate KM curves': [''],
            '• Compare survival probabilities at key time points': [''],
            '': [''],
            'Interpretation:': [''],
            '• Higher survival curve = better prognosis': [''],
            '• Difference between groups suggests treatment effect': [''],
            '• Median survival = time when S(t) = 0.5': ['']
        })

        survival_combined = pd.concat([survival_data.head(20), pd.DataFrame({col: [''] for col in survival_data.columns}, index=[0])], ignore_index=True)
        survival_combined = pd.concat([survival_combined, survival_instructions], ignore_index=True)

        survival_combined.to_excel(writer, sheet_name='Survival_Analysis', index=False)

        # Sheet 6: Scenario Analysis
        # Create scenario data for COVID-19 vaccination program
        base_cases = 10000  # Daily cases without intervention
        base_hospitalizations = 500
        base_deaths = 25

        scenarios = pd.DataFrame({
            'Scenario': ['Worst Case', 'Base Case', 'Best Case', 'Optimistic'],
            'Vaccine_Effectiveness': [0.3, 0.6, 0.8, 0.9],  # Reduction in transmission
            'Compliance_Rate': [0.4, 0.7, 0.85, 0.95],  # Vaccination coverage
            'Daily_Cases': [
                base_cases * (1 - 0.3 * 0.4),
                base_cases * (1 - 0.6 * 0.7),
                base_cases * (1 - 0.8 * 0.85),
                base_cases * (1 - 0.9 * 0.95)
            ],
            'Hospitalizations': [
                base_hospitalizations * (1 - 0.3 * 0.4),
                base_hospitalizations * (1 - 0.6 * 0.7),
                base_hospitalizations * (1 - 0.8 * 0.85),
                base_hospitalizations * (1 - 0.9 * 0.95)
            ],
            'Deaths': [
                base_deaths * (1 - 0.3 * 0.4),
                base_deaths * (1 - 0.6 * 0.7),
                base_deaths * (1 - 0.8 * 0.85),
                base_deaths * (1 - 0.9 * 0.95)
            ]
        })

        scenario_instructions = pd.DataFrame({
            'Scenario Analysis - COVID-19 Vaccination Impact': [''],
            'Purpose': ['Compare outcomes under different assumptions'],
            '': [''],
            'Scenarios Defined:': [''],
            '• Worst Case: Low vaccine effectiveness (30%) + low compliance (40%)': [''],
            '• Base Case: Moderate effectiveness (60%) + good compliance (70%)': [''],
            '• Best Case: High effectiveness (80%) + high compliance (85%)': [''],
            '• Optimistic: Very high effectiveness (90%) + excellent compliance (95%)': [''],
            '': [''],
            'Calculations:': [''],
            '• Effective coverage = Vaccine_Effectiveness × Compliance_Rate': [''],
            '• Reduction factor = 1 - Effective_coverage': [''],
            '• Projected outcomes = Base × Reduction_factor': [''],
            '': [''],
            'Creating Scenario Charts:': [''],
            '1. Select scenario data': [''],
            '2. Insert > Bar Chart': [''],
            '3. Add data labels': [''],
            '4. Format with scenario names': [''],
            '': [''],
            'Decision Implications:': [''],
            '• Compare cost-benefit of different strategies': [''],
            '• Assess risk of worst-case scenarios': [''],
            '• Plan resource allocation based on scenarios': ['']
        })

        scenario_combined = pd.concat([scenarios, pd.DataFrame({col: [''] for col in scenarios.columns}, index=[0])], ignore_index=True)
        scenario_combined = pd.concat([scenario_combined, scenario_instructions], ignore_index=True)

        scenario_combined.to_excel(writer, sheet_name='Scenario_Analysis', index=False)

        # Sheet 7: Decision Tree Analysis
        decision_tree = pd.DataFrame({
            'Decision Tree - Treatment Choice': [''],
            'Clinical Scenario': ['Choosing between two treatments for hypertension'],
            '': [''],
            'Treatment Options': [''],
            '• Treatment A: Standard medication (₹500/month)': [''],
            '• Treatment B: New medication (₹1200/month)': [''],
            '': [''],
            'Outcomes': [''],
            '• Success: BP controlled (<140/90)': [''],
            '• Failure: BP not controlled': [''],
            '': [''],
            'Probabilities & Payoffs': [''],
            'Treatment A:': [''],
            '• Success probability: 75%': [''],
            '• Payoff: ₹500/month (cost) + health benefit': [''],
            '• Failure probability: 25%': [''],
            '• Payoff: ₹500/month + additional treatment costs': [''],
            '': [''],
            'Treatment B:': [''],
            '• Success probability: 85%': [''],
            '• Payoff: ₹1200/month (cost) + health benefit': [''],
            '• Failure probability: 15%': [''],
            '• Payoff: ₹1200/month + additional treatment costs': [''],
            '': [''],
            'Expected Value Calculation:': [''],
            'EV_A = (0.75 × Payoff_A_success) + (0.25 × Payoff_A_failure)': [''],
            'EV_B = (0.85 × Payoff_B_success) + (0.15 × Payoff_B_failure)': [''],
            'Choose treatment with higher expected value': ['']
        })

        decision_tree.to_excel(writer, sheet_name='Decision_Tree', index=False)

        # Sheet 8: Monte Carlo Simulation
        monte_carlo_instructions = pd.DataFrame({
            'Monte Carlo Simulation - Vaccine Program Uncertainty': [''],
            'Purpose': ['Account for uncertainty in planning'],
            '': [''],
            'Key Parameters with Uncertainty:': [''],
            '• Vaccine effectiveness: 60% ± 20%': [''],
            '• Coverage rate: 70% ± 15%': [''],
            '• Disease transmission: Base rate ± 30%': [''],
            '': [''],
            'Simulation Steps:': [''],
            '1. For each trial (1000+ times):': [''],
            '   a. Randomly sample effectiveness from normal distribution': [''],
            '   b. Randomly sample coverage from normal distribution': [''],
            '   c. Randomly sample transmission from normal distribution': [''],
            '   d. Calculate outcomes for that scenario': [''],
            '2. Collect results from all trials': [''],
            '3. Analyze distribution of outcomes': [''],
            '': [''],
            'Excel Implementation:': [''],
            '• Use RAND() or NORM.INV(RAND(), mean, sd)': [''],
            '• Copy formulas down for many trials (1000+)': [''],
            '• Create histograms of results': [''],
            '• Calculate confidence intervals': [''],
            '': [''],
            'Interpretation:': [''],
            '• Mean outcome = expected value': [''],
            '• Standard deviation = uncertainty level': [''],
            '• Percentiles show risk levels (e.g., 95th percentile = worst case)': ['']
        })

        monte_carlo_instructions.to_excel(writer, sheet_name='Monte_Carlo', index=False)

        # Sheet 9: Summary and Applications
        summary_df = pd.DataFrame({
            'Advanced Excel Analysis Summary': [''],
            'Tools Covered': [''],
            '1. Sensitivity Analysis': ['Test input changes on outcomes'],
            '2. Excel Solver': ['Optimization under constraints'],
            '3. Survival Analysis': ['Time-to-event data analysis'],
            '4. Scenario Analysis': ['Compare different future scenarios'],
            '5. Decision Trees': ['Structured decision-making'],
            '6. Monte Carlo': ['Uncertainty analysis'],
            '': [''],
            'Public Health Applications': [''],
            '• Resource allocation optimization': [''],
            '• Program planning under uncertainty': [''],
            '• Clinical trial analysis': [''],
            '• Policy decision support': [''],
            '• Risk assessment and management': [''],
            '': [''],
            'Excel Functions Used': [''],
            '• What-If Analysis tools': [''],
            '• Solver Add-in': [''],
            '• Statistical functions': [''],
            '• RAND() and probability distributions': [''],
            '• Charting and visualization': [''],
            '': [''],
            'Limitations & Best Practices': [''],
            '• Excel Solver requires Add-in installation': [''],
            '• Complex models may need specialized software': [''],
            '• Always validate assumptions and data': [''],
            '• Use sensitivity analysis to test robustness': [''],
            '• Document all assumptions clearly': ['']
        })

        summary_df.to_excel(writer, sheet_name='Summary', index=False)

    print(f"Created advanced analysis Excel tool: {excel_file}")
    return excel_file

if __name__ == "__main__":
    create_advanced_excel_tool()
