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

all_xlsx_raw <- list()
all_xlsx_smooth <- list()
all_xlsx_norm <- list()
all_xlsx_der1 <- list()
all_xlsx_der2 <- list()

genus_path <- ('Synechocystis/Synechocystis_sp_PCC6803')
#File name assignment of the save file for each species - change only the Genus/Culture ID (i.e., Anabaena_UTEX1444_avgs.xlsx, Oscillatoria_UTEX390_avgs.xlsx)

##Set working directory/file paths for locations of XLSX files
setwd(paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/smooth_norm"))
file_path <- paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/smooth_norm")
raw_path <- paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path)

#concentration order
concentration <- c("25%",
                   "50%",
                   "75%",
                   "100%")

####Raw Data####

raw_files <- list.files(raw_path, full.names = T, pattern = "Raw_Mean.xlsx") #List files that only end in the "Der2_Mean.xlsx" file name
raw_xlsx_file <- read.xlsx(raw_files, colNames = TRUE) #Read xlsx files from the previous line

#Fill-in missing results
unique_concentration <- unique(raw_xlsx_file$Concentration)
concentration_diff <- setdiff(concentration,unique_concentration)

if(identical(concentration_diff, character(0)) == FALSE){
  Genus <- unique(raw_xlsx_file$Genus)
  Species <- unique(raw_xlsx_file$Species)
  Culture_Collect <- unique(raw_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(raw_xlsx_file$Collect_ID_Num)
  
  missing_concentration <- data.frame(Genus = character(0), Species = character(0), 
                                      Culture_Collect = character(0), Collect_ID_Num = character(0),
                                      Concentration = character(0),Replicate = character(0))
  
  for(i in 1:length(concentration_diff)){
    concentration_ID <- concentration_diff[[i]]
    for(r in 1:3){
      replicate_ID <- r
      replicate_ID <- as.character(replicate_ID)
      missing_concentration[nrow(missing_concentration) + 1, ] <- c(Genus,Species,
                                                                    Culture_Collect,
                                                                    Collect_ID_Num,
                                                                    concentration_ID,replicate_ID)
    }
  }
  
  raw_xlsx_file <- merge(raw_xlsx_file,missing_concentration,by=c("Genus","Species",
                                                                  "Culture_Collect",
                                                                  "Collect_ID_Num",
                                                                  "Concentration","Replicate"),all=TRUE) 
}

concen_replicate <- data.frame(raw_xlsx_file$Concentration,raw_xlsx_file$Replicate)
colnames(concen_replicate)[1] <- 'Concentration'
colnames(concen_replicate)[2] <- 'Replicate'

concen_replicate_main <- data.frame('Concentration' = c("100%","100%","100%",
                                                        "25%","25%","25%",
                                                        "50%","50%","50%",
                                                        "75%","75%","75%"),
                                    'Replicate' = c("1","2","3",
                                                    "1","2","3",
                                                    "1","2","3",
                                                    "1","2","3"))

replicate_diff <- setdiff(concen_replicate_main,concen_replicate)

if(identical(replicate_diff, character(0)) == FALSE){
  Genus <- unique(raw_xlsx_file$Genus)
  Species <- unique(raw_xlsx_file$Species)
  Culture_Collect <- unique(raw_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(raw_xlsx_file$Collect_ID_Num)
  
  missing_replicate <- data.frame(Genus = character(0), Species = character(0), 
                                      Culture_Collect = character(0), Collect_ID_Num = character(0),
                                      Concentration = character(0),Replicate = character(0))
  
  for(i in 1:dim(replicate_diff)[1]){
    concentration_ID <- replicate_diff[i,1]
    replicate_ID <- replicate_diff[i,2]

    missing_replicate[nrow(missing_replicate) + 1, ] <- c(Genus,Species,
                                                                  Culture_Collect,
                                                                  Collect_ID_Num,
                                                                  concentration_ID,replicate_ID)
  }
  
  raw_xlsx_file <- merge(raw_xlsx_file,missing_replicate,by=c("Genus","Species",
                                                                  "Culture_Collect",
                                                                  "Collect_ID_Num",
                                                                  "Concentration","Replicate"),all=TRUE) 
}

raw_xlsx_file <- raw_xlsx_file[order(match(raw_xlsx_file$Concentration, concentration)),] #organize data
raw_xlsx_list <- list(raw_xlsx_file)
all_xlsx_raw <- append(all_xlsx_raw,raw_xlsx_list)
rm(raw_xlsx_list)

####Smoothed Data####

smooth_files <- list.files(raw_path, full.names = T, pattern = "Smooth_Mean.xlsx") #List files that only end in the "Der2_Mean.xlsx" file name
smooth_xlsx_file <- read.xlsx(smooth_files, colNames = TRUE) #Read xlsx files from the previous line

#Fill-in missing results
unique_concentration <- unique(smooth_xlsx_file$Concentration)
concentration_diff <- setdiff(concentration,unique_concentration)

if(identical(concentration_diff, character(0)) == FALSE){
  Genus <- unique(smooth_xlsx_file$Genus)
  Species <- unique(smooth_xlsx_file$Species)
  Culture_Collect <- unique(smooth_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(smooth_xlsx_file$Collect_ID_Num)
  
  missing_concentration <- data.frame(Genus = character(0), Species = character(0), 
                                      Culture_Collect = character(0), Collect_ID_Num = character(0),
                                      Concentration = character(0),Replicate = character(0))
  
  for(i in 1:length(concentration_diff)){
    concentration_ID <- concentration_diff[[i]]
    for(r in 1:3){
      replicate_ID <- r
      replicate_ID <- as.character(replicate_ID)
      missing_concentration[nrow(missing_concentration) + 1, ] <- c(Genus,Species,
                                                                    Culture_Collect,
                                                                    Collect_ID_Num,
                                                                    concentration_ID,replicate_ID)
    }
  }
  
  smooth_xlsx_file <- merge(smooth_xlsx_file,missing_concentration,by=c("Genus","Species",
                                                                  "Culture_Collect",
                                                                  "Collect_ID_Num",
                                                                  "Concentration","Replicate"),all=TRUE) 
}

concen_replicate <- data.frame(smooth_xlsx_file$Concentration,smooth_xlsx_file$Replicate)
colnames(concen_replicate)[1] <- 'Concentration'
colnames(concen_replicate)[2] <- 'Replicate'

concen_replicate_main <- data.frame('Concentration' = c("100%","100%","100%",
                                                        "25%","25%","25%",
                                                        "50%","50%","50%",
                                                        "75%","75%","75%"),
                                    'Replicate' = c("1","2","3",
                                                    "1","2","3",
                                                    "1","2","3",
                                                    "1","2","3"))

replicate_diff <- setdiff(concen_replicate_main,concen_replicate)

if(identical(replicate_diff, character(0)) == FALSE){
  Genus <- unique(smooth_xlsx_file$Genus)
  Species <- unique(smooth_xlsx_file$Species)
  Culture_Collect <- unique(smooth_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(smooth_xlsx_file$Collect_ID_Num)
  
  missing_replicate <- data.frame(Genus = character(0), Species = character(0), 
                                  Culture_Collect = character(0), Collect_ID_Num = character(0),
                                  Concentration = character(0),Replicate = character(0))
  
  for(i in 1:dim(replicate_diff)[1]){
    concentration_ID <- replicate_diff[i,1]
    replicate_ID <- replicate_diff[i,2]
    
    missing_replicate[nrow(missing_replicate) + 1, ] <- c(Genus,Species,
                                                          Culture_Collect,
                                                          Collect_ID_Num,
                                                          concentration_ID,replicate_ID)
  }
  
  smooth_xlsx_file <- merge(smooth_xlsx_file,missing_replicate,by=c("Genus","Species",
                                                              "Culture_Collect",
                                                              "Collect_ID_Num",
                                                              "Concentration","Replicate"),all=TRUE) 
}

smooth_xlsx_file <- smooth_xlsx_file[order(match(smooth_xlsx_file$Concentration, concentration)),] #organize data
smooth_xlsx_list <- list(smooth_xlsx_file)
all_xlsx_smooth <- append(all_xlsx_smooth,smooth_xlsx_list)
rm(smooth_xlsx_list)

####Normalized Data####

norm_files <- list.files(file_path, full.names = T, pattern = "Norm_Mean.xlsx") #List files that only end in the "Der2_Mean.xlsx" file name
norm_xlsx_file <- read.xlsx(norm_files, colNames = TRUE) #Read xlsx files from the previous line

#Fill-in missing results
unique_concentration <- unique(norm_xlsx_file$Concentration)
concentration_diff <- setdiff(concentration,unique_concentration)

if(identical(concentration_diff, character(0)) == FALSE){
  Genus <- unique(norm_xlsx_file$Genus)
  Species <- unique(norm_xlsx_file$Species)
  Culture_Collect <- unique(norm_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(norm_xlsx_file$Collect_ID_Num)
  
  missing_concentration <- data.frame(Genus = character(0), Species = character(0), 
                                      Culture_Collect = character(0), Collect_ID_Num = character(0),
                                      Concentration = character(0),Replicate = character(0))
  
  for(i in 1:length(concentration_diff)){
    concentration_ID <- concentration_diff[[i]]
    for(r in 1:3){
      replicate_ID <- r
      replicate_ID <- as.character(replicate_ID)
      missing_concentration[nrow(missing_concentration) + 1, ] <- c(Genus,Species,
                                                                    Culture_Collect,
                                                                    Collect_ID_Num,
                                                                    concentration_ID,replicate_ID)
    }
  }
  
  norm_xlsx_file <- merge(norm_xlsx_file,missing_concentration,by=c("Genus","Species",
                                                                  "Culture_Collect",
                                                                  "Collect_ID_Num",
                                                                  "Concentration","Replicate"),all=TRUE) 
}

concen_replicate <- data.frame(norm_xlsx_file$Concentration,norm_xlsx_file$Replicate)
colnames(concen_replicate)[1] <- 'Concentration'
colnames(concen_replicate)[2] <- 'Replicate'

concen_replicate_main <- data.frame('Concentration' = c("100%","100%","100%",
                                                        "25%","25%","25%",
                                                        "50%","50%","50%",
                                                        "75%","75%","75%"),
                                    'Replicate' = c("1","2","3",
                                                    "1","2","3",
                                                    "1","2","3",
                                                    "1","2","3"))

replicate_diff <- setdiff(concen_replicate_main,concen_replicate)

if(identical(replicate_diff, character(0)) == FALSE){
  Genus <- unique(norm_xlsx_file$Genus)
  Species <- unique(norm_xlsx_file$Species)
  Culture_Collect <- unique(norm_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(norm_xlsx_file$Collect_ID_Num)
  
  missing_replicate <- data.frame(Genus = character(0), Species = character(0), 
                                  Culture_Collect = character(0), Collect_ID_Num = character(0),
                                  Concentration = character(0),Replicate = character(0))
  
  for(i in 1:dim(replicate_diff)[1]){
    concentration_ID <- replicate_diff[i,1]
    replicate_ID <- replicate_diff[i,2]
    
    missing_replicate[nrow(missing_replicate) + 1, ] <- c(Genus,Species,
                                                          Culture_Collect,
                                                          Collect_ID_Num,
                                                          concentration_ID,replicate_ID)
  }
  
  norm_xlsx_file <- merge(norm_xlsx_file,missing_replicate,by=c("Genus","Species",
                                                              "Culture_Collect",
                                                              "Collect_ID_Num",
                                                              "Concentration","Replicate"),all=TRUE) 
}

norm_xlsx_file <- norm_xlsx_file[order(match(norm_xlsx_file$Concentration, concentration)),] #organize data
norm_xlsx_list <- list(norm_xlsx_file)
all_xlsx_norm <- append(all_xlsx_norm,norm_xlsx_list)
rm(norm_xlsx_list)

####1st Derivative Data####

der1_files <- list.files(file_path, full.names = T, pattern = "Der1_Mean.xlsx") #List files that only end in the "Der2_Mean.xlsx" file name
der1_xlsx_file <- read.xlsx(der1_files, colNames = TRUE) #Read xlsx files from the previous line

#Fill-in missing results
unique_concentration <- unique(der1_xlsx_file$Concentration)
concentration_diff <- setdiff(concentration,unique_concentration)

if(identical(concentration_diff, character(0)) == FALSE){
  Genus <- unique(der1_xlsx_file$Genus)
  Species <- unique(der1_xlsx_file$Species)
  Culture_Collect <- unique(der1_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(der1_xlsx_file$Collect_ID_Num)
  
  missing_concentration <- data.frame(Genus = character(0), Species = character(0), 
                                      Culture_Collect = character(0), Collect_ID_Num = character(0),
                                      Concentration = character(0),Replicate = character(0))
  
  for(i in 1:length(concentration_diff)){
    concentration_ID <- concentration_diff[[i]]
    for(r in 1:3){
      replicate_ID <- r
      replicate_ID <- as.character(replicate_ID)
      missing_concentration[nrow(missing_concentration) + 1, ] <- c(Genus,Species,
                                                                    Culture_Collect,
                                                                    Collect_ID_Num,
                                                                    concentration_ID,replicate_ID)
    }
  }
  
  der1_xlsx_file <- merge(der1_xlsx_file,missing_concentration,by=c("Genus","Species",
                                                                  "Culture_Collect",
                                                                  "Collect_ID_Num",
                                                                  "Concentration","Replicate"),all=TRUE) 
}

concen_replicate <- data.frame(der1_xlsx_file$Concentration,der1_xlsx_file$Replicate)
colnames(concen_replicate)[1] <- 'Concentration'
colnames(concen_replicate)[2] <- 'Replicate'

concen_replicate_main <- data.frame('Concentration' = c("100%","100%","100%",
                                                        "25%","25%","25%",
                                                        "50%","50%","50%",
                                                        "75%","75%","75%"),
                                    'Replicate' = c("1","2","3",
                                                    "1","2","3",
                                                    "1","2","3",
                                                    "1","2","3"))

replicate_diff <- setdiff(concen_replicate_main,concen_replicate)

if(identical(replicate_diff, character(0)) == FALSE){
  Genus <- unique(der1_xlsx_file$Genus)
  Species <- unique(der1_xlsx_file$Species)
  Culture_Collect <- unique(der1_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(der1_xlsx_file$Collect_ID_Num)
  
  missing_replicate <- data.frame(Genus = character(0), Species = character(0), 
                                  Culture_Collect = character(0), Collect_ID_Num = character(0),
                                  Concentration = character(0),Replicate = character(0))
  
  for(i in 1:dim(replicate_diff)[1]){
    concentration_ID <- replicate_diff[i,1]
    replicate_ID <- replicate_diff[i,2]
    
    missing_replicate[nrow(missing_replicate) + 1, ] <- c(Genus,Species,
                                                          Culture_Collect,
                                                          Collect_ID_Num,
                                                          concentration_ID,replicate_ID)
  }
  
  der1_xlsx_file <- merge(der1_xlsx_file,missing_replicate,by=c("Genus","Species",
                                                              "Culture_Collect",
                                                              "Collect_ID_Num",
                                                              "Concentration","Replicate"),all=TRUE) 
}

der1_xlsx_file <- der1_xlsx_file[order(match(der1_xlsx_file$Concentration, concentration)),] #organize data
der1_xlsx_list <- list(der1_xlsx_file)
all_xlsx_der1 <- append(all_xlsx_der1,der1_xlsx_list)
rm(der1_xlsx_list)

####2nd Derivative Data####

der2_files <- list.files(file_path, full.names = T, pattern = "Der2_Mean.xlsx") #List files that only end in the "Der2_Mean.xlsx" file name
der2_xlsx_file <- read.xlsx(der2_files, colNames = TRUE) #Read xlsx files from the previous line

#Fill-in missing results
unique_concentration <- unique(der2_xlsx_file$Concentration)
concentration_diff <- setdiff(concentration,unique_concentration)

if(identical(concentration_diff, character(0)) == FALSE){
  Genus <- unique(der2_xlsx_file$Genus)
  Species <- unique(der2_xlsx_file$Species)
  Culture_Collect <- unique(der2_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(der2_xlsx_file$Collect_ID_Num)
  
  missing_concentration <- data.frame(Genus = character(0), Species = character(0), 
                                      Culture_Collect = character(0), Collect_ID_Num = character(0),
                                      Concentration = character(0),Replicate = character(0))
  
  for(i in 1:length(concentration_diff)){
    concentration_ID <- concentration_diff[[i]]
    for(r in 1:3){
      replicate_ID <- r
      replicate_ID <- as.character(replicate_ID)
      missing_concentration[nrow(missing_concentration) + 1, ] <- c(Genus,Species,
                                                                    Culture_Collect,
                                                                    Collect_ID_Num,
                                                                    concentration_ID,replicate_ID)
    }
  }
  
  der2_xlsx_file <- merge(der2_xlsx_file,missing_concentration,by=c("Genus","Species",
                                                                  "Culture_Collect",
                                                                  "Collect_ID_Num",
                                                                  "Concentration","Replicate"),all=TRUE) 
}

concen_replicate <- data.frame(der2_xlsx_file$Concentration,der2_xlsx_file$Replicate)
colnames(concen_replicate)[1] <- 'Concentration'
colnames(concen_replicate)[2] <- 'Replicate'

concen_replicate_main <- data.frame('Concentration' = c("100%","100%","100%",
                                                        "25%","25%","25%",
                                                        "50%","50%","50%",
                                                        "75%","75%","75%"),
                                    'Replicate' = c("1","2","3",
                                                    "1","2","3",
                                                    "1","2","3",
                                                    "1","2","3"))

replicate_diff <- setdiff(concen_replicate_main,concen_replicate)

if(identical(replicate_diff, character(0)) == FALSE){
  Genus <- unique(der2_xlsx_file$Genus)
  Species <- unique(der2_xlsx_file$Species)
  Culture_Collect <- unique(der2_xlsx_file$Culture_Collect)
  Collect_ID_Num <- unique(der2_xlsx_file$Collect_ID_Num)
  
  missing_replicate <- data.frame(Genus = character(0), Species = character(0), 
                                  Culture_Collect = character(0), Collect_ID_Num = character(0),
                                  Concentration = character(0),Replicate = character(0))
  
  for(i in 1:dim(replicate_diff)[1]){
    concentration_ID <- replicate_diff[i,1]
    replicate_ID <- replicate_diff[i,2]
    
    missing_replicate[nrow(missing_replicate) + 1, ] <- c(Genus,Species,
                                                          Culture_Collect,
                                                          Collect_ID_Num,
                                                          concentration_ID,replicate_ID)
  }
  
  der2_xlsx_file <- merge(der2_xlsx_file,missing_replicate,by=c("Genus","Species",
                                                              "Culture_Collect",
                                                              "Collect_ID_Num",
                                                              "Concentration","Replicate"),all=TRUE) 
}

der2_xlsx_file <- der2_xlsx_file[order(match(der2_xlsx_file$Concentration, concentration)),] #organize data
der2_xlsx_list <- list(der2_xlsx_file)
all_xlsx_der2 <- append(all_xlsx_der2,der2_xlsx_list)
rm(der2_xlsx_list)

#______________________________________________________________________________#
rm(list = setdiff(ls(),c("all_xlsx_raw","all_xlsx_smooth","all_xlsx_norm","all_xlsx_der1","all_xlsx_der2")))
#______________________________________________________________________________#

####Combine Data####

raw_data <- do.call("rbind",all_xlsx_raw)
smooth_data <- do.call("rbind",all_xlsx_smooth)
norm_data <- do.call("rbind",all_xlsx_norm)
der1_data <- do.call("rbind",all_xlsx_der1)
der2_data <- do.call("rbind",all_xlsx_der2)

####Save Data####

xlsx_save <- paste0('file_path/Hyperspec/Data_Review/Compiled_Data/ALL_GENERA/')

xlsx_raw <- ('Raw_Data_Compiled.xlsx')
xlsx_smooth <- ('Raw_Smooth_Compiled.xlsx')
xlsx_norm <- ('Raw_Norm_Compiled.xlsx')
xlsx_der1 <- ('Raw_Der1_Compiled.xlsx')
xlsx_der2 <- ('Raw_Der2_Compiled.xlsx')

write.xlsx(raw_data, file=paste0(xlsx_save,xlsx_raw))
write.xlsx(smooth_data, file=paste0(xlsx_save,xlsx_smooth))
write.xlsx(norm_data, file=paste0(xlsx_save,xlsx_norm))
write.xlsx(der1_data, file=paste0(xlsx_save,xlsx_der1))
write.xlsx(der2_data, file=paste0(xlsx_save,xlsx_der2))

#______________________________________________________________________________#
