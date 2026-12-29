#use the following packages and install if not already done so
library(dplyr)
library(tidyr)
library(tidyverse)
library(openxlsx)
library(xlsx)
library(zoo)
library(data.table)
library(DescTools)
library(multimode)
library(pracma)
library(ggformula)
library(tm)

#_________________________________________________________________________________________________________________#
####Generate main average database for all species####

file_path <- ('file_path/Hyperspec/Data_Review/Metrics_Data')

species_names <- c("Anabaena",
                   "Anathece",
                   "Aphanizomenon",
                   "Microcystis",
                   "Oscillatoria",
                   "Pseudoanabaena",
                   "Synechocystis")


files <- list.files(file_path, full.names = T)

#______________________________________________________________________________#
#Determine peaks between replicates

####Concentrations####

concen <- read.csv(files[1],header=TRUE)

all_first_x <- c(404.9451,
                 432.1101,
                 453.8421,
                 475.5741,
                 521.7546,
                 586.9506,
                 614.1156,
                 652.1466,
                 671.1621,
                 701.0436)

all_end_x <- c(432.1101,
               451.1256,
               472.8576,
               519.0381,
               584.2341,
               611.3991,
               649.4301,
               668.4456,
               698.3271,
               733.6416)

concen <- concen %>%
  mutate(across(-c(X), as.numeric))

concen <- concen %>% 
  pivot_longer(!X,names_to="Wavelength",values_to="Deriv_2nd")

concen <- concen %>%
  mutate(Wavelength = abs(extract_numeric(Wavelength)))

concen <- na.omit(concen)

concen_numbers <- c("25","50","75","100")

concen_avg <- data.frame(Concen_ID = character(0), Species_ID = character(0), Wavelength = numeric(0),Average.Value = numeric(0), max_value = numeric(0), min_value = numeric(0))
for(i in 1:length(concen_numbers)){
  concen_subset <- as.data.frame(concen[grep(paste0("(?i)",concen_numbers[i],"%"), concen$X), , drop=FALSE ])
  for(u in 1:length(all_first_x)){
    subset_section_data <- concen_subset %>% 
      dplyr::filter(Wavelength >= all_first_x[u] & Wavelength <= all_end_x[u])
    unique_waves <- unique(subset_section_data$Wavelength)
    for(y in 1:length(unique_waves)){
      wave_subset <- subset(subset_section_data,Wavelength == unique_waves[y])
      concen_id <- paste0(concen_numbers[i],"%")
      wavelength <- unique_waves[y]
      unique_species <- unique(wave_subset$X)
      try(for(t in 1:3){
        unique_species <- unique_species %>% str_replace(paste0("(?i)_",concen_id,"_",t), "") 
      })
      unique_species <- unique(unique_species)
      for(g in 1:length(unique_species)){
        species_subset <- wave_subset[grepl(unique_species[g], wave_subset$X), , drop = FALSE]
        species_id <- unique_species[g]
        wavelength_species <- unique(species_subset$Wavelength)
        if(median(species_subset$Deriv_2nd) > 0){
          max_value_species <- max(species_subset$Deriv_2nd)
          min_value_species <- min(species_subset$Deriv_2nd)
          mean_value_species <- mean(species_subset$Deriv_2nd)
        } else if(median(species_subset$Deriv_2nd) < 0){
          species_subset$inverse_values <- as.numeric(-1 * species_subset$Deriv_2nd)
          max_value_species <- -1*(max(species_subset$inverse_values))
          min_value_species <- -1*(min(species_subset$inverse_values))
          mean_value_species <- -1*(mean(species_subset$inverse_values))
        }
        
        concen_avg[nrow(concen_avg) + 1, ] <- c(concen_id,species_id,wavelength_species,mean_value_species,max_value_species,min_value_species)
      }
    }
  }
}

concen_avg2 <- data.frame(Concen_ID = character(0), Species_ID = character(0), Region = character(0), max_value = numeric(0),max_wavelength = character(0), min_value = numeric(0), min_wavelength = character(0),region_AUC = numeric(0))

u <- 10

section_subset <- concen_avg %>% 
  dplyr::filter(Wavelength >= all_first_x[u] & Wavelength <= all_end_x[u])
region <- paste0("region_",u)
unique_species <- unique(section_subset$Species_ID)
unique_concen <- unique(section_subset$Concen_ID)
for(y in 1:length(unique_species)){
  species_select <- unique_species[y]
  section_species <- subset(section_subset,Species_ID == species_select)
  for(n in 1:length(unique_concen)){
    concen_select <- unique_concen[n]
    section_concen <- subset(section_species,Concen_ID == concen_select)
    if(median(as.numeric(section_concen$max_value)) > 0){
      max_value_species <- max(as.numeric(section_concen$max_value))
      max_wave_species <- subset(section_concen, max_value == max_value_species)
      max_wave_species <- unique(max_wave_species$Wavelength)
    } else if(median(as.numeric(section_concen$max_value)) < 0){
      section_concen$inverse_values <- as.numeric(-1 * as.numeric(section_concen$max_value))
      max_value_species <- -1*(max(section_concen$inverse_values))
      max_wave_species <- subset(section_concen, max_value == max_value_species)
      max_wave_species <- unique(max_wave_species$Wavelength)
    }
    if(median(as.numeric(section_concen$min_value)) > 0){
      min_value_species <- min(as.numeric(section_concen$min_value))
      min_wave_species <- subset(section_concen, min_value == min_value_species)
      min_wave_species <- unique(min_wave_species$Wavelength)
    } else if(median(as.numeric(section_concen$min_value)) < 0){
      section_concen$inverse_values <- as.numeric(-1 * as.numeric(section_concen$min_value))
      min_value_species <- -1*(min(section_concen$inverse_values))
      min_wave_species <- subset(section_concen, min_value == min_value_species)
      min_wave_species <- unique(min_wave_species$Wavelength)
    }
    section_concen$Wavelength <- as.numeric(section_concen$Wavelength)
    section_concen$Average.Value <- as.numeric(section_concen$Average.Value)
    region_auc <- abs(DescTools::AUC(section_concen$Wavelength,section_concen$Average.Value))
    concen_avg2[nrow(concen_avg2) + 1, ] <- c(concen_select,species_select,region,max_value_species,max_wave_species,min_value_species,min_wave_species,region_auc)
  }
}



rm(list = setdiff(ls(),c("file_path","files","species_names","concen","concen_avg","concen_avg2")))

concentration_data <- data.frame(Region = character(0),
                                 ID = character(0),
                                 max_wavelength = numeric(0),
                                 max_wave_range = character(0),
                                 max_value = numeric(0),
                                 max_sd = character(0),
                                 min_wavelength = numeric(0),
                                 min_wave_range = character(0),
                                 min_value = numeric(0),
                                 min_sd = character(0),
                                 curve_area = numeric(0),
                                 curve_area_SD = numeric(0))

