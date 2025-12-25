
library(tidyverse)
tb <- read.csv("data/TB_program_sample.csv")
tb %>% count(Outcome)
tb %>% mutate(Died = Outcome=="Died") %>% group_by(HIV_Status) %>% summarise(Mortality=mean(Died)*100)
