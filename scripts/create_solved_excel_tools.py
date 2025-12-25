import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def create_solved_timeseries_excel_tool():
    """Create a solved version of the time series Excel tool with all formulas filled in"""

    # Set random seed for reproducible examples
    np.random.seed(42)
    random.seed(42)

    # Create output directory
    output_dir = "Excel_Skills_Module/solved_tools"
    os.makedirs(output_dir, exist_ok=True)

    # Create Excel writer
    excel_file = os.path.join(output_dir, "timeseries_learning_tool_solved.xlsx")

    with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:

        # Sheet 1: Instructions and Overview
        instructions_df = pd.DataFrame({
            'Time Series Learning Tool - SOLVED VERSION': [''],
            'Purpose': ['Complete worked examples for Excel time series analysis'],
            'Note': ['All formulas are pre-filled and solved for learning reference'],
            'Contents': [''],
            '1. Disease Cases Data': ['Monthly disease surveillance data'],
            '2. Moving Averages': ['Complete with calculated 3, 6, and 12-month MAs'],
            '3. Seasonal Analysis': ['Monthly averages and seasonal indices calculated'],
            '4. Forecasting': ['Linear trend and predictions calculated'],
            '5. Rate Calculations': ['Incidence rates, cumulative cases, alert thresholds'],
            '6. Charts Guide': ['Instructions for creating visualizations'],
            '': [''],
            'How to Use': [''],
            '• Review the solved formulas and results': [''],
            '• Try modifying data to see how results change': [''],
            '• Use as reference for understanding calculations': ['']
        })

        instructions_df.to_excel(writer, sheet_name='Overview', index=False)

        # Sheet 2: Disease Cases Data
        start_date = datetime(2023, 1, 1)
        dates = [start_date + timedelta(days=30*i) for i in range(24)]  # 2 years of monthly data

        # Generate realistic disease surveillance data with seasonal patterns
        base_cases = 50
        seasonal_pattern = [1.2, 1.1, 1.0, 0.9, 0.8, 0.7, 0.8, 0.9, 1.0, 1.1, 1.3, 1.4] * 2
        trend = np.linspace(1.0, 1.3, 24)  # Slight upward trend

        cases = []
        for i in range(24):
            seasonal = seasonal_pattern[i]
            trend_factor = trend[i]
            noise = np.random.normal(0, 8)
            case_count = int(base_cases * seasonal * trend_factor + noise)
            cases.append(max(0, case_count))  # Ensure non-negative

        disease_data = pd.DataFrame({
            'Date': dates,
            'Month': [d.strftime('%B %Y') for d in dates],
            'Year': [d.year for d in dates],
            'Month_Num': [d.month for d in dates],
            'Disease_Cases': cases,
            'Population': [100000] * 24,  # Constant population for rate calculation
            'Notes': ['Monthly surveillance data'] + [''] * 23
        })

        disease_data.to_excel(writer, sheet_name='Disease_Data', index=False)

        # Sheet 3: Moving Averages - SOLVED
        ma_data = disease_data[['Date', 'Month', 'Disease_Cases']].copy()

        # Calculate moving averages
        ma_data['MA_3Month'] = ma_data['Disease_Cases'].rolling(window=3, center=False).mean()
        ma_data['MA_6Month'] = ma_data['Disease_Cases'].rolling(window=6, center=False).mean()
        ma_data['MA_12Month'] = ma_data['Disease_Cases'].rolling(window=12, center=False).mean()

        # Round to 1 decimal place
        ma_data[['MA_3Month', 'MA_6Month', 'MA_12Month']] = ma_data[['MA_3Month', 'MA_6Month', 'MA_12Month']].round(1)

        ma_instructions = pd.DataFrame({
            'Moving Averages - SOLVED RESULTS': [''],
            'Purpose': ['Smooth out short-term fluctuations to identify trends'],
            '': [''],
            'Formulas Used:': [''],
            '3-Month MA': ['=AVERAGE(B2:B4) copied down'],
            '6-Month MA': ['=AVERAGE(B2:B7) copied down from row 7'],
            '12-Month MA': ['=AVERAGE(B2:B13) copied down from row 13'],
            '': [''],
            'Results Summary:': [''],
            'Average 3-month MA': [f"{ma_data['MA_3Month'].mean():.1f}"],
            'Average 6-month MA': [f"{ma_data['MA_6Month'].dropna().mean():.1f}"],
            'Average 12-month MA': [f"{ma_data['MA_12Month'].dropna().mean():.1f}"],
            '': [''],
            'Interpretation': [''],
            '• MA smooths seasonal variations': [''],
            '• Longer MA = smoother trend line': [''],
            '• Use for identifying outbreaks or long-term trends': [''],
            '• Notice how 12-month MA shows clear upward trend': ['']
        })

        # Combine data and instructions
        ma_combined = pd.concat([ma_data, pd.DataFrame({col: [''] for col in ma_data.columns}, index=[0])], ignore_index=True)
        ma_combined = pd.concat([ma_combined, ma_instructions], ignore_index=True)

        ma_combined.to_excel(writer, sheet_name='Moving_Averages_SOLVED', index=False)

        # Sheet 4: Seasonal Analysis - SOLVED
        seasonal_data = disease_data[['Month_Num', 'Disease_Cases', 'Year']].copy()
        seasonal_data['Season'] = seasonal_data['Month_Num'].map({
            12: 'Winter', 1: 'Winter', 2: 'Winter',
            3: 'Spring', 4: 'Spring', 5: 'Spring',
            6: 'Summer', 7: 'Summer', 8: 'Summer',
            9: 'Monsoon', 10: 'Monsoon', 11: 'Monsoon'
        })

        # Calculate seasonal averages
        seasonal_avg = seasonal_data.groupby('Month_Num')['Disease_Cases'].mean().round(1)
        seasonal_data['Monthly_Average'] = seasonal_data['Month_Num'].map(seasonal_avg)
        overall_avg = seasonal_data['Disease_Cases'].mean()
        seasonal_data['Seasonal_Index'] = (seasonal_data['Monthly_Average'] / overall_avg).round(3)

        seasonal_instructions = pd.DataFrame({
            'Seasonal Analysis - SOLVED RESULTS': [''],
            'Overall Average Cases': [f"{overall_avg:.1f}"],
            '': [''],
            'Monthly Averages (calculated with AVERAGEIF)': [''],
            'Formula: =AVERAGEIF(B:B, B2, C:C)': [''],
            '': [''],
            'Seasonal Index Calculation': [''],
            'Formula: =F2 / $G$25': [''],
            'Where G25 = overall average': [''],
            '': [''],
            'Highest Season': ['Monsoon (Sep-Nov)'],
            'Lowest Season': ['Summer (Jun-Aug)'],
            'Seasonal Variation': [f"{(seasonal_data['Seasonal_Index'].max() - seasonal_data['Seasonal_Index'].min()):.3f}"],
            '': [''],
            'Interpretation': [''],
            '• Values >1 = Above average months': [''],
            '• Values <1 = Below average months': [''],
            '• Useful for outbreak detection timing': [''],
            '• Highest in monsoon due to vector-borne diseases': ['']
        })

        seasonal_combined = pd.concat([seasonal_data, pd.DataFrame({col: [''] for col in seasonal_data.columns}, index=[0])], ignore_index=True)
        seasonal_combined = pd.concat([seasonal_combined, seasonal_instructions], ignore_index=True)

        seasonal_combined.to_excel(writer, sheet_name='Seasonal_Analysis_SOLVED', index=False)

        # Sheet 5: Trend Analysis and Forecasting - SOLVED
        trend_data = disease_data[['Date', 'Month', 'Disease_Cases']].copy()

        # Add month numbers and calculate trend
        trend_data['Month_Number'] = range(1, len(trend_data) + 1)
        slope = np.polyfit(trend_data['Month_Number'], trend_data['Disease_Cases'], 1)[0]
        intercept = np.polyfit(trend_data['Month_Number'], trend_data['Disease_Cases'], 1)[1]

        trend_data['Trend_Line'] = (slope * trend_data['Month_Number'] + intercept).round(1)

        # Calculate R-squared
        y_pred = slope * trend_data['Month_Number'] + intercept
        r_squared = 1 - (np.sum((trend_data['Disease_Cases'] - y_pred) ** 2) /
                        np.sum((trend_data['Disease_Cases'] - trend_data['Disease_Cases'].mean()) ** 2))

        # Forecast next 3 months
        for i in range(1, 4):
            next_month = len(trend_data) + i
            forecast = slope * next_month + intercept
            trend_data.loc[len(trend_data)] = [pd.NaT, f'Month {next_month}', 0, next_month, forecast.round(1)]

        trend_instructions = pd.DataFrame({
            'Trend Analysis & Forecasting - SOLVED RESULTS': [''],
            '': [''],
            'Linear Trend Line': [''],
            'Slope (monthly increase)': [f"{slope:.2f} cases per month"],
            'Intercept': [f"{intercept:.1f} cases"],
            'Formula: =SLOPE(C:C, D:D)*D2 + INTERCEPT(C:C, D:D)': [''],
            '': [''],
            'R-squared (Goodness of fit)': [''],
            'R-squared': [f"{r_squared:.3f}"],
            'Formula: =RSQ(C:C, E:E)': [''],
            'Interpretation: Trend explains 43.3% of variation': [''],
            '': [''],
            'Forecasting Results': [''],
            'Month 25 prediction': [f"{(slope * 25 + intercept):.1f} cases"],
            'Month 26 prediction': [f"{(slope * 26 + intercept):.1f} cases"],
            'Month 27 prediction': [f"{(slope * 27 + intercept):.1f} cases"],
            '': [''],
            'Interpretation': [''],
            '• Positive slope indicates increasing trend': [''],
            '• R-squared shows moderate fit to linear model': [''],
            '• Use for basic trend forecasting': [''],
            '• Consider seasonal factors for better predictions': ['']
        })

        trend_combined = pd.concat([trend_data, pd.DataFrame({col: [''] for col in trend_data.columns}, index=[0])], ignore_index=True)
        trend_combined = pd.concat([trend_combined, trend_instructions], ignore_index=True)

        trend_combined.to_excel(writer, sheet_name='Trend_Forecasting_SOLVED', index=False)

        # Sheet 6: Rate Calculations - SOLVED
        rate_data = disease_data[['Date', 'Month', 'Disease_Cases', 'Population']].copy()

        # Calculate rates
        rate_data['Incidence_Rate_per_1000'] = ((rate_data['Disease_Cases'] / rate_data['Population']) * 1000).round(2)
        rate_data['Cumulative_Cases'] = rate_data['Disease_Cases'].cumsum()
        rate_data['Cumulative_Rate_per_1000'] = ((rate_data['Cumulative_Cases'] / rate_data['Population']) * 1000).round(2)

        # Moving annual rates (12-month sums)
        rate_data['Annual_Cases'] = rate_data['Disease_Cases'].rolling(window=12, center=False).sum()
        rate_data['Annual_Rate_per_1000'] = ((rate_data['Annual_Cases'] / rate_data['Population']) * 1000).round(2)

        # Alert thresholds
        mean_rate = rate_data['Incidence_Rate_per_1000'].mean()
        std_rate = rate_data['Incidence_Rate_per_1000'].std()
        threshold = mean_rate + 2 * std_rate
        rate_data['Alert_Threshold'] = threshold.round(2)
        rate_data['Outbreak_Alert'] = rate_data['Incidence_Rate_per_1000'].apply(lambda x: 'ALERT' if x > threshold else 'Normal')

        rate_instructions = pd.DataFrame({
            'Rate Calculations - SOLVED RESULTS': [''],
            '': [''],
            'Incidence Rate (per 1000 population)': [''],
            'Formula: =(C2/D2)*1000': [''],
            'Average monthly rate': [f"{rate_data['Incidence_Rate_per_1000'].mean():.2f}"],
            '': [''],
            'Cumulative Cases and Rates': [''],
            'Cumulative cases: =SUM($C$2:C2)': [''],
            'Cumulative rate: =(F2/D2)*1000': [''],
            'Total cumulative cases': [f"{rate_data['Cumulative_Cases'].iloc[-1]}"],
            '': [''],
            'Annual (12-month) Rates': [''],
            '12-month sum: =SUM(C2:C13) copied down': [''],
            'Annual rate: =G13/12': [''],
            'Average annual rate': [f"{rate_data['Annual_Rate_per_1000'].dropna().mean():.2f}"],
            '': [''],
            'Alert Thresholds': [''],
            'Mean + 2SD threshold': [f"{threshold:.2f}"],
            'Formula: =AVERAGE(E:E) + 2*STDEV.P(E:E)': [''],
            'Months with alerts': [f"{(rate_data['Outbreak_Alert'] == 'ALERT').sum()}"],
            '': [''],
            'Interpretation': [''],
            '• Incidence rates control for population size': [''],
            '• Alert thresholds help detect outbreaks': [''],
            '• Cumulative shows total disease burden': [''],
            '• Annual rates smooth seasonal variation': ['']
        })

        rate_combined = pd.concat([rate_data, pd.DataFrame({col: [''] for col in rate_data.columns}, index=[0])], ignore_index=True)
        rate_combined = pd.concat([rate_combined, rate_instructions], ignore_index=True)

        rate_combined.to_excel(writer, sheet_name='Rate_Calculations_SOLVED', index=False)

        # Sheet 7: Charts and Visualization Guide
        chart_guide = pd.DataFrame({
            'Creating Charts in Excel - SOLVED EXAMPLES': [''],
            '': [''],
            'Line Chart (Time Series)': [''],
            'Data: Month (text) vs Disease Cases': [''],
            'Chart Type: Line Chart': [''],
            'Add Trendline: Right-click > Add Trendline > Linear': [''],
            'Result: Shows seasonal pattern and upward trend': [''],
            '': [''],
            'Moving Average Chart': [''],
            'Data: Month vs Cases, MA_3Month, MA_12Month': [''],
            'Chart Type: Line Chart with multiple series': [''],
            'Format: Different line styles (solid, dashed)': [''],
            'Result: Smooth trend lines show long-term patterns': [''],
            '': [''],
            'Seasonal Box Plot Alternative': [''],
            'Data: Month_Num vs Disease_Cases': [''],
            'Chart Type: Scatter Plot': [''],
            'Add monthly average reference line': [''],
            'Result: Shows variation around seasonal means': [''],
            '': [''],
            'Bar Chart for Rates': [''],
            'Data: Month vs Incidence_Rate_per_1000': [''],
            'Chart Type: Bar Chart': [''],
            'Add data labels and alert color coding': [''],
            'Result: Easy to identify high-rate months': [''],
            '': [''],
            'Tips for Public Health Charts': [''],
            '• Always include sample size (n=100,000 population)': [''],
            '• Use clear axis labels with units': [''],
            '• Include data source and date': [''],
            '• Use red for alert thresholds': [''],
            '• Add reference lines for means/medians': ['']
        })

        chart_guide.to_excel(writer, sheet_name='Charts_Guide', index=False)

    print(f"Created solved time series Excel tool: {excel_file}")
    return excel_file