unique_regions <- unique(concen_avg2$Region)

for(u in 1:length(unique_regions)){
  region_subset <- subset(concen_avg2,Region == unique_regions[u])
  region_id <- unique_regions[u]
  unique_concen <- unique(region_subset$Concen_ID)
  for(p in 1:length(unique_concen)){
    region_concen_subset <- subset(region_subset,Concen_ID == unique_concen[p])
    ID <- unique_concen[p]
    #max
    if(median(as.numeric(region_concen_subset$max_value)) > 0){
      max_value1 <- max(as.numeric(region_concen_subset$max_value))
      max_sd1 <- sd(as.numeric(region_concen_subset$max_value))
      max_wave1 <- subset(region_concen_subset, max_value == max_value1)
      max_wave1 <- unique(max_wave1$max_wavelength)
    } else if(median(as.numeric(region_concen_subset$max_value)) < 0){
      region_concen_subset$inverse_values <- as.numeric(-1 * as.numeric(region_concen_subset$max_value))
      max_sd1 <- sd(as.numeric(region_concen_subset$inverse_values))
      max_value1 <- -1*(max(region_concen_subset$inverse_values))
      max_wave1 <- subset(region_concen_subset, max_value == max_value1)
      max_wave1 <- unique(max_wave1$max_wavelength)
    }
    max_wave_range <- range(as.numeric(region_concen_subset$max_wavelength))
    max_wave_range <- paste0(max_wave_range[1]," to ",max_wave_range[2])
    #min
    if(median(as.numeric(region_concen_subset$min_value)) > 0){
      min_value1 <- min(as.numeric(region_concen_subset$min_value))
      min_sd1 <- sd(as.numeric(region_concen_subset$min_value))
      min_wave1 <- subset(region_concen_subset, min_value == min_value1)
      min_wave1 <- unique(min_wave1$min_wavelength)
    } else if(median(as.numeric(region_concen_subset$min_value)) < 0){
      region_concen_subset$inverse_values <- as.numeric(-1 * as.numeric(region_concen_subset$min_value))
      min_sd1 <- sd(as.numeric(region_concen_subset$inverse_values))
      min_value1 <- -1*(min(region_concen_subset$inverse_values))
      min_wave1 <- subset(region_concen_subset, min_value == min_value1)
      min_wave1 <- unique(min_wave1$min_wavelength)
    }
    min_wave_range <- range(as.numeric(region_concen_subset$min_wavelength))
    min_wave_range <- paste0(min_wave_range[1]," to ",min_wave_range[2])
    #AUC
    region_AUC_mean <- mean(as.numeric(region_concen_subset$region_AUC))
    region_AUC_sd <- sd(as.numeric(region_concen_subset$region_AUC))
    concentration_data[nrow(concentration_data) + 1, ] <- c(region_id,
                                                            ID,
                                                            max_wave1,
                                                            max_wave_range,
                                                            max_value1,
                                                            max_sd1,
                                                            min_wave1,
                                                            min_wave_range,
                                                            min_value1,
                                                            min_sd1,
                                                            region_AUC_mean,
                                                            region_AUC_sd)
  }
}

unique_concen <- unique(region_subset$Concen_ID)
for(u in 1:length(unique_concen)){
  concen_subset <- subset(concen_avg2,Concen_ID == unique_concen[u])
  region_id <- 'total_spectra'
  ID <- unique_concen[u]
  #max
  max_value1 <- max(as.numeric(concen_subset$max_value))
  max_sd1 <- sd(as.numeric(concen_subset$max_value))
  max_wave1 <- subset(concen_subset, max_value == max_value1)
  max_wave1 <- unique(max_wave1$max_wavelength)
  max_wave_range <- range(as.numeric(concen_subset$max_wavelength))
  max_wave_range <- paste0(max_wave_range[1]," to ",max_wave_range[2])
  #min
  min_value1 <- min(as.numeric(concen_subset$min_value))
  min_sd1 <- sd(as.numeric(concen_subset$min_value))
  min_wave1 <- subset(concen_subset, min_value == min_value1)
  min_wave1 <- unique(min_wave1$min_wavelength)
  min_wave_range <- range(as.numeric(concen_subset$min_wavelength))
  min_wave_range <- paste0(min_wave_range[1]," to ",min_wave_range[2])
  #AUC
  concen_AUC_mean <- mean(as.numeric(concen_subset$concen_AUC))
  concen_AUC_sd <- sd(as.numeric(concen_subset$concen_AUC))
  concentration_data[nrow(concentration_data) + 1, ] <- c(region_id,
                                                          ID,
                                                          max_wave1,
                                                          max_wave_range,
                                                          max_value1,
                                                          max_sd1,
                                                          min_wave1,
                                                          min_wave_range,
                                                          min_value1,
                                                          min_sd1,
                                                          region_AUC_mean,
                                                          region_AUC_sd)
  
}

concentration_data <- concentration_data[order(concentration_data$ID,decreasing=FALSE),]

concentration_data$max_wavelength <- as.numeric(concentration_data$max_wavelength)
concentration_data$max_value <- (format(round(as.numeric(concentration_data$max_value),5), scientific = FALSE))
concentration_data$max_value <- as.numeric(concentration_data$max_value)
concentration_data$max_sd <- (format(round(as.numeric(concentration_data$max_sd),5), scientific = FALSE))
concentration_data$max_sd <- as.numeric(concentration_data$max_sd)

concentration_data$min_wavelength <- as.numeric(concentration_data$min_wavelength)
concentration_data$min_value <- (format(round(as.numeric(concentration_data$min_value),5), scientific = FALSE))
concentration_data$min_value <- as.numeric(concentration_data$min_value)
concentration_data$min_sd <- (format(round(as.numeric(concentration_data$min_sd),5), scientific = FALSE))
concentration_data$min_sd <- as.numeric(concentration_data$min_sd)

concentration_data$curve_area <- (format(round(as.numeric(concentration_data$curve_area),5), scientific = FALSE))
concentration_data$curve_area <- as.numeric(concentration_data$curve_area)
concentration_data$curve_area_SD <- (format(round(as.numeric(concentration_data$curve_area_SD),5), scientific = FALSE))
concentration_data$curve_area_SD <- as.numeric(concentration_data$curve_area_SD)


file_path <- ('file_path/Hyperspec/Data_Review/Metrics_Data')
Index <- paste0("Results")
newpath <- file.path(file_path,Index,"/")
if(!dir.exists(newpath)){
  dir.create(newpath)
}
xlsx_save <- paste0("Concentration_Metric_Data.xlsx")
write.xlsx(concentration_data, file=paste0(newpath, xlsx_save))

