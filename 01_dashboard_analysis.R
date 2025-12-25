
# R SCRIPT: Clinical & Public Health Dashboard (MBBS)
# -----------------------------------------------

# Load libraries
library(tidyverse)

# Load data
patients <- read.csv("data/patient_data.csv")

# BMI calculation
patients <- patients %>%
  mutate(
    BMI = Weight_kg / (Height_m^2),
    BMI_Category = case_when(
      BMI < 18.5 ~ "Underweight",
      BMI < 25 ~ "Normal",
      BMI < 30 ~ "Overweight",
      TRUE ~ "Obese"
    ),
    Anemia_Status = case_when(
      Hb_g_dl < 7 ~ "Severe",
      Hb_g_dl < 10 ~ "Moderate",
      Hb_g_dl < 12 ~ "Mild",
      TRUE ~ "Normal"
    ),
    HTN_Status = ifelse(SBP >= 140 | DBP >= 90, "High BP", "Normal BP")
  )

# Summary statistics
summary_stats <- patients %>%
  summarise(
    Mean_Age = mean(Age),
    Mean_Hb = mean(Hb_g_dl),
    Mean_BMI = mean(BMI)
  )

print(summary_stats)

# Sex-wise anemia
sex_anemia <- patients %>%
  group_by(Sex, Anemia_Status) %>%
  summarise(Count = n())

# Plot
ggplot(sex_anemia, aes(x=Sex, y=Count, fill=Anemia_Status)) +
  geom_col() +
  labs(title="Sex-wise Anemia Distribution")