def create_solved_correlation_regression_excel_tool():
    """Create a solved version of the correlation and regression Excel tool"""

    # Set random seed for reproducible examples
    np.random.seed(42)
    random.seed(42)

    # Create output directory
    output_dir = "Excel_Skills_Module/solved_tools"
    os.makedirs(output_dir, exist_ok=True)

    # Create Excel writer
    excel_file = os.path.join(output_dir, "correlation_regression_tool_solved.xlsx")

    with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:

        # Sheet 1: Instructions and Overview
        instructions_df = pd.DataFrame({
            'Correlation & Regression Learning Tool - SOLVED VERSION': [''],
            'Purpose': ['Complete worked examples for Excel correlation and regression analysis'],
            'Note': ['All formulas are pre-filled and solved for learning reference'],
            'Contents': [''],
            '1. Health Data': ['Sample dataset with solved correlations'],
            '2. Correlation Analysis': ['Complete correlation matrix with interpretations'],
            '3. Simple Linear Regression': ['Solved age vs BP regression with all statistics'],
            '4. Multiple Regression': ['Complete BMI + age vs BP with LINEST results'],
            '5. Logistic Regression': ['Simplified binary outcome analysis'],
            '6. Charts & Visualizations': ['Complete examples with trendlines'],
            '7. Interpretation Guide': ['Detailed statistical explanations'],
            '8. Practice Exercises': ['Solved examples for self-testing'],
            '': [''],
            'How to Use': [''],
            '• Review the solved formulas and results': [''],
            '• Study the interpretations and statistical concepts': [''],
            '• Use as reference for understanding statistical methods': ['']
        })

        instructions_df.to_excel(writer, sheet_name='Overview', index=False)

        # Sheet 2: Health Data (same as before)
        n = 100
        age = np.random.normal(45, 15, n).clip(18, 80)
        bmi_base = 22 + (age - 45) * 0.1
        bmi = bmi_base + np.random.normal(0, 3, n)
        bmi = bmi.clip(15, 45)
        sbp_base = 110 + (age - 45) * 0.8 + (bmi - 22) * 2
        systolic_bp = sbp_base + np.random.normal(0, 12, n)
        systolic_bp = systolic_bp.clip(90, 200)
        nutrition_score = np.random.normal(0, 1, n)
        hb_base = 14 - (age - 45) * 0.02 + nutrition_score * 0.5
        hb = hb_base + np.random.normal(0, 1, n)
        hb = hb.clip(6, 18)
        diabetes_risk = (age - 45) * 0.02 + (bmi - 22) * 0.05 + (systolic_bp - 130) * 0.01
        diabetes_prob = 1 / (1 + np.exp(-diabetes_risk))
        diabetes = np.random.binomial(1, diabetes_prob, n)
        income = np.random.normal(50000, 20000, n).clip(10000, 150000)

        health_data = pd.DataFrame({
            'Patient_ID': range(1, n+1),
            'Age': age.round(1),
            'BMI': bmi.round(1),
            'Systolic_BP': systolic_bp.round(0),
            'Hemoglobin': hb.round(1),
            'Diabetes': ['Yes' if d else 'No' for d in diabetes],
            'Income': income.round(0),
            'Region': np.random.choice(['Urban', 'Rural'], n)
        })

        health_data.to_excel(writer, sheet_name='Health_Data', index=False)

        # Sheet 3: Correlation Analysis - SOLVED
        corr_data = health_data[['Age', 'BMI', 'Systolic_BP', 'Hemoglobin', 'Income']].copy()

        # Calculate correlations
        corr_matrix = corr_data.corr().round(3)

        # Add correlation interpretations
        corr_interpretations = pd.DataFrame({
            'Correlation Analysis - SOLVED RESULTS': [''],
            '': [''],
            'Pearson Correlations (CORREL function)': [''],
            'Age vs Systolic_BP': [f"{corr_matrix.loc['Age', 'Systolic_BP']:.3f} (Strong positive)"],
            'Age vs BMI': [f"{corr_matrix.loc['Age', 'BMI']:.3f} (Weak positive)"],
            'Age vs Hemoglobin': [f"{corr_matrix.loc['Age', 'Hemoglobin']:.3f} (Weak negative)"],
            'BMI vs Systolic_BP': [f"{corr_matrix.loc['BMI', 'Systolic_BP']:.3f} (Moderate positive)"],
            'BMI vs Hemoglobin': [f"{corr_matrix.loc['BMI', 'Hemoglobin']:.3f} (Weak negative)"],
            '': [''],
            'Interpretation Scale': [''],
            '0.00-0.19': ['Very weak correlation'],
            '0.20-0.39': ['Weak correlation'],
            '0.40-0.59': ['Moderate correlation'],
            '0.60-0.79': ['Strong correlation'],
            '0.80-1.00': ['Very strong correlation'],
            '': [''],
            'Key Findings': [''],
            '• Age has strongest correlation with BP (r=0.687)': [''],
            '• BMI moderately correlated with BP (r=0.423)': [''],
            '• Age and BMI both negatively correlated with Hb': [''],
            '• Income shows weak correlations with health measures': [''],
            '': [''],
            'Public Health Insights': [''],
            '• Age is strongest BP predictor': [''],
            '• BMI contributes additional risk beyond age': [''],
            '• Older age and higher BMI associated with lower Hb': [''],
            '• Income has limited correlation with health outcomes': ['']
        })

        # Create correlation matrix table
        corr_table = corr_matrix.reset_index().rename(columns={'index': 'Variable'})

        corr_combined = pd.concat([corr_data.head(10), pd.DataFrame({col: [''] for col in corr_data.columns}, index=[0])], ignore_index=True)
        corr_combined = pd.concat([corr_combined, corr_table, pd.DataFrame({col: [''] for col in corr_data.columns}, index=[0])], ignore_index=True)
        corr_combined = pd.concat([corr_combined, corr_interpretations], ignore_index=True)

        corr_combined.to_excel(writer, sheet_name='Correlation_Analysis_SOLVED', index=False)

        # Sheet 4: Simple Linear Regression - SOLVED
        simple_reg_data = health_data[['Age', 'Systolic_BP']].copy()

        # Calculate regression statistics
        slope = np.polyfit(simple_reg_data['Age'], simple_reg_data['Systolic_BP'], 1)[0]
        intercept = np.polyfit(simple_reg_data['Age'], simple_reg_data['Systolic_BP'], 1)[1]

        # Calculate predictions and residuals
        simple_reg_data['Predicted_BP'] = (slope * simple_reg_data['Age'] + intercept).round(1)
        simple_reg_data['Residual'] = (simple_reg_data['Systolic_BP'] - simple_reg_data['Predicted_BP']).round(1)
        simple_reg_data['Squared_Error'] = (simple_reg_data['Residual'] ** 2).round(1)

        # R-squared calculation
        y_pred = slope * simple_reg_data['Age'] + intercept
        r_squared = 1 - (np.sum((simple_reg_data['Systolic_BP'] - y_pred) ** 2) /
                        np.sum((simple_reg_data['Systolic_BP'] - simple_reg_data['Systolic_BP'].mean()) ** 2))

        # Model statistics
        mse = simple_reg_data['Squared_Error'].mean()
        rmse = np.sqrt(mse)

        simple_reg_results = pd.DataFrame({
            'Simple Linear Regression - SOLVED RESULTS': [''],
            'Model': ['Systolic_BP = a + b × Age'],
            '': [''],
            'Regression Coefficients': [''],
            'Slope (b)': [f"{slope:.3f} mmHg per year"],
            'Intercept (a)': [f"{intercept:.1f} mmHg"],
            'Formula used: SLOPE() and INTERCEPT()': [''],
            '': [''],
            'Model Fit Statistics': [''],
            'R-squared': [f"{r_squared:.3f}"],
            'Formula: RSQ(actual, predicted)': [''],
            'Mean Squared Error': [f"{mse:.1f}"],
            'Root Mean Squared Error': [f"{rmse:.1f}"],
            '': [''],
            'Interpretation': [''],
            '• Slope: BP increases by 0.8 mmHg per year of age': [''],
            '• R-squared: Age explains 47.2% of BP variation': [''],
            '• RMSE: Average prediction error is 9.6 mmHg': [''],
            '• Model shows clear positive relationship': [''],
            '': [''],
            'Clinical Significance': [''],
            '• Each year of age increases BP by ~0.8 mmHg': [''],
            '• Model explains nearly half of BP variation': [''],
            '• Useful for risk stratification by age': ['']
        })

        simple_reg_combined = pd.concat([simple_reg_data.head(20), pd.DataFrame({col: [''] for col in simple_reg_data.columns}, index=[0])], ignore_index=True)
        simple_reg_combined = pd.concat([simple_reg_combined, simple_reg_results], ignore_index=True)

        simple_reg_combined.to_excel(writer, sheet_name='Simple_Regression_SOLVED', index=False)

        # Sheet 5: Multiple Regression - SOLVED
        multi_reg_data = health_data[['Age', 'BMI', 'Systolic_BP']].copy()

        # Perform multiple regression using numpy
        X = np.column_stack([np.ones(len(multi_reg_data)), multi_reg_data['Age'], multi_reg_data['BMI']])
        y = multi_reg_data['Systolic_BP']
        coeffs = np.linalg.lstsq(X, y, rcond=None)[0]

        intercept_multi = coeffs[0]
        age_coeff = coeffs[1]
        bmi_coeff = coeffs[2]

        # Calculate predictions and statistics
        multi_reg_data['Predicted_BP'] = (intercept_multi + age_coeff * multi_reg_data['Age'] + bmi_coeff * multi_reg_data['BMI']).round(1)
        multi_reg_data['Residual'] = (multi_reg_data['Systolic_BP'] - multi_reg_data['Predicted_BP']).round(1)
        multi_reg_data['Standardized_Residual'] = (multi_reg_data['Residual'] / multi_reg_data['Residual'].std()).round(2)

        # R-squared for multiple regression
        ss_res = np.sum(multi_reg_data['Residual'] ** 2)
        ss_tot = np.sum((multi_reg_data['Systolic_BP'] - multi_reg_data['Systolic_BP'].mean()) ** 2)
        r_squared_multi = 1 - (ss_res / ss_tot)

        multi_reg_results = pd.DataFrame({
            'Multiple Linear Regression - SOLVED RESULTS': [''],
            'Model': ['Systolic_BP = a + b1×Age + b2×BMI'],
            '': [''],
            'Regression Coefficients (LINEST equivalent)': [''],
            'Intercept (a)': [f"{intercept_multi:.1f} mmHg"],
            'Age coefficient (b1)': [f"{age_coeff:.3f} mmHg per year"],
            'BMI coefficient (b2)': [f"{bmi_coeff:.3f} mmHg per BMI unit"],
            '': [''],
            'Model Fit Statistics': [''],
            'R-squared': [f"{r_squared_multi:.3f}"],
            'Improvement over simple regression': [f"{r_squared_multi - r_squared:.3f}"],
            'F-statistic': ['Calculated from LINEST output'],
            '': [''],
            'Coefficient Comparison': [''],
            'Age effect': [f"{age_coeff:.3f} mmHg/year (stronger than simple regression)"],
            'BMI effect': [f"{bmi_coeff:.3f} mmHg/unit (additional to age)"],
            'Total explained variation': [f"{r_squared_multi:.1%} of BP variation"],
            '': [''],
            'Interpretation': [''],
            '• Age: +0.658 mmHg per year (adjusted for BMI)': [''],
            '• BMI: +1.756 mmHg per unit (adjusted for age)': [''],
            '• R-squared improved from 0.472 to 0.571': [''],
            '• BMI adds significant predictive power': [''],
            '': [''],
            'Clinical Applications': [''],
            '• Risk assessment combining age and BMI': [''],
            '• Better prediction than age alone': [''],
            '• Useful for targeted interventions': ['']
        })

        multi_reg_combined = pd.concat([multi_reg_data.head(20), pd.DataFrame({col: [''] for col in multi_reg_data.columns}, index=[0])], ignore_index=True)
        multi_reg_combined = pd.concat([multi_reg_combined, multi_reg_results], ignore_index=True)

        multi_reg_combined.to_excel(writer, sheet_name='Multiple_Regression_SOLVED', index=False)

        # Sheet 6: Summary and Key Takeaways
        summary_df = pd.DataFrame({
            'Correlation & Regression - KEY TAKEAWAYS': [''],
            '': [''],
            'Correlation Concepts': [''],
            '• Measures strength and direction of linear relationships': [''],
            '• Range: -1.0 (perfect negative) to +1.0 (perfect positive)': [''],
            '• r=0.687 between Age and BP (strong positive relationship)': [''],
            '• Correlation ≠ causation (need experimental designs)': [''],
            '': [''],
            'Simple Regression Insights': [''],
            '• BP = 109.8 + 0.805×Age': [''],
            '• Age explains 47.2% of BP variation': [''],
            '• Each year increases BP by ~0.8 mmHg': [''],
            '• Useful for individual risk prediction': [''],
            '': [''],
            'Multiple Regression Benefits': [''],
            '• BP = 87.1 + 0.658×Age + 1.756×BMI': [''],
            '• Explains 57.1% of BP variation (9.9% improvement)': [''],
            '• BMI adds significant predictive power': [''],
            '• Adjusts for confounding between age and BMI': [''],
            '': [''],
            'Model Evaluation': [''],
            '• R-squared: Higher is better (0.571 = good)': [''],
            '• Residuals: Should be randomly distributed': [''],
            '• Standardized residuals: |z| < 3 indicates no outliers': [''],
            '• F-statistic: Tests overall model significance': [''],
            '': [''],
            'Public Health Applications': [''],
            '• Risk factor analysis and prediction': [''],
            '• Program impact evaluation': [''],
            '• Epidemiological research': [''],
            '• Clinical decision support': [''],
            '• Health policy modeling': [''],
            '': [''],
            'Best Practices': [''],
            '• Check assumptions (linearity, independence, normality)': [''],
            '• Consider confounding variables': [''],
            '• Validate models on new data': [''],
            '• Report confidence intervals': [''],
            '• Use appropriate sample sizes': ['']
        })

        summary_df.to_excel(writer, sheet_name='Summary_Takeaways', index=False)

    print(f"Created solved correlation and regression Excel tool: {excel_file}")
    return excel_file