#______________________________________________________________________________#

####Genus####

rm(list = setdiff(ls(),c("file_path","files","species_names")))
genus <- read.csv(files[3],header=TRUE)

all_first_x <- c(475.5741,
                 521.7546,
                 586.9506,
                 614.1156,
                 652.1466)

all_end_x <- c(519.0381,
               584.2341,
               611.3991,
               649.4301,
               668.4456)

genus <- genus %>%
  mutate(across(-c(X), as.numeric))

genus <- genus[-c(149,150),]

genus <- genus %>% 
  pivot_longer(!X,names_to="Wavelength",values_to="Deriv_2nd")

genus <- genus %>%
  mutate(Wavelength = abs(extract_numeric(Wavelength)))

genus <- na.omit(genus)

concen_ID <- c("25%","50%","75%","100%")
  
genus_avg <- data.frame(Genus_ID = character(0), Species_ID = character(0), Wavelength = numeric(0),Average.Value = numeric(0), max_value = numeric(0), min_value = numeric(0))
for(i in 1:length(species_names)){
  genus_subset <- as.data.frame(genus[grep(paste0("^",species_names[i]), genus$X), , drop=FALSE ])
  for(u in 1:length(all_first_x)){
    subset_section_data <- genus_subset %>% 
      dplyr::filter(Wavelength >= all_first_x[u] & Wavelength <= all_end_x[u])
    unique_waves <- unique(subset_section_data$Wavelength)
    for(y in 1:length(unique_waves)){
      wave_subset <- subset(subset_section_data,Wavelength == unique_waves[y])
      genus_id <- species_names[i]
      wavelength <- unique_waves[y]
      unique_species <- unique(wave_subset$X)
      for(h in 1:length(concen_ID)){
        concen_id <- concen_ID[h]
        try(for(t in 1:3){
          unique_species <- unique_species %>% str_replace(paste0("(?i)_",concen_id,"_",t), "") 
        })
        unique_species <- unique(unique_species)
      }
      for(g in 1:length(unique_species)){
        species_subset <- wave_subset[grepl(unique_species[g], wave_subset$X), , drop = FALSE]
        species_id <- unique_species[g]
        wavelength_species <- unique(species_subset$Wavelength)
        if(median(species_subset$Deriv_2nd) > 0){
          max_value_species <- max(species_subset$Deriv_2nd)
          min_value_species <- min(species_subset$Deriv_2nd)
          mean_value_species <- mean(species_subset$Deriv_2nd)
        } else if(median(species_subset$Deriv_2nd) < 0){
          species_subset$inverse_values <- as.numeric(-1 * species_subset$Deriv_2nd)
          max_value_species <- -1*(max(species_subset$inverse_values))
          min_value_species <- -1*(min(species_subset$inverse_values))
          mean_value_species <- -1*(mean(species_subset$inverse_values))
        }
        genus_avg[nrow(genus_avg) + 1, ] <- c(genus_id,species_id,wavelength_species,mean_value_species,max_value_species,min_value_species)
      }
    }
  }
}

genus_avg2 <- data.frame(Genus_ID = character(0), Species_ID = character(0), Region = character(0), max_value = numeric(0),max_wavelength = character(0), min_value = numeric(0), min_wavelength = character(0),region_AUC = numeric(0))
for(u in 1:length(all_first_x)){
  section_subset <- genus_avg %>% 
    dplyr::filter(Wavelength >= all_first_x[u] & Wavelength <= all_end_x[u])
  region <- paste0("region_",u)
  unique_genus <- unique(section_subset$Genus_ID)
  for(y in 1:length(unique_genus)){
    genus_select <- unique_genus[y]
    section_genus <- subset(section_subset,Genus_ID == genus_select)
    unique_species <- unique(section_genus$Species_ID)
    for(n in 1:length(unique_species)){
      species_select <- unique_species[n]
      section_species <- subset(section_genus,Species_ID == species_select)
      if(median(as.numeric(section_species$max_value)) > 0){
        max_value_species <- max(as.numeric(section_species$max_value))
        max_wave_species <- subset(section_species, max_value == max_value_species)
        max_wave_species <- unique(max_wave_species$Wavelength)
      } else if(median(as.numeric(section_species$max_value)) < 0){
        section_species$inverse_values <- as.numeric(-1 * as.numeric(section_species$max_value))
        max_value_species <- -1*(max(section_species$inverse_values))
        max_wave_species <- subset(section_species, max_value == max_value_species)
        max_wave_species <- unique(max_wave_species$Wavelength)
      }
      if(median(as.numeric(section_species$min_value)) > 0){
        min_value_species <- min(as.numeric(section_species$min_value))
        min_wave_species <- subset(section_species, min_value == min_value_species)
        min_wave_species <- unique(min_wave_species$Wavelength)
      } else if(median(as.numeric(section_species$min_value)) < 0){
        section_species$inverse_values <- as.numeric(-1 * as.numeric(section_species$min_value))
        min_value_species <- -1*(min(section_species$inverse_values))
        min_wave_species <- subset(section_species, min_value == min_value_species)
        min_wave_species <- unique(min_wave_species$Wavelength)
      }
      section_species$Wavelength <- as.numeric(section_species$Wavelength)
      section_species$Average.Value <- as.numeric(section_species$Average.Value)
      region_auc <- abs(DescTools::AUC(section_species$Wavelength,section_species$Average.Value))
      genus_avg2[nrow(genus_avg2) + 1, ] <- c(genus_select,species_select,region,max_value_species,max_wave_species,min_value_species,min_wave_species,region_auc)
    }
  }
}


rm(list = setdiff(ls(),c("file_path","files","species_names","genus","genus_avg","genus_avg2")))

genus_data <- data.frame(Region = character(0),
                                 Genus = character(0),
                                 max_wavelength = numeric(0),
                                 max_wave_range = character(0),
                                 max_value = numeric(0),
                                 max_sd = character(0),
                                 min_wavelength = numeric(0),
                                 min_wave_range = character(0),
                                 min_value = numeric(0),
                                 min_sd = character(0),
                                 curve_area = numeric(0),
                                 curve_area_SD = numeric(0))

genus_avg2[genus_avg2$Region=="region_5", "Region"] <- "region_8"
genus_avg2[genus_avg2$Region=="region_4", "Region"] <- "region_7"
genus_avg2[genus_avg2$Region=="region_3", "Region"] <- "region_6"
genus_avg2[genus_avg2$Region=="region_2", "Region"] <- "region_5"
genus_avg2[genus_avg2$Region=="region_1", "Region"] <- "region_4"
unique_regions <- unique(genus_avg2$Region)

