import pandas as pd
import numpy as np
from datetime import datetime
import random
import os

def create_correlation_regression_excel_tool():
    """Create an Excel file with correlation and regression learning examples and formulas"""

    # Set random seed for reproducible examples
    np.random.seed(42)
    random.seed(42)

    # Create output directory
    output_dir = "Excel_Skills_Module/tools"
    os.makedirs(output_dir, exist_ok=True)

    # Create Excel writer
    excel_file = os.path.join(output_dir, "correlation_regression_tool.xlsx")

    with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:

        # Sheet 1: Instructions and Overview
        instructions_df = pd.DataFrame({
            'Correlation & Regression Learning Tool': [''],
            'Purpose': ['Learn Excel correlation and regression analysis for public health research'],
            'Contents': [''],
            '1. Health Data': ['Sample dataset with health indicators'],
            '2. Correlation Analysis': ['Calculate and interpret correlations'],
            '3. Simple Linear Regression': ['One predictor variable analysis'],
            '4. Multiple Regression': ['Multiple predictor analysis'],
            '5. Model Evaluation': ['R-squared, residuals, predictions'],
            '6. Charts & Visualizations': ['Scatter plots, regression lines'],
            '': [''],
            'Instructions': [''],
            '• Start with Sheet 2 (Health_Data) to understand the data': [''],
            '• Follow the step-by-step formulas in each sheet': [''],
            '• Create charts to visualize relationships': [''],
            '• Interpret the results for public health insights': ['']
        })

        instructions_df.to_excel(writer, sheet_name='Overview', index=False)

        # Sheet 2: Health Data
        # Generate realistic health data with known relationships
        n = 100
        age = np.random.normal(45, 15, n).clip(18, 80)

        # BMI related to age (older people slightly higher BMI)
        bmi_base = 22 + (age - 45) * 0.1
        bmi = bmi_base + np.random.normal(0, 3, n)
        bmi = bmi.clip(15, 45)

        # Systolic BP related to age and BMI
        sbp_base = 110 + (age - 45) * 0.8 + (bmi - 22) * 2
        systolic_bp = sbp_base + np.random.normal(0, 12, n)
        systolic_bp = systolic_bp.clip(90, 200)

        # Hb related to age (inverse) and nutrition (simulated)
        nutrition_score = np.random.normal(0, 1, n)
        hb_base = 14 - (age - 45) * 0.02 + nutrition_score * 0.5
        hb = hb_base + np.random.normal(0, 1, n)
        hb = hb.clip(6, 18)

        # Diabetes prevalence related to age, BMI, and BP
        diabetes_risk = (age - 45) * 0.02 + (bmi - 22) * 0.05 + (systolic_bp - 130) * 0.01
        diabetes_prob = 1 / (1 + np.exp(-diabetes_risk))  # Logistic
        diabetes = np.random.binomial(1, diabetes_prob, n)

        # Income affects access to care (confounding factor)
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

        # Sheet 3: Correlation Analysis
        corr_data = health_data[['Age', 'BMI', 'Systolic_BP', 'Hemoglobin', 'Income']].copy()

        # Add correlation matrix instructions
        corr_instructions = pd.DataFrame({
            'Correlation Analysis - Step by Step': [''],
            'Purpose': ['Measure strength and direction of linear relationships'],
            '': [''],
            'Pearson Correlation Formula': ['=CORREL(range1, range2)'],
            '': [''],
            'Interpretation Scale': [''],
            '0.00-0.19': ['Very weak'],
            '0.20-0.39': ['Weak'],
            '0.40-0.59': ['Moderate'],
            '0.60-0.79': ['Strong'],
            '0.80-1.00': ['Very strong'],
            '': [''],
            'Direction': [''],
            'Positive (+)': ['Both variables increase together'],
            'Negative (-)': ['One increases, other decreases'],
            '': [''],
            'Public Health Examples': [''],
            '• Age vs Systolic BP': ['Should show positive correlation'],
            '• BMI vs Hemoglobin': ['May show negative correlation'],
            '• Income vs Health outcomes': ['May show positive correlations']
        })

        # Combine data and instructions
        corr_combined = pd.concat([corr_data.head(20), pd.DataFrame({col: [''] for col in corr_data.columns}, index=[0])], ignore_index=True)
        corr_combined = pd.concat([corr_combined, corr_instructions], ignore_index=True)

        corr_combined.to_excel(writer, sheet_name='Correlation_Analysis', index=False)

        # Sheet 4: Simple Linear Regression
        simple_reg_data = health_data[['Age', 'Systolic_BP']].copy()

        # Add regression columns
        simple_reg_data['Predicted_BP'] = ''
        simple_reg_data['Residual'] = ''
        simple_reg_data['Squared_Error'] = ''

        # Add instructions
        simple_reg_instructions = pd.DataFrame({
            'Simple Linear Regression - Age vs Systolic BP': [
                '', 'Systolic_BP = a + b × Age', '', 'Excel Formulas', '=SLOPE(B2:B101, A2:A101)',
                '=INTERCEPT(B2:B101, A2:A101)', '=RSQ(B2:B101, C2:C101)', '', 'Predictions',
                '=$G$2 + $G$3 * A2', 'Copy down for all rows', '', '=B2 - C2', '=D2^2',
                '=SUM(E2:E101)', '', 'Interpretation', '• Slope: BP increase per year of age',
                '• R-squared: % of BP variation explained by age', '• Residuals: Prediction errors',
                '• Closer to zero = better model', 'Slope (b):', 'Intercept (a):', 'R-squared:'
            ]
        })

        simple_reg_combined = pd.concat([simple_reg_data, pd.DataFrame({col: [''] for col in simple_reg_data.columns}, index=[0])], ignore_index=True)
        simple_reg_combined = pd.concat([simple_reg_combined, simple_reg_instructions], ignore_index=True)

        simple_reg_combined.to_excel(writer, sheet_name='Simple_Regression', index=False)

        # Sheet 5: Multiple Regression
        multi_reg_data = health_data[['Age', 'BMI', 'Systolic_BP']].copy()

        # Add prediction columns
        multi_reg_data['Predicted_BP'] = ''
        multi_reg_data['Residual'] = ''
        multi_reg_data['Standardized_Residual'] = ''

        multi_reg_instructions = pd.DataFrame({
            'Multiple Linear Regression - BP vs Age + BMI': [''],
            'Model': ['Systolic_BP = a + b1×Age + b2×BMI'],
            '': [''],
            'Using LINEST function for coefficients': [''],
            'Select cells G1:I1 for output': [''],
            'Enter formula: =LINEST(C2:C101, A2:B101, TRUE, TRUE)': [''],
            '': [''],
            'LINEST Output (G1:I1)': [''],
            'b2 (BMI coefficient)': [''],
            'b1 (Age coefficient)': [''],
            'Intercept (a)': [''],
            '': [''],
            'Additional Statistics (rows 2-5)': [''],
            'Standard errors, R-squared, F-statistic, etc.': [''],
            '': [''],
            'Predictions': [''],
            'Predicted BP (Cell D2)': ['=$I$1 + $H$1*A2 + $G$1*B2'],
            'Copy down for all rows': [''],
            '': [''],
            'Residual Analysis': [''],
            'Residual (Cell E2)': ['=C2 - D2'],
            'Standardized Residual (Cell F2)': ['=E2 / STDEV.P(E:E)'],
            '': [''],
            'Model Evaluation': [''],
            '• R-squared > 0.6': ['Good explanatory power'],
            '• Residuals normally distributed': ['Model assumptions met'],
            '• |Standardized residuals| < 3': ['No major outliers']
        })

        multi_reg_combined = pd.concat([multi_reg_data, pd.DataFrame({col: [''] for col in multi_reg_data.columns}, index=[0])], ignore_index=True)
        multi_reg_combined = pd.concat([multi_reg_combined, multi_reg_instructions], ignore_index=True)

        multi_reg_combined.to_excel(writer, sheet_name='Multiple_Regression', index=False)

        # Sheet 6: Logistic Regression (Simplified)
        # Convert to binary outcome for logistic regression
        health_data['BP_High'] = (health_data['Systolic_BP'] > 140).astype(int)

        logistic_data = health_data[['Age', 'BMI', 'BP_High']].copy()

        logistic_instructions = pd.DataFrame({
            'Logistic Regression - Predicting High BP': [''],
            'Purpose': ['Model binary outcomes (yes/no, diseased/normal)'],
            '': [''],
            'Excel Approach (Simplified)': [''],
            '1. Convert to linear probability model': [''],
            '2. Use multiple regression on 0/1 outcome': [''],
            '3. Interpret coefficients as probability changes': [''],
            '': [''],
            'Model: P(High_BP) = a + b1×Age + b2×BMI': [''],
            '': [''],
            'Use LINEST with BP_High as outcome': [''],
            'Formula: =LINEST(C2:C101, A2:B101, TRUE, TRUE)': [''],
            '': [''],
            'Interpretation': [''],
            '• Coefficients show change in probability': [''],
            '• Age coefficient: probability increase per year': [''],
            '• BMI coefficient: probability increase per unit': [''],
            '• Values between 0 and 1 represent probabilities': [''],
            '': [''],
            'Limitations': [''],
            '• Linear probability model can predict outside 0-1': [''],
            '• Better to use statistical software for logistic regression': [''],
            '• This is for conceptual understanding only': ['']
        })

        logistic_combined = pd.concat([logistic_data.head(20), pd.DataFrame({col: [''] for col in logistic_data.columns}, index=[0])], ignore_index=True)
        logistic_combined = pd.concat([logistic_combined, logistic_instructions], ignore_index=True)

        logistic_combined.to_excel(writer, sheet_name='Logistic_Regression', index=False)

        # Sheet 7: Charts and Visualization
        chart_guide = pd.DataFrame({
            'Creating Correlation & Regression Charts': [''],
            '': [''],
            'Scatter Plot with Trendline': [''],
            '1. Select two columns (x,y)': [''],
            '2. Insert > Scatter Chart': [''],
            '3. Right-click data points > Add Trendline': [''],
            '4. Display equation and R-squared on chart': [''],
            '5. Add axis labels and title': [''],
            '': [''],
            'Correlation Matrix Heatmap': [''],
            '1. Calculate correlation matrix with CORREL': [''],
            '2. Use Conditional Formatting > Color Scales': [''],
            '3. Add correlation values as text': [''],
            '': [''],
            'Residual Plot': [''],
            '1. Create scatter plot of predicted vs residuals': [''],
            '2. Should show random scatter around zero': [''],
            '3. Patterns indicate model problems': [''],
            '': [''],
            'Multiple Regression Diagnostics': [''],
            '1. Plot residuals vs each predictor': [''],
            '2. Check for heteroscedasticity': [''],
            '3. Normal probability plot of residuals': [''],
            '': [''],
            'Tips for Health Research Charts': [''],
            '• Always include sample size (n=...)': [''],
            '• Show confidence intervals when possible': [''],
            '• Use clear axis labels with units': [''],
            '• Include data source and analysis date': [''],
            '• Color-code significant vs non-significant': ['']
        })

        chart_guide.to_excel(writer, sheet_name='Charts_Guide', index=False)

        # Sheet 8: Interpretation and Applications
        interpretation_df = pd.DataFrame({
            'Correlation & Regression Interpretation Guide': [''],
            '': [''],
            'Correlation vs Causation': [''],
            '• Correlation measures association, not causation': [''],
            '• Spurious correlations exist (e.g., ice cream sales vs drownings)': [''],
            '• Experimental designs needed to establish causality': [''],
            '': [''],
            'Regression Assumptions': [''],
            '• Linearity: Relationship should be linear': [''],
            '• Independence: Observations should be independent': [''],
            '• Homoscedasticity: Constant variance of residuals': [''],
            '• Normality: Residuals should be normally distributed': [''],
            '': [''],
            'Common Pitfalls': [''],
            '• Extrapolation beyond data range': [''],
            '• Multicollinearity in multiple regression': [''],
            '• Overfitting with too many predictors': [''],
            '• Ignoring confounding variables': [''],
            '': [''],
            'Public Health Applications': [''],
            '• Risk factor analysis (BMI, BP, age)': [''],
            '• Disease prediction models': [''],
            '• Program impact evaluation': [''],
            '• Epidemiological research': [''],
            '• Health policy decision-making': [''],
            '': [''],
            'Statistical Software vs Excel': [''],
            '• Excel: Good for learning concepts and small datasets': [''],
            '• R/Python/Stata: Better for complex analyses, large datasets': [''],
            '• SPSS/SAS: Specialized for statistical analysis': [''],
            '• Choose tool based on complexity and reproducibility needs': ['']
        })

        interpretation_df.to_excel(writer, sheet_name='Interpretation_Guide', index=False)

        # Sheet 9: Practice Exercises
        exercises_df = pd.DataFrame({
            'Practice Exercises - Correlation & Regression': [''],
            '': [''],
            'Exercise 1: Correlation Analysis': [''],
            '• Calculate correlation between Age and Systolic BP': [''],
            '• Calculate correlation between BMI and Hemoglobin': [''],
            '• Which relationship is stronger? Why?': [''],
            '': [''],
            'Exercise 2: Simple Linear Regression': [''],
            '• Predict Hemoglobin from Age': [''],
            '• What is the slope? What does it mean?': [''],
            '• What is the R-squared? How well does age predict Hb?': [''],
            '': [''],
            'Exercise 3: Multiple Regression': [''],
            '• Predict Systolic BP from Age and BMI': [''],
            '• Which variable has stronger effect?': [''],
            '• Does adding BMI improve the model?': [''],
            '': [''],
            'Exercise 4: Model Comparison': [''],
            '• Compare simple vs multiple regression models': [''],
            '• Which model explains more variation?': [''],
            '• Are both predictors statistically significant?': [''],
            '': [''],
            'Exercise 5: Residual Analysis': [''],
            '• Plot residuals vs predicted values': [''],
            '• Are there any patterns or outliers?': [''],
            '• Does the model meet assumptions?': [''],
            '': [''],
            'Advanced Exercise: Logistic Regression': [''],
            '• Predict Diabetes from Age and BMI': [''],
            '• Interpret the coefficients': [''],
            '• Calculate predicted probabilities for sample cases': ['']
        })

        exercises_df.to_excel(writer, sheet_name='Practice_Exercises', index=False)

    print(f"Created correlation and regression Excel tool: {excel_file}")
    return excel_file

if __name__ == "__main__":
    create_correlation_regression_excel_tool()