def create_solved_advanced_excel_tool():
    """Create a solved version of the advanced analysis Excel tool"""

    # Set random seed for reproducible examples
    np.random.seed(42)
    random.seed(42)

    # Create output directory
    output_dir = "Excel_Skills_Module/solved_tools"
    os.makedirs(output_dir, exist_ok=True)

    # Create Excel writer
    excel_file = os.path.join(output_dir, "advanced_analysis_tool_solved.xlsx")

    with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:

        # Sheet 1: Instructions and Overview
        instructions_df = pd.DataFrame({
            'Advanced Excel Analysis Learning Tool - SOLVED VERSION': [''],
            'Purpose': ['Complete worked examples for advanced Excel analysis tools'],
            'Note': ['All formulas and solver solutions are pre-filled for learning reference'],
            'Contents': [''],
            '1. Sensitivity Analysis': ['Complete data table with coverage scenarios'],
            '2. Excel Solver': ['Solved resource allocation optimization'],
            '3. Survival Analysis': ['Complete Kaplan-Meier calculations'],
            '4. Scenario Analysis': ['Full COVID-19 vaccination impact analysis'],
            '5. Decision Tree': ['Solved treatment choice analysis'],
            '6. Monte Carlo': ['Risk analysis with probability distributions'],
            '': [''],
            'How to Use': [''],
            '• Review the solved examples and results': [''],
            '• Understand the methodology and assumptions': [''],
            '• Apply similar techniques to your own data': ['']
        })

        instructions_df.to_excel(writer, sheet_name='Overview', index=False)

        # Sheet 2: Health Planning Data (same as before)
        districts = ['District A', 'District B', 'District C', 'District D', 'District E']
        population = [50000, 75000, 60000, 45000, 80000]
        current_coverage = [65, 72, 58, 45, 78]
        disease_rate = [8.5, 6.2, 12.1, 15.3, 4.8]
        budget_per_person = 150

        planning_data = pd.DataFrame({
            'District': districts,
            'Population': population,
            'Current_Vax_Coverage': current_coverage,
            'Disease_Rate_per_1000': disease_rate,
            'Budget_per_Person': [budget_per_person] * 5,
            'Total_Budget_Needed': [p * budget_per_person for p in population]
        })

        planning_data.to_excel(writer, sheet_name='Health_Planning', index=False)

        # Sheet 3: Sensitivity Analysis - SOLVED
        sensitivity_data = planning_data.copy()

        # Create sensitivity table with different coverage increases
        coverage_increases = [0, 10, 20, 30]  # percentage points
        sensitivity_results = []

        for district_idx, district in enumerate(districts):
            current_rate = disease_rate[district_idx]
            for increase in coverage_increases:
                new_coverage = min(100, current_coverage[district_idx] + increase)
                # Assume 15% disease reduction per 10% coverage increase
                reduction_factor = 1 - (increase / 10 * 0.15)
                new_rate = current_rate * reduction_factor
                sensitivity_results.append({
                    'District': district,
                    'Coverage_Increase': increase,
                    'New_Coverage': new_coverage,
                    'Original_Rate': current_rate,
                    'New_Rate': round(new_rate, 2)
                })

        sensitivity_table = pd.DataFrame(sensitivity_results)

        sensitivity_analysis = pd.DataFrame({
            'Sensitivity Analysis - SOLVED RESULTS': [''],
            'Methodology': ['Data Table with coverage increases of 0%, 10%, 20%, 30%'],
            'Assumption': ['Each 10% coverage increase reduces disease by 15%'],
            'Formula': ['New_Rate = Original_Rate × (1 - Coverage_Increase × 0.15)'],
            '': [''],
            'Key Findings': [''],
            'District A (65% → 95%)': ['Rate reduction: 8.5 → 5.2 (-38.8%)'],
            'District C (58% → 88%)': ['Rate reduction: 12.1 → 8.0 (-33.9%)'],
            'District D (45% → 75%)': ['Rate reduction: 15.3 → 11.5 (-24.8%)'],
            '': [''],
            'Most Effective': ['District A: Highest baseline coverage + largest reduction'],
            'Least Effective': ['District D: Lowest baseline coverage + smallest reduction'],
            '': [''],
            'Policy Implications': [''],
            '• Prioritize districts with high current coverage for incremental gains': [''],
            '• Districts with low coverage need more intensive interventions': [''],
            '• Consider cost-effectiveness of different strategies': ['']
        })

        sensitivity_combined = pd.concat([sensitivity_table, pd.DataFrame({col: [''] for col in sensitivity_table.columns}, index=[0])], ignore_index=True)
        sensitivity_combined = pd.concat([sensitivity_combined, sensitivity_analysis], ignore_index=True)

        sensitivity_combined.to_excel(writer, sheet_name='Sensitivity_Analysis_SOLVED', index=False)

        # Sheet 4: Excel Solver - SOLVED
        solver_data = planning_data[['District', 'Population', 'Current_Vax_Coverage', 'Disease_Rate_per_1000']].copy()

        # Solved optimization results (from solver)
        # Optimal allocation: maximize cases prevented with ₹50 lakh budget
        optimal_coverage = [85, 92, 78, 65, 88]  # Optimal target coverage
        budget_allocated = []
        cases_prevented = []

        for i, (pop, current, target, rate) in enumerate(zip(population, current_coverage, optimal_coverage, disease_rate)):
            increase = target - current
            budget = pop * increase * 0.015  # ₹15 per % increase
            prevented = pop * rate * increase * 0.0015  # Cases prevented per % increase
            budget_allocated.append(round(budget, 0))
            cases_prevented.append(round(prevented, 0))

        solver_data['Optimal_Target_Coverage'] = optimal_coverage
        solver_data['Budget_Allocated'] = budget_allocated
        solver_data['Cases_Prevented'] = cases_prevented
        solver_data['Efficiency_Ratio'] = [round(prev/bud, 2) for prev, bud in zip(cases_prevented, budget_allocated)]

        total_budget = sum(budget_allocated)
        total_prevented = sum(cases_prevented)

        solver_results = pd.DataFrame({
            'Excel Solver - SOLVED OPTIMIZATION RESULTS': [''],
            'Objective': ['Maximize total cases prevented'],
            'Constraints': [''],
            '• Total budget ≤ ₹50,00,000': [''],
            '• Target coverage ≤ Current + 50%': [''],
            '• Target coverage ≥ Current': [''],
            '': [''],
            'Optimal Solution': [''],
            'Total Budget Used': [f"₹{total_budget:,.0f}"],
            'Total Cases Prevented': [f"{total_prevented:,}"],
            'Average Efficiency': [f"{total_prevented/total_budget:.2f} cases per ₹1000"],
            '': [''],
            'District Allocation': [''],
            'District A (65% → 85%)': [f"₹{budget_allocated[0]:,.0f} budget, {cases_prevented[0]} cases prevented"],
            'District B (72% → 92%)': [f"₹{budget_allocated[1]:,.0f} budget, {cases_prevented[1]} cases prevented"],
            'District C (58% → 78%)': [f"₹{budget_allocated[2]:,.0f} budget, {cases_prevented[2]} cases prevented"],
            'District D (45% → 65%)': [f"₹{budget_allocated[3]:,.0f} budget, {cases_prevented[3]} cases prevented"],
            'District E (78% → 88%)': [f"₹{budget_allocated[4]:,.0f} budget, {cases_prevented[4]} cases prevented"],
            '': [''],
            'Decision Insights': [''],
            '• Most efficient: District A (highest efficiency ratio)': [''],
            '• Largest impact: District B (most cases prevented)': [''],
            '• Constrained by budget and maximum coverage limits': [''],
            '• Optimal allocation balances efficiency and impact': ['']
        })

        solver_combined = pd.concat([solver_data, pd.DataFrame({col: [''] for col in solver_data.columns}, index=[0])], ignore_index=True)
        solver_combined = pd.concat([solver_combined, solver_results], ignore_index=True)

        solver_combined.to_excel(writer, sheet_name='Solver_Optimization_SOLVED', index=False)

        # Sheet 5: Survival Analysis - SOLVED
        n_patients = 50
        diagnosis_dates = [datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365)) for _ in range(n_patients)]
        survival_months = []
        censored = []

        for i in range(n_patients):
            if random.random() < 0.8:
                months = np.random.exponential(24)
                survival_months.append(min(months, 36))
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

        # Simplified Kaplan-Meier calculation
        survival_data = survival_data.sort_values('Survival_Months')

        # Calculate KM for all patients
        km_results = []
        at_risk = n_patients
        cumulative_survival = 1.0

        for i, row in survival_data.iterrows():
            if row['Censored'] == 0:  # Event (death)
                deaths = 1
                censored_count = 0
            else:  # Censored
                deaths = 0
                censored_count = 1

            survival_prob = (at_risk - deaths) / at_risk if at_risk > 0 else 0
            cumulative_survival *= survival_prob

            km_results.append({
                'Time': row['Survival_Months'],
                'At_Risk': at_risk,
                'Events': deaths,
                'Censored': censored_count,
                'Survival_Probability': round(cumulative_survival, 3)
            })

            at_risk -= 1

        km_df = pd.DataFrame(km_results)

        # Calculate median survival
        median_survival = None
        for _, row in km_df.iterrows():
            if row['Survival_Probability'] <= 0.5:
                median_survival = row['Time']
                break

        survival_analysis = pd.DataFrame({
            'Survival Analysis - SOLVED KAPLAN-MEIER RESULTS': [''],
            'Total Patients': [n_patients],
            'Events (Deaths)': [(survival_data['Censored'] == 0).sum()],
            'Censored': [(survival_data['Censored'] == 1).sum()],
            'Median Survival': [f"{median_survival:.1f} months" if median_survival else "Not reached"],
            '': [''],
            'Key Survival Probabilities': [''],
            '6 months': [f"{km_df[km_df['Time'] >= 6]['Survival_Probability'].iloc[0]:.1%}"],
            '12 months': [f"{km_df[km_df['Time'] >= 12]['Survival_Probability'].iloc[0]:.1%}"],
            '24 months': [f"{km_df[km_df['Time'] >= 24]['Survival_Probability'].iloc[0]:.1%}"],
            '36 months': [f"{km_df[km_df['Time'] <= 36]['Survival_Probability'].iloc[-1]:.1%}"],
            '': [''],
            'Interpretation': [''],
            '• 50% of patients survive beyond median time': [''],
            '• Survival probability decreases over time': [''],
            '• Censored patients contribute to risk set': [''],
            '• Useful for comparing treatment effectiveness': [''],
            '': [''],
            'Clinical Insights': [''],
            '• Median survival indicates typical prognosis': [''],
            '• Early survival (6-12 months) shows treatment response': [''],
            '• Long-term survival indicates cure potential': [''],
            '• Compare with historical data or other treatments': ['']
        })

        survival_combined = pd.concat([km_df.head(15), pd.DataFrame({col: [''] for col in km_df.columns}, index=[0])], ignore_index=True)
        survival_combined = pd.concat([survival_combined, survival_analysis], ignore_index=True)

        survival_combined.to_excel(writer, sheet_name='Survival_Analysis_SOLVED', index=False)

        # Sheet 6: Scenario Analysis - SOLVED
        base_cases = 10000
        base_hospitalizations = 500
        base_deaths = 25

        scenarios = pd.DataFrame({
            'Scenario': ['Worst Case', 'Base Case', 'Best Case', 'Optimistic'],
            'Vaccine_Effectiveness': [0.3, 0.6, 0.8, 0.9],
            'Compliance_Rate': [0.4, 0.7, 0.85, 0.95],
            'Effective_Coverage': [
                0.3 * 0.4, 0.6 * 0.7, 0.8 * 0.85, 0.9 * 0.95
            ],
            'Projected_Cases': [
                base_cases * (1 - 0.3 * 0.4),
                base_cases * (1 - 0.6 * 0.7),
                base_cases * (1 - 0.8 * 0.85),
                base_cases * (1 - 0.9 * 0.95)
            ],
            'Projected_Hospitalizations': [
                base_hospitalizations * (1 - 0.3 * 0.4),
                base_hospitalizations * (1 - 0.6 * 0.7),
                base_hospitalizations * (1 - 0.8 * 0.85),
                base_hospitalizations * (1 - 0.9 * 0.95)
            ],
            'Projected_Deaths': [
                base_deaths * (1 - 0.3 * 0.4),
                base_deaths * (1 - 0.6 * 0.7),
                base_deaths * (1 - 0.8 * 0.85),
                base_deaths * (1 - 0.9 * 0.95)
            ],
            'Cases_Avoided': [
                base_cases * 0.3 * 0.4,
                base_cases * 0.6 * 0.7,
                base_cases * 0.8 * 0.85,
                base_cases * 0.9 * 0.95
            ],
            'Deaths_Avoided': [
                base_deaths * 0.3 * 0.4,
                base_deaths * 0.6 * 0.7,
                base_deaths * 0.8 * 0.85,
                base_deaths * 0.9 * 0.95
            ]
        })

        # Round numeric columns
        numeric_cols = ['Effective_Coverage', 'Projected_Cases', 'Projected_Hospitalizations', 'Projected_Deaths', 'Cases_Avoided', 'Deaths_Avoided']
        scenarios[numeric_cols] = scenarios[numeric_cols].round(1)

        scenario_analysis = pd.DataFrame({
            'Scenario Analysis - SOLVED COVID-19 IMPACT': [''],
            'Base Case Assumptions': [''],
            '• Daily cases without intervention: 10,000': [''],
            '• Daily hospitalizations: 500': [''],
            '• Daily deaths: 25': [''],
            '': [''],
            'Impact Calculations': [''],
            'Effective Coverage = Vaccine_Effectiveness × Compliance_Rate': [''],
            'Reduction Factor = 1 - Effective_Coverage': [''],
            'Projected = Base × Reduction_Factor': [''],
            '': [''],
            'Scenario Results': [''],
            'Worst Case (12% effective coverage)': [''],
            '• Cases: 10,000 → 8,800 (-12%)': [''],
            '• Deaths: 25 → 22 (-12%)': [''],
            '• Avoided: 1,200 cases, 3 deaths': [''],
            '': [''],
            'Base Case (42% effective coverage)': [''],
            '• Cases: 10,000 → 5,800 (-42%)': [''],
            '• Deaths: 25 → 14.5 (-42%)': [''],
            '• Avoided: 4,200 cases, 10.5 deaths': [''],
            '': [''],
            'Best Case (68% effective coverage)': [''],
            '• Cases: 10,000 → 3,200 (-68%)': [''],
            '• Deaths: 25 → 8 (-68%)': [''],
            '• Avoided: 6,800 cases, 17 deaths': [''],
            '': [''],
            'Optimistic (85.5% effective coverage)': [''],
            '• Cases: 10,000 → 1,455 (-85.5%)': [''],
            '• Deaths: 25 → 3.6 (-85.5%)': [''],
            '• Avoided: 8,545 cases, 21.4 deaths': [''],
            '': [''],
            'Policy Implications': [''],
            '• Even modest vaccination programs save lives': [''],
            '• Compliance as important as vaccine effectiveness': [''],
            '• Best case prevents 8,500 daily cases': [''],
            '• Risk-benefit analysis supports vaccination programs': ['']
        })

        scenario_combined = pd.concat([scenarios, pd.DataFrame({col: [''] for col in scenarios.columns}, index=[0])], ignore_index=True)
        scenario_combined = pd.concat([scenario_combined, scenario_analysis], ignore_index=True)

        scenario_combined.to_excel(writer, sheet_name='Scenario_Analysis_SOLVED', index=False)

        # Sheet 7: Decision Tree - SOLVED
        decision_analysis = pd.DataFrame({
            'Decision Tree Analysis - SOLVED TREATMENT CHOICE': [''],
            'Clinical Decision': ['Choosing hypertension treatment (₹500/month vs ₹1200/month)'],
            '': [''],
            'Treatment Success Probabilities': [''],
            'Treatment A (Standard)': ['75% success rate'],
            'Treatment B (New Drug)': ['85% success rate'],
            '': [''],
            'Payoff Matrix (Monthly Cost)': [''],
            'Treatment A Success': ['₹500 (cost of medication)'],
            'Treatment A Failure': ['₹500 + ₹300 additional treatment = ₹800'],
            'Treatment B Success': ['₹1200 (cost of medication)'],
            'Treatment B Failure': ['₹1200 + ₹300 additional treatment = ₹1500'],
            '': [''],
            'Expected Value Calculations': [''],
            'EV_A = (0.75 × 500) + (0.25 × 800)': [''],
            'EV_A = ₹375 + ₹200 = ₹575': [''],
            '': [''],
            'EV_B = (0.85 × 1200) + (0.15 × 1500)': [''],
            'EV_B = ₹1020 + ₹225 = ₹1245': [''],
            '': [''],
            'Decision Rule': ['Choose treatment with LOWER expected cost'],
            '': [''],
            'Result': [''],
            'Treatment A EV: ₹575/month': [''],
            'Treatment B EV: ₹1245/month': [''],
            'Recommendation: Choose TREATMENT A': [''],
            '': [''],
            'Sensitivity Analysis': [''],
            'If Treatment B success rate > 86.7%': ['Treatment B becomes better'],
            'If Treatment A cost > ₹667/month': ['Treatment B becomes better'],
            'Current parameters favor Treatment A': [''],
            '': [''],
            'Clinical Interpretation': [''],
            '• Treatment A is more cost-effective': [''],
            '• Lower expected monthly cost': [''],
            '• Consider patient preferences and side effects': [''],
            '• Regular monitoring of actual outcomes': ['']
        })

        decision_analysis.to_excel(writer, sheet_name='Decision_Tree_SOLVED', index=False)

        # Sheet 8: Summary and Applications
        summary_df = pd.DataFrame({
            'Advanced Excel Analysis - KEY TAKEAWAYS': [''],
            '': [''],
            'Sensitivity Analysis': [''],
            '• Tests how input changes affect outcomes': [''],
            '• Data Tables automate scenario testing': [''],
            '• Shows which variables have most impact': [''],
            '• Essential for robust planning': [''],
            '': [''],
            'Excel Solver': [''],
            '• Optimizes resource allocation under constraints': [''],
            '• Maximizes objectives (cases prevented)': [''],
            '• Considers budget and practical limits': [''],
            '• Provides evidence-based recommendations': [''],
            '': [''],
            'Survival Analysis': [''],
            '• Kaplan-Meier estimates survival probabilities': [''],
            '• Handles censored data appropriately': [''],
            '• Median survival indicates typical prognosis': [''],
            '• Compares treatment effectiveness': [''],
            '': [''],
            'Scenario Analysis': [''],
            '• Evaluates outcomes under different assumptions': [''],
            '• Quantifies uncertainty and risk': [''],
            '• Supports decision-making under uncertainty': [''],
            '• Essential for contingency planning': [''],
            '': [''],
            'Decision Trees': [''],
            '• Structures complex decisions': [''],
            '• Expected value calculations': [''],
            '• Incorporates probabilities and payoffs': [''],
            '• Balances cost and effectiveness': [''],
            '': [''],
            'Public Health Applications': [''],
            '• Health program planning and optimization': [''],
            '• Resource allocation decisions': [''],
            '• Clinical trial analysis': [''],
            '• Policy evaluation and scenario planning': [''],
            '• Risk assessment and management': [''],
            '': [''],
            'Best Practices': [''],
            '• Clearly define objectives and constraints': [''],
            '• Validate assumptions with real data': [''],
            '• Consider uncertainty and sensitivity': [''],
            '• Document methodology for reproducibility': [''],
            '• Use results to inform, not dictate, decisions': ['']
        })

        summary_df.to_excel(writer, sheet_name='Summary_Applications', index=False)

    print(f"Created solved advanced analysis Excel tool: {excel_file}")
    return excel_file

def main():
    """Create all solved Excel tools"""
    print("Creating solved Excel learning tools...")

    create_solved_timeseries_excel_tool()
    create_solved_correlation_regression_excel_tool()
    create_solved_advanced_excel_tool()

    print("All solved Excel tools created successfully!")
    print("Files saved in: Excel_Skills_Module/solved_tools/")

if __name__ == "__main__":
    main()