for(u in 1:length(unique_regions)){
  region_subset <- subset(genus_avg2,Region == unique_regions[u])
  region_id <- unique_regions[u]
  unique_genus <- unique(region_subset$Genus_ID)
  for(p in 1:length(unique_genus)){
    region_genus_subset <- subset(region_subset,Genus_ID == unique_genus[p])
    Genus <- unique_genus[p]
    #max
    if(median(as.numeric(region_genus_subset$max_value)) > 0){
      max_value1 <- max(as.numeric(region_genus_subset$max_value))
      max_sd1 <- sd(as.numeric(region_genus_subset$max_value))
      max_wave1 <- subset(region_genus_subset, max_value == max_value1)
      max_wave1 <- unique(max_wave1$max_wavelength)
    } else if(median(as.numeric(region_genus_subset$max_value)) < 0){
      region_genus_subset$inverse_values <- as.numeric(-1 * as.numeric(region_genus_subset$max_value))
      max_sd1 <- sd(as.numeric(region_genus_subset$inverse_values))
      max_value1 <- -1*(max(region_genus_subset$inverse_values))
      max_wave1 <- subset(region_genus_subset, max_value == max_value1)
      max_wave1 <- unique(max_wave1$max_wavelength)
    }
    max_wave_range <- range(as.numeric(region_genus_subset$max_wavelength))
    max_wave_range <- paste0(max_wave_range[1]," to ",max_wave_range[2])
    #min
    if(median(as.numeric(region_genus_subset$min_value)) > 0){
      min_value1 <- min(as.numeric(region_genus_subset$min_value))
      min_sd1 <- sd(as.numeric(region_genus_subset$min_value))
      min_wave1 <- subset(region_genus_subset, min_value == min_value1)
      min_wave1 <- unique(min_wave1$min_wavelength)
    } else if(median(as.numeric(region_genus_subset$min_value)) < 0){
      region_genus_subset$inverse_values <- as.numeric(-1 * as.numeric(region_genus_subset$min_value))
      min_sd1 <- sd(as.numeric(region_genus_subset$inverse_values))
      min_value1 <- -1*(min(region_genus_subset$inverse_values))
      min_wave1 <- subset(region_genus_subset, min_value == min_value1)
      min_wave1 <- unique(min_wave1$min_wavelength)
    }
    min_wave_range <- range(as.numeric(region_genus_subset$min_wavelength))
    min_wave_range <- paste0(min_wave_range[1]," to ",min_wave_range[2])
    #AUC
    region_AUC_mean <- mean(as.numeric(region_genus_subset$region_AUC))
    region_AUC_sd <- sd(as.numeric(region_genus_subset$region_AUC))
    genus_data[nrow(genus_data) + 1, ] <- c(region_id,
                                            Genus,
                                            max_wave1,
                                            max_wave_range,
                                            max_value1,
                                            max_sd1,
                                            min_wave1,
                                            min_wave_range,
                                            min_value1,
                                            min_sd1,
                                            region_AUC_mean,
                                            region_AUC_sd)
  }
}

unique_genus <- unique(region_subset$Genus_ID)
for(u in 1:length(unique_genus)){
  genus_subset <- subset(genus_avg2,Genus_ID == unique_genus[u])
  region_id <- 'R4-R8'
  Genus <- unique_genus[u]
  #max
  max_value1 <- max(as.numeric(genus_subset$max_value))
  max_sd1 <- sd(as.numeric(genus_subset$max_value))
  max_wave1 <- subset(genus_subset, max_value == max_value1)
  max_wave1 <- unique(max_wave1$max_wavelength)
  max_wave_range <- range(as.numeric(genus_subset$max_wavelength))
  max_wave_range <- paste0(max_wave_range[1]," to ",max_wave_range[2])
  #min
  min_value1 <- min(as.numeric(genus_subset$min_value))
  min_sd1 <- sd(as.numeric(genus_subset$min_value))
  min_wave1 <- subset(genus_subset, min_value == min_value1)
  min_wave1 <- unique(min_wave1$min_wavelength)
  min_wave_range <- range(as.numeric(genus_subset$min_wavelength))
  min_wave_range <- paste0(min_wave_range[1]," to ",min_wave_range[2])
  #AUC
  region_AUC_mean <- mean(as.numeric(genus_subset$region_AUC))
  region_AUC_sd <- sd(as.numeric(genus_subset$region_AUC))
  genus_data[nrow(genus_data) + 1, ] <- c(region_id,
                                          Genus,
                                          max_wave1,
                                          max_wave_range,
                                          max_value1,
                                          max_sd1,
                                          min_wave1,
                                          min_wave_range,
                                          min_value1,
                                          min_sd1,
                                          region_AUC_mean,
                                          region_AUC_sd)
  
}

genus_data <- genus_data[order(genus_data$Genus,decreasing=FALSE),]

genus_data$max_wavelength <- as.numeric(genus_data$max_wavelength)
genus_data$max_value <- (format(round(as.numeric(genus_data$max_value),5), scientific = FALSE))
genus_data$max_value <- as.numeric(genus_data$max_value)
genus_data$max_sd <- (format(round(as.numeric(genus_data$max_sd),5), scientific = FALSE))
genus_data$max_sd <- as.numeric(genus_data$max_sd)

genus_data$min_wavelength <- as.numeric(genus_data$min_wavelength)
genus_data$min_value <- (format(round(as.numeric(genus_data$min_value),5), scientific = FALSE))
genus_data$min_value <- as.numeric(genus_data$min_value)
genus_data$min_sd <- (format(round(as.numeric(genus_data$min_sd),5), scientific = FALSE))
genus_data$min_sd <- as.numeric(genus_data$min_sd)

genus_data$curve_area <- (format(round(as.numeric(genus_data$curve_area),5), scientific = FALSE))
genus_data$curve_area <- as.numeric(genus_data$curve_area)
genus_data$curve_area_SD <- (format(round(as.numeric(genus_data$curve_area_SD),5), scientific = FALSE))
genus_data$curve_area_SD <- as.numeric(genus_data$curve_area_SD)

file_path <- ('file_path/Hyperspec/Data_Review/Metrics_Data')
Index <- paste0("Results")
newpath <- file.path(file_path,Index,"/")
if(!dir.exists(newpath)){
  dir.create(newpath)
}
xlsx_save <- paste0("Genus_Metric_Data.xlsx")
write.xlsx(genus_data, file=paste0(newpath, xlsx_save))

####Species####

rm(list = setdiff(ls(),c("file_path","files","species_names")))
species <- read.csv(files[3],header=TRUE)

all_first_x <- c(475.5741,
                 521.7546,
                 586.9506,
                 614.1156,
                 652.1466)

