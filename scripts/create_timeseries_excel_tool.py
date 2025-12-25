import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def create_timeseries_excel_tool():
    """Create an Excel file with time series learning examples and formulas"""

    # Set random seed for reproducible examples
    np.random.seed(42)
    random.seed(42)

    # Create output directory
    output_dir = "Excel_Skills_Module/tools"
    os.makedirs(output_dir, exist_ok=True)

    # Create Excel writer
    excel_file = os.path.join(output_dir, "timeseries_learning_tool.xlsx")

    with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:

        # Sheet 1: Instructions and Overview
        instructions_df = pd.DataFrame({
            'Time Series Learning Tool': [''],
            'Purpose': ['Learn Excel time series analysis for public health surveillance'],
            'Contents': [''],
            '1. Disease Cases Data': ['Monthly disease surveillance data'],
            '2. Moving Averages': ['Calculate and visualize trends'],
            '3. Seasonal Analysis': ['Identify seasonal patterns'],
            '4. Forecasting': ['Simple trend-based predictions'],
            '5. Charts & Visualizations': ['Time series plots and trend charts'],
            '': [''],
            'Instructions': [''],
            '• Start with Sheet 2 (Disease_Data) to understand the data': [''],
            '• Follow the step-by-step formulas in each sheet': [''],
            '• Create charts using the data analysis': [''],
            '• Try modifying the data to see how results change': ['']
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

        # Sheet 3: Moving Averages
        ma_data = disease_data[['Date', 'Month', 'Disease_Cases']].copy()

        # Add moving average columns (these will be calculated in Excel)
        ma_data['MA_3Month'] = ''
        ma_data['MA_6Month'] = ''
        ma_data['MA_12Month'] = ''

        # Add instructions
        instructions_ma = pd.DataFrame({
            'Moving Averages - Step by Step': [''],
            'Purpose': ['Smooth out short-term fluctuations to identify trends'],
            '': [''],
            'Formulas to Enter:': [''],
            '3-Month Moving Average (Cell C3)': ['=AVERAGE(B2:B4)'],
            'Copy down to all rows': ['Select C3, drag down'],
            '': [''],
            '6-Month Moving Average (Cell D7)': ['=AVERAGE(B2:B7)'],
            'Copy down from row 7': [''],
            '': [''],
            '12-Month Moving Average (Cell E13)': ['=AVERAGE(B2:B13)'],
            'Copy down from row 13': [''],
            '': [''],
            'Interpretation': [''],
            '• MA smooths seasonal variations': [''],
            '• Longer MA = smoother trend line': [''],
            '• Use for identifying outbreaks or long-term trends': ['']
        })

        # Combine data and instructions
        ma_combined = pd.concat([ma_data, pd.DataFrame({col: [''] for col in ma_data.columns}, index=[0])], ignore_index=True)
        ma_combined = pd.concat([ma_combined, instructions_ma], ignore_index=True)

        ma_combined.to_excel(writer, sheet_name='Moving_Averages', index=False)

        # Sheet 4: Seasonal Analysis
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

        seasonal_instructions = pd.DataFrame({
            'Seasonal Analysis': [''],
            '': [''],
            'Monthly Averages (Already Calculated)': [''],
            'Formula for Monthly Average': ['=AVERAGEIF(B:B, B2, C:C)'],
            '': [''],
            'Seasonal Index Calculation': [''],
            'Overall Average': ['=AVERAGE(C:C)'],
            'Seasonal Index (Cell G2)': ['=F2 / $G$25'],
            'Copy down for all months': [''],
            '': [''],
            'Interpretation': [''],
            '• Values >1 = Above average months': [''],
            '• Values <1 = Below average months': [''],
            '• Useful for outbreak detection timing': ['']
        })

        seasonal_combined = pd.concat([seasonal_data, pd.DataFrame({col: [''] for col in seasonal_data.columns}, index=[0])], ignore_index=True)
        seasonal_combined = pd.concat([seasonal_combined, seasonal_instructions], ignore_index=True)

        seasonal_combined.to_excel(writer, sheet_name='Seasonal_Analysis', index=False)

        # Sheet 5: Trend Analysis and Forecasting
        trend_data = disease_data[['Date', 'Month', 'Disease_Cases']].copy()

        # Add trend analysis columns
        trend_instructions = pd.DataFrame({
            'Trend Analysis & Simple Forecasting': [''],
            '': [''],
            'Linear Trend Line': [''],
            'Month Number (Column D)': ['=ROW(A2)-ROW(A$2)+1'],
            'Trend Line (Column E)': ['=SLOPE(C:C, D:D)*D2 + INTERCEPT(C:C, D:D)'],
            '': [''],
            'R-squared (Goodness of fit)': [''],
            'R-squared = RSQ(C:C, E:E)': [''],
            '': [''],
            'Simple Forecasting': [''],
            'Next Month Prediction (Cell E27)': ['=SLOPE(C:C, D:D)*25 + INTERCEPT(C:C, D:D)'],
            '': [''],
            'Interpretation': [''],
            '• Positive slope = Increasing trend': [''],
            '• R-squared close to 1 = Good fit': [''],
            '• Use for basic trend forecasting': ['']
        })

        trend_combined = pd.concat([trend_data, pd.DataFrame({col: [''] for col in trend_data.columns}, index=[0])], ignore_index=True)
        trend_combined = pd.concat([trend_combined, trend_instructions], ignore_index=True)

        trend_combined.to_excel(writer, sheet_name='Trend_Forecasting', index=False)

        # Sheet 6: Rate Calculations
        rate_data = disease_data[['Date', 'Month', 'Disease_Cases', 'Population']].copy()

        rate_instructions = pd.DataFrame({
            'Rate Calculations for Surveillance': [''],
            '': [''],
            'Monthly Incidence Rate': [''],
            'Incidence Rate (per 1000) - Cell E2': ['=(C2/D2)*1000'],
            'Copy down for all months': [''],
            '': [''],
            'Cumulative Cases': [''],
            'Cumulative (Cell F2)': ['=SUM($C$2:C2)'],
            'Copy down': [''],
            '': [''],
            'Moving Annual Rate': [''],
            '12-Month Sum (Cell G13)': ['=SUM(C2:C13)'],
            'Annual Rate (Cell H13)': ['=G13/12'],
            'Copy down from row 13': [''],
            '': [''],
            'Alert Thresholds': [''],
            'Mean + 2SD (Cell I25)': ['=AVERAGE(E:E) + 2*STDEV.P(E:E)'],
            'Flag Outbreaks (Cell J2)': ['=IF(E2>I$25, "ALERT", "Normal")'],
            '': [''],
            'Interpretation': [''],
            '• Incidence rates control for population': [''],
            '• Alert thresholds help detect outbreaks': [''],
            '• Cumulative shows total burden': ['']
        })

        rate_combined = pd.concat([rate_data, pd.DataFrame({col: [''] for col in rate_data.columns}, index=[0])], ignore_index=True)
        rate_combined = pd.concat([rate_combined, rate_instructions], ignore_index=True)

        rate_combined.to_excel(writer, sheet_name='Rate_Calculations', index=False)

        # Sheet 7: Charts and Visualization Guide
        chart_guide = pd.DataFrame({
            'Creating Charts in Excel': [''],
            '': [''],
            'Line Chart (Time Series)': [''],
            '1. Select Date (A) and Cases (C) columns': [''],
            '2. Insert > Line Chart': [''],
            '3. Add trend line: Right-click data series > Add Trendline': [''],
            '4. Format axes and add titles': [''],
            '': [''],
            'Moving Average Chart': [''],
            '1. Select Date, Cases, and MA columns': [''],
            '2. Insert > Line Chart with multiple series': [''],
            '3. Format different line styles': [''],
            '': [''],
            'Seasonal Box Plot': [''],
            '1. Use Seasonal_Analysis sheet': [''],
            '2. Create scatter plot with Month_Num vs Cases': [''],
            '3. Add monthly average line': [''],
            '': [''],
            'Bar Chart for Rates': [''],
            '1. Select Month and Incidence Rate': [''],
            '2. Insert > Bar Chart': [''],
            '3. Add data labels and format': [''],
            '': [''],
            'Tips for Public Health Charts': [''],
            '• Always include data source and date': [''],
            '• Use clear axis labels and legends': [''],
            '• Include confidence intervals when possible': [''],
            '• Use color coding for alerts/outbreaks': ['']
        })

        chart_guide.to_excel(writer, sheet_name='Charts_Guide', index=False)

        # Get workbook and add some formatting
        workbook = writer.book

        # Add a summary sheet
        summary_df = pd.DataFrame({
            'Time Series Analysis Summary': [''],
            'Data': ['24 months of disease surveillance data'],
            'Key Concepts Covered': [''],
            '• Moving averages for trend identification': [''],
            '• Seasonal patterns and indices': [''],
            '• Linear trend analysis': [''],
            '• Rate calculations (incidence, cumulative)': [''],
            '• Alert thresholds and outbreak detection': [''],
            '• Data visualization techniques': [''],
            '': [''],
            'Excel Functions Used': [''],
            '• AVERAGE, AVERAGEIF': [''],
            '• SLOPE, INTERCEPT, RSQ': [''],
            '• SUM, COUNT': [''],
            '• IF, ROW': [''],
            '• STDEV.P': [''],
            '': [''],
            'Applications in Public Health': [''],
            '• Disease surveillance monitoring': [''],
            '• Outbreak detection': [''],
            '• Seasonal pattern analysis': [''],
            '• Trend forecasting': [''],
            '• Program evaluation': ['']
        })

        summary_df.to_excel(writer, sheet_name='Summary', index=False)

    print(f"Created time series learning Excel tool: {excel_file}")
    return excel_file

if __name__ == "__main__":
    create_timeseries_excel_tool()
