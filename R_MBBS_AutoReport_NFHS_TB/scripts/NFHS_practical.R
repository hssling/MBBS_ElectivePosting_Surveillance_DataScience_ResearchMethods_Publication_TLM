load("D:/Elective Module TLM/R_MBBS_AutoReport_NFHS_TB/data/NFHS_sample.csv")
patients <- read.csv("patient_data.csv") 

patients <- read.csv("data/patient_data.csv")


library(readr)
patients <- read_csv("patient_data.csv")

getwd()
setwd("D:/Elective Module TLM/R_MBBS_AutoReport_NFHS_TB")
library(readr)
nfhs <- read_csv("data/NFHS_sample.csv")
head(nfhs)

head(nfhs)
str(nfhs)
summary(nfhs)



nfhs$Anemia <- ifelse(nfhs$Hb_g_dl < 12, "Yes", "No")
mean(nfhs$Anemia == "Yes") * 100
library(dplyr)

nfhs %>%
  group_by(Sex) %>%
  summarise(
    Total = n(),
    Anemia_Cases = sum(Anemia == "Yes"),
    Prevalence = mean(Anemia == "Yes") * 100
  )

nfhs$Anemia_bin <- ifelse(nfhs$Anemia == "Yes", 1, 0)

model_nfhs <- glm(
  Anemia_bin ~ Age + Sex + Education + Wealth_Quintile,
  data = nfhs,
  family = "binomial"
)

summary(model_nfhs)

nfhs$BMI_Group <- cut(
  nfhs$BMI,
  breaks = c(-Inf,18.5,25,30,Inf),
  labels = c("Underweight","Normal","Overweight","Obese")
)

table(nfhs$BMI_Group, nfhs$Anemia)

library(ggplot2)

ggplot(nfhs, aes(Education, fill = Anemia)) +
  geom_bar(position = "fill") +
  labs(
    y = "Proportion",
    title = "Anemia Prevalence by Education Level"
  )

nfhs %>%
  group_by(Wealth_Quintile) %>%
  summarise(Prevalence = mean(Anemia == "Yes") * 100)