all_end_x <- c(519.0381,
               584.2341,
               611.3991,
               649.4301,
               668.4456)

species <- species %>%
  mutate(across(-c(X), as.numeric))

species <- species %>% 
  pivot_longer(!X,names_to="Wavelength",values_to="Deriv_2nd")

species <- species %>%
  mutate(Wavelength = abs(extract_numeric(Wavelength)))

species <- na.omit(species)

concen_ID <- c("25%","50%","75%","100%")
species_ID <- unique(species$X)

for(h in 1:length(concen_ID)){
  concen_id <- concen_ID[h]
  for(z in 1:3){
    species_ID <- species_ID %>% str_replace(paste0("(?i)_",concen_id,"_",z),"") 
  }
  species_ID <- unique(species_ID)
}

species_avg <- data.frame(Species_ID = character(0), Wavelength = numeric(0),Average.Value = numeric(0), max_value = numeric(0), min_value = numeric(0))
for(i in 1:length(species_ID)){
  species_subset1 <- as.data.frame(species[grep(paste0("^",species_ID[i]), species$X), , drop=FALSE ])
  try(for(u in 1:length(all_first_x)){
    subset_section_data <- species_subset1 %>% 
      dplyr::filter(Wavelength >= all_first_x[u] & Wavelength <= all_end_x[u])
    unique_waves <- unique(subset_section_data$Wavelength)
    for(y in 1:length(unique_waves)){
      wave_subset <- subset(subset_section_data,Wavelength == unique_waves[y])
      wavelength <- unique_waves[y]
      unique_species <- unique(wave_subset$X)
      for(h in 1:length(concen_ID)){
        concen_id <- concen_ID[h]
        try(for(t in 1:3){
          unique_species <- unique_species %>% str_replace(paste0("(?i)%_",t), "%") 
        })
        unique_species <- unique(unique_species)
      }
      for(g in 1:length(unique_species)){
        species_subset <- wave_subset[grepl(unique_species[g], wave_subset$X), , drop = FALSE]
        species_id <- unique_species[g]
        wavelength_species <- unique(species_subset$Wavelength)
        if(median(species_subset$Deriv_2nd) > 0){
          max_value_species <- max(species_subset$Deriv_2nd)
          min_value_species <- min(species_subset$Deriv_2nd)
          mean_value_species <- mean(species_subset$Deriv_2nd)
        } else if(median(species_subset$Deriv_2nd) < 0){
          species_subset$inverse_values <- as.numeric(-1 * species_subset$Deriv_2nd)
          max_value_species <- -1*(max(species_subset$inverse_values))
          min_value_species <- -1*(min(species_subset$inverse_values))
          mean_value_species <- -1*(mean(species_subset$inverse_values))
        }
        species_avg[nrow(species_avg) + 1, ] <- c(species_id,wavelength_species,mean_value_species,max_value_species,min_value_species)
      }
    }
  })
}

species_avg$Wavelength <- as.numeric(species_avg$Wavelength)

species_avg2 <- data.frame(Species_ID = character(0), Region = character(0), max_value = numeric(0),max_wavelength = character(0), min_value = numeric(0), min_wavelength = character(0),region_AUC = numeric(0))
for(i in 1:length(species_ID)){
  species_subset1 <- as.data.frame(species_avg[grep(paste0("^",species_ID[i]), species_avg$Species_ID), , drop=FALSE ])
  try(for(u in 1:length(all_first_x)){
    section_subset <- species_subset1 %>% 
      dplyr::filter(Wavelength >= all_first_x[u] & Wavelength <= all_end_x[u])
    region <- paste0("region_",u)
    unique_species <- unique(section_subset$Species_ID)
    for(n in 1:length(unique_species)){
      species_select <- unique_species[n]
      subset_species2 <- subset(section_subset, Species_ID == species_select)
      if(median(as.numeric(subset_species2$max_value)) > 0){
        max_value_species <- max(as.numeric(subset_species2$max_value))
        max_wave_species <- subset(subset_species2, max_value == max_value_species)
        max_wave_species <- unique(max_wave_species$Wavelength)
      } else if(median(as.numeric(subset_species2$max_value)) < 0){
        subset_species2$inverse_values <- as.numeric(-1 * as.numeric(subset_species2$max_value))
        max_value_species <- -1*(max(subset_species2$inverse_values))
        max_wave_species <- subset(subset_species2, max_value == max_value_species)
        max_wave_species <- unique(max_wave_species$Wavelength)
      }
      if(median(as.numeric(subset_species2$min_value)) > 0){
        min_value_species <- min(as.numeric(subset_species2$min_value))
        min_wave_species <- subset(subset_species2, min_value == min_value_species)
        min_wave_species <- unique(min_wave_species$Wavelength)
      } else if(median(as.numeric(subset_species2$min_value)) < 0){
        subset_species2$inverse_values <- as.numeric(-1 * as.numeric(subset_species2$min_value))
        min_value_species <- -1*(min(subset_species2$inverse_values))
        min_wave_species <- subset(subset_species2, min_value == min_value_species)
        min_wave_species <- unique(min_wave_species$Wavelength)
      }
      subset_species2$Wavelength <- as.numeric(subset_species2$Wavelength)
      subset_species2$Average.Value <- as.numeric(subset_species2$Average.Value)
      region_auc <- abs(DescTools::AUC(subset_species2$Wavelength,subset_species2$Average.Value))
      species_avg2[nrow(species_avg2) + 1, ] <- c(species_select,region,max_value_species,max_wave_species,min_value_species,min_wave_species,region_auc)
    }
  })
}

rm(list = setdiff(ls(),c("file_path","files","species_names","species","species_avg","species_avg2","concen_ID")))

species_data <- data.frame(Region = character(0),
                         Species = character(0),
                         max_wavelength = numeric(0),
                         max_wave_range = character(0),
                         max_value = numeric(0),
                         max_sd = character(0),
                         min_wavelength = numeric(0),
                         min_wave_range = character(0),
                         min_value = numeric(0),
                         min_sd = character(0),
                         curve_area = numeric(0),
                         curve_area_SD = numeric(0))

species_avg2[species_avg2$Region=="region_5", "Region"] <- "region_8"
species_avg2[species_avg2$Region=="region_4", "Region"] <- "region_7"
species_avg2[species_avg2$Region=="region_3", "Region"] <- "region_6"
species_avg2[species_avg2$Region=="region_2", "Region"] <- "region_5"
species_avg2[species_avg2$Region=="region_1", "Region"] <- "region_4"
unique_regions <- unique(species_avg2$Region)

for(u in 1:length(unique_regions)){
  region_subset <- subset(species_avg2,Region == unique_regions[u])
  region_id <- unique_regions[u]
  unique_species <- unique(region_subset$Species_ID)
  for(h in 1:length(concen_ID)){
    concen_id <- concen_ID[h]
    unique_species <- unique_species %>% str_replace(paste0("(?i)_",concen_id),"") 
    unique_species <- unique(unique_species)
  }
  for(p in 1:length(unique_species)){
    region_species_subset <- as.data.frame(region_subset[grep(paste0("^",unique_species[p]), region_subset$Species_ID), , drop=FALSE ])
    Species <- unique_species[p]
    #max
    if(median(as.numeric(region_species_subset$max_value)) > 0){
      max_value1 <- max(as.numeric(region_species_subset$max_value))
      max_sd1 <- sd(as.numeric(region_species_subset$max_value))
      max_wave1 <- subset(region_species_subset, max_value == max_value1)
      max_wave1 <- unique(max_wave1$max_wavelength)
    } else if(median(as.numeric(region_species_subset$max_value)) < 0){
      region_species_subset$inverse_values <- as.numeric(-1 * as.numeric(region_species_subset$max_value))
      max_sd1 <- sd(as.numeric(region_species_subset$inverse_values))
      max_value1 <- -1*(max(region_species_subset$inverse_values))
      max_wave1 <- subset(region_species_subset, max_value == max_value1)
      max_wave1 <- unique(max_wave1$max_wavelength)
    }
    max_wave_range <- range(as.numeric(region_species_subset$max_wavelength))
    max_wave_range <- paste0(max_wave_range[1]," to ",max_wave_range[2])
    #min
    if(median(as.numeric(region_species_subset$min_value)) > 0){
      min_value1 <- min(as.numeric(region_species_subset$min_value))
      min_sd1 <- sd(as.numeric(region_species_subset$min_value))
      min_wave1 <- subset(region_species_subset, min_value == min_value1)
      min_wave1 <- unique(min_wave1$min_wavelength)
    } else if(median(as.numeric(region_species_subset$min_value)) < 0){
      region_species_subset$inverse_values <- as.numeric(-1 * as.numeric(region_species_subset$min_value))
      min_sd1 <- sd(as.numeric(region_species_subset$inverse_values))
      min_value1 <- -1*(min(region_species_subset$inverse_values))
      min_wave1 <- subset(region_species_subset, min_value == min_value1)
      min_wave1 <- unique(min_wave1$min_wavelength)
    }
    min_wave_range <- range(as.numeric(region_species_subset$min_wavelength))
    min_wave_range <- paste0(min_wave_range[1]," to ",min_wave_range[2])
    #AUC
    region_AUC_mean <- mean(as.numeric(region_species_subset$region_AUC))
    region_AUC_sd <- sd(as.numeric(region_species_subset$region_AUC))
    species_data[nrow(species_data) + 1, ] <- c(region_id,
                                            Species,
                                            max_wave1,
                                            max_wave_range,
                                            max_value1,
                                            max_sd1,
                                            min_wave1,
                                            min_wave_range,
                                            min_value1,
                                            min_sd1,
                                            region_AUC_mean,
                                            region_AUC_sd)
  }
}

unique_species <- unique(region_subset$Species_ID)
for(u in 1:length(unique_species)){
  for(h in 1:length(concen_ID)){
    concen_id <- concen_ID[h]
    unique_species <- unique_species %>% str_replace(paste0("(?i)_",concen_id),"") 
    unique_species <- unique(unique_species)
  }
  species_subset2 <- as.data.frame(species_avg2[grep(paste0("^",unique_species[u]), species_avg2$Species_ID), , drop=FALSE ])
  region_id <- 'R4-R8'
  Species <- unique_species[u]
  #max
  max_value1 <- max(as.numeric(species_subset2$max_value))
  max_sd1 <- sd(as.numeric(species_subset2$max_value))
  max_wave1 <- subset(species_subset2, max_value == max_value1)
  max_wave1 <- unique(max_wave1$max_wavelength)
  max_wave_range <- range(as.numeric(species_subset2$max_wavelength))
  max_wave_range <- paste0(max_wave_range[1]," to ",max_wave_range[2])
  #min
  min_value1 <- min(as.numeric(species_subset2$min_value))
  min_sd1 <- sd(as.numeric(species_subset2$min_value))
  min_wave1 <- subset(species_subset2, min_value == min_value1)
  min_wave1 <- unique(min_wave1$min_wavelength)
  min_wave_range <- range(as.numeric(species_subset2$min_wavelength))
  min_wave_range <- paste0(min_wave_range[1]," to ",min_wave_range[2])
  #AUC
  region_AUC_mean <- mean(as.numeric(species_subset2$region_AUC))
  region_AUC_sd <- sd(as.numeric(species_subset2$region_AUC))
  species_data[nrow(species_data) + 1, ] <- c(region_id,
                                          Species,
                                          max_wave1,
                                          max_wave_range,
                                          max_value1,
                                          max_sd1,
                                          min_wave1,
                                          min_wave_range,
                                          min_value1,
                                          min_sd1,
                                          region_AUC_mean,
                                          region_AUC_sd)
  
}

species_data <- species_data[order(species_data$Species,decreasing=FALSE),]

species_data$max_wavelength <- as.numeric(species_data$max_wavelength)
species_data$max_value <- (format(round(as.numeric(species_data$max_value),5), scientific = FALSE))
species_data$max_value <- as.numeric(species_data$max_value)
species_data$max_sd <- (format(round(as.numeric(species_data$max_sd),5), scientific = FALSE))
species_data$max_sd <- as.numeric(species_data$max_sd)

species_data$min_wavelength <- as.numeric(species_data$min_wavelength)
species_data$min_value <- (format(round(as.numeric(species_data$min_value),5), scientific = FALSE))
species_data$min_value <- as.numeric(species_data$min_value)
species_data$min_sd <- (format(round(as.numeric(species_data$min_sd),5), scientific = FALSE))
species_data$min_sd <- as.numeric(species_data$min_sd)

species_data$curve_area <- (format(round(as.numeric(species_data$curve_area),5), scientific = FALSE))
species_data$curve_area <- as.numeric(species_data$curve_area)
species_data$curve_area_SD <- (format(round(as.numeric(species_data$curve_area_SD),5), scientific = FALSE))
species_data$curve_area_SD <- as.numeric(species_data$curve_area_SD)

file_path <- ('file_path/Hyperspec/Data_Review/Metrics_Data')
Index <- paste0("Results")
newpath <- file.path(file_path,Index,"/")
if(!dir.exists(newpath)){
  dir.create(newpath)
}
xlsx_save <- paste0("Species_Metric_Data.xlsx")
write.xlsx(species_data, file=paste0(newpath, xlsx_save))


####Ratio metrics####

file_path <- ('file_path/Hyperspec/Data_Review/Metrics_Data')

files <- list.files(file_path, full.names = T)

concen <- read.csv(files[1],header=TRUE)

all_first_x <- c(404.9451,
                 432.1101,
                 453.8421,
                 475.5741,
                 521.7546,
                 586.9506,
                 614.1156,
                 652.1466,
                 671.1621,
                 701.0436)

all_end_x <- c(432.1101,
               451.1256,
               472.8576,
               519.0381,
               584.2341,
               611.3991,
               649.4301,
               668.4456,
               698.3271,
               733.6416)

concen <- concen %>%
  mutate(across(-c(X), as.numeric))

concen <- concen %>% 
  pivot_longer(!X,names_to="Wavelength",values_to="Deriv_2nd")

concen <- concen %>%
  mutate(Wavelength = abs(extract_numeric(Wavelength)))

concen <- na.omit(concen)

concen_numbers <- c("25%","50%","75%","100%")

concen_avg2 <- data.frame(Concen_ID = character(0), Species_ID = character(0), Region = character(0), max_value = numeric(0),max_wavelength = character(0), min_value = numeric(0), min_wavelength = character(0),region_AUC = numeric(0),maxima_ratio = numeric(0), auc_ratio = numeric(0))
for(i in 1:length(concen_numbers)){
  concen_subset <- as.data.frame(concen[grep(paste0("(?i)",concen_numbers[i]), concen$X), , drop=FALSE ])
  concen_select <- concen_numbers[i]
  species_ID <- unique(concen_subset$X)
  for(h in 1:length(concen_numbers)){
    concen_id <- concen_numbers[h]
    for(z in 1:3){
      species_ID <- species_ID %>% str_replace(paste0("(?i)_",concen_id,"_",z),"") 
    }
    species_ID <- unique(species_ID)
  }
  for(j in 1:length(species_ID)){
    spec_concen_subset <- as.data.frame(concen_subset[grep(paste0("^",species_ID[j]), concen_subset$X), , drop=FALSE ])
    for(u in 1:length(all_first_x)){
      subset_section_data <- spec_concen_subset %>% 
        dplyr::filter(Wavelength >= all_first_x[u] & Wavelength <= all_end_x[u])
      region_9_data <- spec_concen_subset %>% 
        dplyr::filter(Wavelength >= all_first_x[9] & Wavelength <= all_end_x[9])
      region <- paste0("region_",u)
      #unique_waves <- unique(subset_section_data$Wavelength)
      rep_numbers <- unique(subset_section_data$X)
      rep_numbers <- rep_numbers %>% str_replace(paste0(".*%_"),"")
      rep_numbers <- as.numeric(rep_numbers)
      for(f in 1:length(rep_numbers)){
        spec_concen_num_subset <- as.data.frame(subset_section_data[grep(paste0("(?i)_",concen_numbers[i],"_",f), subset_section_data$X), , drop=FALSE ])
        region_9_subset <- as.data.frame(region_9_data[grep(paste0("(?i)_",concen_numbers[i],"_",f), region_9_data$X), , drop=FALSE ])
        species_select <- unique(spec_concen_num_subset$X)
        
        if(median(as.numeric(spec_concen_num_subset$Deriv_2nd)) > 0){
          max_value_species <- max(as.numeric(spec_concen_num_subset$Deriv_2nd))
          max_wave_species <- subset(spec_concen_num_subset, Deriv_2nd == max_value_species)
          max_wave_species <- unique(max_wave_species$Wavelength)
        } else if(median(as.numeric(spec_concen_num_subset$Deriv_2nd)) < 0){
          spec_concen_num_subset$inverse_values <- as.numeric(-1 * as.numeric(spec_concen_num_subset$Deriv_2nd))
          max_value_species <- -1*(max(spec_concen_num_subset$inverse_values))
          max_wave_species <- subset(spec_concen_num_subset, Deriv_2nd == max_value_species)
          max_wave_species <- unique(max_wave_species$Wavelength)
        }
        if(median(as.numeric(spec_concen_num_subset$Deriv_2nd)) > 0){
          min_value_species <- min(as.numeric(spec_concen_num_subset$Deriv_2nd))
          min_wave_species <- subset(spec_concen_num_subset, Deriv_2nd == min_value_species)
          min_wave_species <- unique(min_wave_species$Wavelength)
        } else if(median(as.numeric(spec_concen_num_subset$Deriv_2nd)) < 0){
          spec_concen_num_subset$inverse_values <- as.numeric(-1 * as.numeric(spec_concen_num_subset$Deriv_2nd))
          min_value_species <- -1*(min(spec_concen_num_subset$inverse_values))
          min_wave_species <- subset(spec_concen_num_subset, Deriv_2nd == min_value_species)
          min_wave_species <- unique(min_wave_species$Wavelength)
        }
        spec_concen_num_subset$Wavelength <- as.numeric(spec_concen_num_subset$Wavelength)
        region_auc <- abs(DescTools::AUC(spec_concen_num_subset$Wavelength,spec_concen_num_subset$Deriv_2nd))
        
        region_9_max <- max(as.numeric(region_9_subset$Deriv_2nd))
        region_9_max_ratio <- abs((max_value_species)/(region_9_max))
        
        region_9_auc <- abs(DescTools::AUC(region_9_subset$Wavelength,region_9_subset$Deriv_2nd))
        region_9_auc_ratio <- abs((region_auc)/(region_9_auc))
        
        concen_avg2[nrow(concen_avg2) + 1, ] <- c(concen_select,species_select,region,max_value_species,
                                                  max_wave_species,min_value_species,min_wave_species,
                                                  region_auc,region_9_max_ratio,region_9_auc_ratio)
      }
    }
  }
}

rm(list = setdiff(ls(),c("file_path","files","species_names","concen","concen_avg2")))

concentration_data <- list()

concentration_list1 <- list(concen_avg2)
names(concentration_list1) <- 'All_Data'
concentration_data <- append(concentration_data,concentration_list1)

colnames(concen_avg2)
concentration_averages <- data.frame(Region = character(0),
                                     ID = character(0),
                                     max_wavelength = numeric(0),
                                     max_wave_range = character(0),
                                     max_value = numeric(0),
                                     max_sd = character(0),
                                     min_wavelength = numeric(0),
                                     min_wave_range = character(0),
                                     min_value = numeric(0),
                                     min_sd = character(0),
                                     curve_area = numeric(0),
                                     curve_area_SD = numeric(0),
                                     max_peak_ratio = numeric(0),
                                     max_peak_ratio_SD = numeric(0),
                                     curve_area_ratio = numeric(0),
                                     curve_area_ratio_SD = numeric(0))

unique_regions <- unique(concen_avg2$Region)

for(u in 1:length(unique_regions)){
  region_subset <- subset(concen_avg2,Region == unique_regions[u])
  region_id <- unique_regions[u]
  unique_concen <- unique(region_subset$Concen_ID)
  for(p in 1:length(unique_concen)){
    region_concen_subset <- subset(region_subset,Concen_ID == unique_concen[p])
    ID <- unique_concen[p]
    #max
    if(median(as.numeric(region_concen_subset$max_value)) > 0){
      max_value1 <- max(as.numeric(region_concen_subset$max_value))
      max_sd1 <- sd(as.numeric(region_concen_subset$max_value))
      max_wave1 <- subset(region_concen_subset, max_value == max_value1)
      max_wave1 <- unique(max_wave1$max_wavelength)
    } else if(median(as.numeric(region_concen_subset$max_value)) < 0){
      region_concen_subset$inverse_values <- as.numeric(-1 * as.numeric(region_concen_subset$max_value))
      max_sd1 <- sd(as.numeric(region_concen_subset$inverse_values))
      max_value1 <- -1*(max(region_concen_subset$inverse_values))
      max_wave1 <- subset(region_concen_subset, max_value == max_value1)
      max_wave1 <- unique(max_wave1$max_wavelength)
    }
    max_wave_range <- range(as.numeric(region_concen_subset$max_wavelength))
    max_wave_range <- paste0(max_wave_range[1]," to ",max_wave_range[2])
    #min
    if(median(as.numeric(region_concen_subset$min_value)) > 0){
      min_value1 <- min(as.numeric(region_concen_subset$min_value))
      min_sd1 <- sd(as.numeric(region_concen_subset$min_value))
      min_wave1 <- subset(region_concen_subset, min_value == min_value1)
      min_wave1 <- unique(min_wave1$min_wavelength)
    } else if(median(as.numeric(region_concen_subset$min_value)) < 0){
      region_concen_subset$inverse_values <- as.numeric(-1 * as.numeric(region_concen_subset$min_value))
      min_sd1 <- sd(as.numeric(region_concen_subset$inverse_values))
      min_value1 <- -1*(min(region_concen_subset$inverse_values))
      min_wave1 <- subset(region_concen_subset, min_value == min_value1)
      min_wave1 <- unique(min_wave1$min_wavelength)
    }
    min_wave_range <- range(as.numeric(region_concen_subset$min_wavelength))
    min_wave_range <- paste0(min_wave_range[1]," to ",min_wave_range[2])
    #AUC
    region_AUC_mean <- mean(as.numeric(region_concen_subset$region_AUC))
    region_AUC_sd <- sd(as.numeric(region_concen_subset$region_AUC))
    #ratios
    maxima_ratio_mean <- mean(as.numeric(region_concen_subset$maxima_ratio))
    maxima_ratio_sd <- sd(as.numeric(region_concen_subset$maxima_ratio))
    auc_ratio_mean <- mean(as.numeric(region_concen_subset$auc_ratio))
    auc_ratio_sd <- sd(as.numeric(region_concen_subset$auc_ratio))
    
    concentration_averages[nrow(concentration_averages) + 1, ] <- c(region_id,
                                                            ID,
                                                            max_wave1,
                                                            max_wave_range,
                                                            max_value1,
                                                            max_sd1,
                                                            min_wave1,
                                                            min_wave_range,
                                                            min_value1,
                                                            min_sd1,
                                                            region_AUC_mean,
                                                            region_AUC_sd,
                                                            maxima_ratio_mean,
                                                            maxima_ratio_sd,
                                                            auc_ratio_mean,
                                                            auc_ratio_sd)
  }
}

concentration_averages <- concentration_averages[order(concentration_averages$ID,decreasing=FALSE),]

concentration_averages$max_wavelength <- as.numeric(concentration_averages$max_wavelength)
concentration_averages$max_value <- (format(round(as.numeric(concentration_averages$max_value),5), scientific = FALSE))
concentration_averages$max_value <- as.numeric(concentration_averages$max_value)
concentration_averages$max_sd <- (format(round(as.numeric(concentration_averages$max_sd),5), scientific = FALSE))
concentration_averages$max_sd <- as.numeric(concentration_averages$max_sd)

concentration_averages$min_wavelength <- as.numeric(concentration_averages$min_wavelength)
concentration_averages$min_value <- (format(round(as.numeric(concentration_averages$min_value),5), scientific = FALSE))
concentration_averages$min_value <- as.numeric(concentration_averages$min_value)
concentration_averages$min_sd <- (format(round(as.numeric(concentration_averages$min_sd),5), scientific = FALSE))
concentration_averages$min_sd <- as.numeric(concentration_averages$min_sd)

concentration_averages$curve_area <- (format(round(as.numeric(concentration_averages$curve_area),5), scientific = FALSE))
concentration_averages$curve_area <- as.numeric(concentration_averages$curve_area)
concentration_averages$curve_area_SD <- (format(round(as.numeric(concentration_averages$curve_area_SD),5), scientific = FALSE))
concentration_averages$curve_area_SD <- as.numeric(concentration_averages$curve_area_SD)

concentration_averages$max_peak_ratio <- (format(round(as.numeric(concentration_averages$max_peak_ratio),5), scientific = FALSE))
concentration_averages$max_peak_ratio <- as.numeric(concentration_averages$max_peak_ratio)
concentration_averages$max_peak_ratio_SD <- (format(round(as.numeric(concentration_averages$max_peak_ratio_SD),5), scientific = FALSE))
concentration_averages$max_peak_ratio_SD <- as.numeric(concentration_averages$max_peak_ratio_SD)

concentration_averages$curve_area_ratio <- (format(round(as.numeric(concentration_averages$curve_area_ratio),5), scientific = FALSE))
concentration_averages$curve_area_ratio <- as.numeric(concentration_averages$curve_area_ratio)
concentration_averages$curve_area_ratio_SD <- (format(round(as.numeric(concentration_averages$curve_area_ratio_SD),5), scientific = FALSE))
concentration_averages$curve_area_ratio_SD <- as.numeric(concentration_averages$curve_area_ratio_SD)

concentration_list2 <- list(concentration_averages)
names(concentration_list2) <- 'Averaged_Data'
concentration_data <- append(concentration_data,concentration_list2)

file_path <- ('file_path/Hyperspec/Data_Review/Metrics_Data')
Index <- paste0("Results")
newpath <- file.path(file_path,Index,"/")
if(!dir.exists(newpath)){
  dir.create(newpath)
}
xlsx_save <- paste0("Concentration_Ratio_Data.xlsx")
write.xlsx(concentration_data, file=paste0(newpath, xlsx_save))
