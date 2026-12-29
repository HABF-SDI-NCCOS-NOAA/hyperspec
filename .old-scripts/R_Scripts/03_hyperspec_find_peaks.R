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
library(grid)
library(colourvision)

#_________________________________________________________________________________________________________________#
####01 - Initial Data Upload####

species <- ('Synechocystis')
genus_path <- ('Synechocystis/Synechocystis_sp_PCC6803')
#File name assignment of the save file for each species - change only the Genus/Culture ID (i.e., Anabaena_UTEX1444_avgs.xlsx, Oscillatoria_UTEX390_avgs.xlsx)
xlsx_file_av <- ('Synechocystis_PCC6803.xlsx')
#**ITEMS TO CHANGE**

#Save file path for calculated averages of the 2nd derivative
xlsx_save_species <- paste0('file_path/Hyperspec/Data_Review/Compiled_Data/',species)
#Create new folder - 2nd_Deriv_Avgs
Index <- paste0("2nd_Deriv_Avgs")
xlsx_save_species <- file.path(xlsx_save_species,Index,"/")
if(!dir.exists(xlsx_save_species)){
  dir.create(xlsx_save_species)
}

##Set working directory/file paths for locations of XLSX files
setwd(paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/smooth_norm"))
file_path <- paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/smooth_norm")
#Smoothed-normalized XLSX file path - only change genus and species part of file path

#Upload 2nd derivative file
files <- list.files(file_path, full.names = T, pattern = "Der2_Mean.xlsx") #List files that only end in the "Der2_Mean.xlsx" file name
xlsx_file <- read.xlsx(files, colNames = TRUE) #Read xlsx files from the previous line
xlsx_file <- dplyr::select(xlsx_file, -c(7:14,144:246)) #Remove wavelengths outside 400nm to 750nm

file_ID <- data.frame(file.ID = character(0)) #Create new empty data frame

for(i in 1:dim(xlsx_file)[1]){ #Create file ID's for all species/concentrations/replicates
  xlsx_row <- xlsx_file[i,]
  file.ID=(paste(xlsx_row$Genus,xlsx_row$Species,xlsx_row$Culture_Collect,xlsx_row$Collect_ID_Num,xlsx_row$Concentration,xlsx_row$Replicate,sep="_"))
  file_ID[nrow(file_ID) + 1, ] <- c(file.ID)
  rm(xlsx_row)
}

xlsx_file <- cbind(file_ID,xlsx_file) #Bind the file ID data frame with the xlsx file containing data
xlsx_file <- dplyr::select(xlsx_file, -c(2:7)) #Remove the columns containing individual data on species, concentrations, and replicates

#Transform dataframe using the pivot_longer function - column names go into a new column and associated data transfer with it
xlsx_file_long <- xlsx_file %>% 
  pivot_longer(!file.ID,names_to="wavelength",values_to="Deriv_2nd")
rm(xlsx_file) #Remove old data frame

xlsx_file_long$wavelength <- as.numeric(xlsx_file_long$wavelength) #Transform wavelength column to numeric

xlsx_group <- xlsx_file_long %>% group_by(file.ID) #Group by file.ID

#Visualize the data
ggplot(xlsx_group, aes(x=wavelength, y=Deriv_2nd, color = file.ID, group = file.ID)) + 
  geom_line()

#______________________________________________________________________________#
#Subset by replicate

rep_unique <- unique(xlsx_group$file.ID) #Create and visualize the unique file ID's within the data
rep_unique

pattern_ID <- c("25",
                "50",
                "75",
                "100%") #The previous variable (line 63) helps distinguish what pattern IDs need to be listed here 
#**YOU WILL NEED TO CHANGE THESE BY SPECIES**

avg_data <- list() #Create empty list
for(u in 1:length(pattern_ID)){ 
  subset_ID <- xlsx_group %>% dplyr::filter(str_detect(file.ID,pattern =  pattern_ID[[u]])) #Subset data from xlsx_group based on a particular file ID
  rep_num <- unique(subset_ID$file.ID) #Create variable of unique replicate numbers
  #Transform dataset using the pivor_wider function:
  #File.ID names become columns and their associated 2nd derivative data are placed in those columns
  subset_ID <- subset_ID %>% 
    group_by(file.ID) %>% 
    pivot_wider(
      id_cols = wavelength,
      names_from = file.ID,
      values_from = Deriv_2nd
    ) 
  deriv_av <- data.frame(average=numeric(0)) #Create empty dataframe
  for(y in 1:dim(subset_ID)[1]){ #Calculate the mean 2nd derivative value and store in the data frame from the previous line
    deriv_avg <- mean(as.numeric(subset_ID[y,2:(length(rep_num)+1)]))
    deriv_av[nrow(deriv_av) + 1, ] <- c(deriv_avg)
  }
  col_name <- paste0("deriv_avg_",pattern_ID[[u]]) #Assign a name to the 2nd derivative average column
  colnames(deriv_av)[1] <- col_name #Rename the 2nd derivative average column
  avg_list <- list(deriv_av) #Place the dataframe into a list
  avg_data <- append(avg_data,avg_list) #Place the list within a new list
  rm(avg_list) #Remove the list from line 87 to reset the for-loop
}

avg_data <- do.call("cbind",avg_data) #Bind all data from the list in line 88 into one dataframe

deriv_av_total <- data.frame(average=numeric(0)) #Create empty dataframe
for(y in 1:dim(avg_data)[1]){ #Calculate the 2nd derivative means from the dataframe in line 92
  deriv_avg <- mean(as.numeric(avg_data[y,1:length(pattern_ID)]))
  deriv_av_total[nrow(deriv_av_total) + 1, ] <- c(deriv_avg)
}

avg_data <- cbind(avg_data,deriv_av_total) #Combine the data calculated from the for-loop in line 95 with the dataframe from line 92
avg_data <- cbind(subset_ID$wavelength,avg_data) #Combine the wavelengths from a previous dataset to the new dataframe from the previous line
colnames(avg_data)[1] <- 'wavelength' #Rename the first column in the dataframe

xlsx_save <- ('file_path/Hyperspec/Data_Review/Compiled_Data/ALL_GENERA/1st_Deriv_Avgs/') #Data save path for 2nd derivative averages

write.xlsx(avg_data, file=paste0(xlsx_save,xlsx_file_av)) #This data is saved to an ALL GENERA folder
write.xlsx(avg_data, file=paste0(xlsx_save_species,xlsx_file_av)) #This data is saved to the particular species-based folder

rm(list = ls()) #Remove all data from local environment
gc() #Reset R memory

#______________________________________________________________________________#
####02 - Generate main average database for all species####

all_genera <- ('file_path/Hyperspec/Data_Review/Compiled_Data/ALL_GENERA/2nd_Deriv_Avgs') #File path containing 2nd derivative averages of all species

files <- list.files(all_genera,full.name=TRUE) #List files from file path in line 115
genera_data <- list() #Create empty list
for(i in 1:length(files)){ #Read files into empty list from line 117
  filename <- paste(files[i],sep="")
  xlsx_file <- assign(filename,read.xlsx(files[i], colNames = TRUE))
  genera_list <- list(xlsx_file)
  genera_data <- append(genera_data,genera_list)
  rm(genera_list)
}

rm(list = setdiff(ls(),c("genera_data","all_genera"))) #Remove all variables from local environment except 'genera_data' and 'all_genera'

file.names <- list.files(all_genera) #Create variable containing file names
average_genera <- list() #Create empty list
for(f in 1:length(genera_data)){ #This for-loop takes each 2nd derivative average file and places in into a list from line 130
  genera_subset <- genera_data[[f]]
  average_subset <- as.data.frame(genera_subset$average)
  col_name <- file.names[f]
  col_name <- paste0(sub("_avgs.xlsx", replacement = "", x=col_name))
  colnames(average_subset)[1] <- col_name
  average_subset <- cbind(genera_subset$wavelength,average_subset)
  colnames(average_subset)[1] <- 'wavelength'
  average_subset <- average_subset %>% 
    group_by(wavelength) %>% 
    pivot_wider(
      names_from = wavelength,
      values_from = c(col_name)
    )
  average_subset <- cbind(col_name,average_subset)
  colnames(average_subset)[1] <- 'file.ID'
  average_list <- list(average_subset)
  average_genera <- append(average_genera,average_list)
  rm(average_list)
}

average_genera_main <- do.call("rbind",average_genera) #Combine all data within the list into a new data frame

xlsx_save <- ('file_path/Hyperspec/Data_Review/Compiled_Data/ALL_GENERA/') #Save file path for the data frame from line 152
xlsx_file_av <- ('hyperspec_genera_2nd_avgs.xlsx') #File name for the data frame from line 152

write.xlsx(average_genera_main, file=paste0(xlsx_save,xlsx_file_av)) #Write the data frame to the save file path (line 154)

rm(list = ls()) #Remove all data from local environment
gc() #Reset local memory

#______________________________________________________________________________#
####03 - Determine peaks between replicates and from averages####

species <- ('Synechocystis') #**CHANGE ITEMS HERE**

file_path <- paste0("file_path/Hyperspec/Data_Review/Compiled_Data/",species,"/2nd_Deriv_Avgs") #File path of 2nd derivative averages for each species under a particular
#genus - MUST CHANGE GENUS FOLDER NAME

#Upload 2nd derivative file
files <- list.files(file_path, full.names = T)
file_names <- list.files(file_path, full.names = F)

avg_data_list <- list() #Create empty list
for(n in 1:(length(files))){ #Reads all XLSX files from the file path (line 165) and creates a new list containing the files
  xlsx_file <- read.xlsx(files[n], colNames = TRUE)
  file_name <- file_names[[n]]
  xlsx_file <- merge(file_name,xlsx_file)
  colnames(xlsx_file)[1] <- 'file.name'
  avg_list <- list(xlsx_file)
  avg_data_list <- append(avg_data_list, avg_list)
  rm(avg_list)
}

ID_peaks_rep <- list() #Create empty list
ID_peaks_data <- list() #Create empty list

#This for-loop is where the peaks within the spectra are determined
#IMPORTANT NOTE: Users MUST change the 'minpeakdistance' and 'npeaks' variables for each species from the findpeaks function in lines 199/200 and 254/255 
#(positive/negative, respectively) - see ScriptFiles_README.txt
for(y in 1:length(avg_data_list)){
  ID_peaks_rep1 <- list() #Create empty list
  subset_ID <- avg_data_list[[y]] #Subset data from list (for-loop line 173)
  
  #**This for-loop determines the peaks for each replicate**
  for(j in 3:(dim(subset_ID)[2]-1)){
    subset_pos <- subset_ID #Assign subset_ID dataframe to new dataframe name 'subset_pos'
    subset_pos_column <- subset_pos[,j] #Select column from dataframe from previous line
    subset_pos_column[subset_pos_column < 0] <- 0 #All data less than zero is transformed to zero
    subset_neg <- subset_ID #Assign subset_ID dataframe to new dataframe name 'subset_neg'
    subset_neg_column <- subset_pos[,j] #Select column from dataframe from previous line
    subset_neg_column[subset_neg_column > 0] <- 0 #All data greater than zero is transformed to zero
    subset_neg_column <- abs(subset_neg_column) #Numeric data from dataset is transformed to a positive number using absolute value
    
    #THIS IS THE IMPORANT PART - CHANGE 'minpeakdistance' AND 'npeaks' DATA HERE FOR BOTH POSTITIVE AND NEGATIVE PEAKS
    peaks_pos <- pracma::findpeaks(subset_pos_column,peakpat="[+]{1,}[0]*[-]{1,}", minpeakdistance=8, npeaks=8, minpeakheight=0.00005, threshold=0.00001)
    peaks_neg <- pracma::findpeaks(subset_neg_column,peakpat="[+]{1,}[0]*[-]{1,}", minpeakdistance=6, npeaks=10, minpeakheight=0.00005, threshold=0.00001)
    
    #Positive peaks
    ID_peaks_pos <- data.frame(file.ID = character(0),Deriv_2nd = numeric(0), first_wave = numeric(0), peak_wave = numeric(0), end_wave = numeric(0)) #Create empty dataframe
    for(h in 1:dim(peaks_pos)[1]){ #This for-loop finds the first wave, ending wave, and peak waves for each row within the dataset from line 204 and adds the data to the dataframe
                                   #from line 208
      row_num_data <- peaks_pos[h,]
      peak_wave <- subset_pos[c(row_num_data[2]),]
      peak_wave <- as.numeric(peak_wave[,2])
      first_wave <- subset_pos[c(row_num_data[3]),]
      first_wave <- as.numeric(first_wave[,2])
      end_wave <- subset_pos[c(row_num_data[4]),]
      end_wave <- as.numeric(end_wave[,2])
      deriv_value <- as.numeric(row_num_data[1])
      file.ID <- unique(subset_ID$file.name)
      rep_name <- colnames(subset_ID)[j]
      file.ID <- paste0(file.ID,"__",rep_name)
      ID_peaks_pos[nrow(ID_peaks_pos) + 1, ] <- c(file.ID, deriv_value, first_wave, peak_wave, end_wave)
    }
    ID_peaks_pos <- ID_peaks_pos[order(ID_peaks_pos$peak_wave,decreasing=FALSE),] #Reorder the dataframe based on peak wave
    ID_peaks_pos$Deriv_2nd <- as.numeric(ID_peaks_pos$Deriv_2nd) #Convert the 2nd derivative numbers to numeric
    
    #Negative peaks
    ID_peaks_neg <- data.frame(file.ID = character(0),Deriv_2nd = numeric(0), first_wave = numeric(0), peak_wave = numeric(0), end_wave = numeric(0)) #Create empty dataframe
    for(h in 1:dim(peaks_neg)[1]){ #This for-loop finds the first wave, ending wave, and peak waves for each row within the dataset from line 205 and adds the data to the dataframe
                                   #from line 228
      row_num_data <- peaks_neg[h,]
      peak_wave <- subset_neg[c(row_num_data[2]),]
      peak_wave <- as.numeric(peak_wave[,2])
      first_wave <- subset_neg[c(row_num_data[3]),]
      first_wave <- as.numeric(first_wave[,2])
      end_wave <- subset_neg[c(row_num_data[4]),]
      end_wave <- as.numeric(end_wave[,2])
      deriv_value <- as.numeric(row_num_data[1])
      file.ID <- unique(subset_ID$file.name)
      rep_name <- colnames(subset_ID)[j]
      file.ID <- paste0(file.ID,"__",rep_name)
      ID_peaks_neg[nrow(ID_peaks_neg) + 1, ] <- c(file.ID, deriv_value, first_wave, peak_wave, end_wave)
    }
    ID_peaks_neg <- ID_peaks_neg[order(ID_peaks_neg$peak_wave,decreasing=FALSE),] #Reorder the dataframe based on peak wave
    ID_peaks_neg <- na.omit(ID_peaks_neg) #Remove any NA values from dataframe
    ID_peaks_neg$Deriv_2nd <- as.numeric(ID_peaks_neg$Deriv_2nd) * -1 #Transform back to negative numbers and convert the 2nd derivative numbers to numeric
    
    ID_peaks <- rbind(ID_peaks_pos,ID_peaks_neg) #Combine both the positive and negative 
    ID_peaks$peak_wave <- as.numeric(ID_peaks$peak_wave) #Convert to numeric
    ID_peaks$first_wave <- as.numeric(ID_peaks$first_wave) #Convert to numeric
    ID_peaks$end_wave <- as.numeric(ID_peaks$end_wave) #Convert to numeric
    ID_peaks <- ID_peaks[order(ID_peaks$peak_wave,decreasing=FALSE),] #Reorder data based on peak wave
    rownames(ID_peaks) <- NULL #Remove rownames from the ID_peaks dataframe
    ID_peak_list1 <- list(ID_peaks) #Place dataframe into a list
    ID_peaks_rep1 <- append(ID_peaks_rep1,ID_peak_list1) #Place list from line 254 into a new list
    rm(ID_peak_list1) #Remove list from line 254 to reset the for-loop
  }
  
  #**This part of the for-loop determines the peaks for the average of the genus/species**
  ID_peak_list <- list(ID_peaks_rep1) #Place list from line 255 into a new list
  ID_peaks_rep <- append(ID_peaks_rep,ID_peak_list) #Place list from line 257 into a new list
  rm(ID_peak_list) #Remove list from line 257 to reset the for-loop
  subset_pos <- subset_ID #Assign subset_ID dataframe to new dataframe name 'subset_pos'
  subset_pos$average[subset_pos$average < 0] <- 0 #All data less than zero is transformed to zero
  subset_neg <- subset_ID #Assign subset_ID dataframe to new dataframe name 'subset_neg'
  subset_neg$average[subset_neg$average > 0] <- 0 #All data greater than zero is transformed to zero
  subset_neg$average <- abs(subset_neg$average) #Numeric data from dataset is transformed to a positive number using absolute value
  
  #THIS IS THE IMPORANT PART - CHANGE 'minpeakdistance' AND 'npeaks' DATA HERE FOR BOTH POSTITIVE AND NEGATIVE PEAKS
  peaks_pos <- pracma::findpeaks(subset_pos$average,peakpat="[+]{1,}[0]*[-]{1,}", minpeakdistance=8, npeaks=8, minpeakheight=0.00005, threshold=0.00001)
  peaks_neg <- pracma::findpeaks(subset_neg$average,peakpat="[+]{1,}[0]*[-]{1,}", minpeakdistance=6, npeaks=10, minpeakheight=0.00005, threshold=0.00001)
  
  #Positive peaks
  ID_peaks_pos <- data.frame(file.ID = character(0),Deriv_2nd = numeric(0), first_wave = numeric(0), peak_wave = numeric(0), end_wave = numeric(0)) #Create empty dataframe
  for(h in 1:dim(peaks_pos)[1]){ #This for-loop finds the first wave, ending wave, and peak waves for each row within the dataset from line 270 and adds the data to the dataframe
                                 #from line 274
    row_num_data <- peaks_pos[h,]
    peak_wave <- subset_pos[c(row_num_data[2]),]
    peak_wave <- as.numeric(peak_wave[,2])
    first_wave <- subset_pos[c(row_num_data[3]),]
    first_wave <- as.numeric(first_wave[,2])
    end_wave <- subset_pos[c(row_num_data[4]),]
    end_wave <- as.numeric(end_wave[,2])
    deriv_value <- as.numeric(row_num_data[1])
    file.ID <- unique(subset_ID$file.name)
    ID_peaks_pos[nrow(ID_peaks_pos) + 1, ] <- c(file.ID, deriv_value, first_wave, peak_wave, end_wave)
  }
  ID_peaks_pos <- ID_peaks_pos[order(ID_peaks_pos$peak_wave,decreasing=FALSE),] #Reorder the dataframe based on peak wave
  ID_peaks_pos$Deriv_2nd <- as.numeric(ID_peaks_pos$Deriv_2nd) #Convert the 2nd derivative numbers to numeric
  
  #Negative peaks
  ID_peaks_neg <- data.frame(file.ID = character(0),Deriv_2nd = numeric(0), first_wave = numeric(0), peak_wave = numeric(0), end_wave = numeric(0)) #Create empty dataframe
  for(h in 1:dim(peaks_neg)[1]){#This for-loop finds the first wave, ending wave, and peak waves for each row within the dataset from line 205 and adds the data to the dataframe
                                #from line 228
    row_num_data <- peaks_neg[h,]
    peak_wave <- subset_neg[c(row_num_data[2]),]
    peak_wave <- as.numeric(peak_wave[,2])
    first_wave <- subset_neg[c(row_num_data[3]),]
    first_wave <- as.numeric(first_wave[,2])
    end_wave <- subset_neg[c(row_num_data[4]),]
    end_wave <- as.numeric(end_wave[,2])
    deriv_value <- as.numeric(row_num_data[1])
    file.ID <- unique(subset_ID$file.name)
    ID_peaks_neg[nrow(ID_peaks_neg) + 1, ] <- c(file.ID, deriv_value, first_wave, peak_wave, end_wave)
  }
  ID_peaks_neg <- ID_peaks_neg[order(ID_peaks_neg$peak_wave,decreasing=FALSE),] #Reorder the dataframe based on peak wave
  ID_peaks_neg <- na.omit(ID_peaks_neg)  #Remove any NA values from dataframe
  ID_peaks_neg$Deriv_2nd <- as.numeric(ID_peaks_neg$Deriv_2nd) * -1 #Transform back to negative numbers and convert the 2nd derivative numbers to numeric
  
  ID_peaks <- rbind(ID_peaks_pos,ID_peaks_neg) #Combine both the positive and negative 
  ID_peaks$peak_wave <- as.numeric(ID_peaks$peak_wave) #Convert to numeric
  ID_peaks$first_wave <- as.numeric(ID_peaks$first_wave) #Convert to numeric
  ID_peaks$end_wave <- as.numeric(ID_peaks$end_wave) #Convert to numeric
  ID_peaks <- ID_peaks[order(ID_peaks$peak_wave,decreasing=FALSE),] #Reorder the dataframe based on peak wave
  rownames(ID_peaks) <- NULL #Remove rownames from the ID_peaks dataframe
  ID_peak_list <- list(ID_peaks) #Place dataframe into a list
  ID_peaks_data <- append(ID_peaks_data,ID_peak_list) #Place list from line 316 into a new list
  rm(ID_peak_list) #Remove list from line 316 to reset the for-loop
}

ID_peaks_average <- do.call('rbind',ID_peaks_data) #Combine all data stored in the 'ID_peaks_data' list

ID_peaks_rep1 <- list() #Create empty list
for(h in 1:length(ID_peaks_rep)){ #This for-loop combines all replicate data from each species into a new list
  test <- ID_peaks_rep[[h]]
  test_total <- do.call('rbind',test)
  test_list <- list(test_total)
  ID_peaks_rep1 <- append(ID_peaks_rep1,test_list)
  rm(test_list)
}

ID_peaks_rep2 <- do.call('rbind',ID_peaks_rep1) #Combine all data stored in the 'ID_peaks_rep1' list

xlsx_save <- paste0('file_path/Hyperspec/Data_Review/Compiled_Data/',species,'/') #File save path
xlsx_file_av <- paste0(species,'_peaks_avg.xlsx') #XLSX file name for average peak metric data
xlsx_file_rep <- paste0(species,'_peaks_rep.xlsx') #XLSX file name for peak metric data for each replicate

write.xlsx(ID_peaks_average, file=paste0(xlsx_save,xlsx_file_av)) #Save average peak metric data to XLSX file
write.xlsx(ID_peaks_rep2, file=paste0(xlsx_save,xlsx_file_rep)) #Save replicate peak metric data to XLSX file

rm(list = setdiff(ls(),c('ID_peaks_plot','ID_peaks_rep','ID_peaks_data','avg_data_list','ID_peaks_rep1'))) #Remove all data from local environment except the following
gc() #Reset local memory

#______________________________________________________________________________#
####04 - Determine half-max width area from peak data####

#**CHANGE ITEMS HERE**
genus_path <- ('Synechocystis/Synechocystis_sp_PCC6803')
species <- ('Synechocystis')

#Set file paths for locations of XLSX files
setwd("file_path/Hyperspec") #Set working directory
file_path <- paste0("file_path/Hyperspec/Data_Review/Compiled_Data/",species) #File path where the new folder will be created and data will be stored

data_path <- paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/smooth_norm") #File path where the smoothed-normalized data is located

#Upload 2nd derivative files
section_files <- list.files(file_path, full.names = T)
data_file_names <- list.files(data_path, full.names = F)
data_files <- list.files(data_path, full.names = T)

my_excel <- section_files[grepl("(?i)peaks_rep.xlsx", section_files)] #Upload the replicate peaks metric data from the 'file_path' location
section_file <- read.xlsx(my_excel, colNames = TRUE) #Read the XSLX file

new_filename <- data_file_names[grepl("(?i)_Der2_Mean.xlsx", data_file_names)] #Gather the file name with the partial 'Der2_Mean.xlsx' string and insert into variable
new_filename <- new_filename %>% str_replace("(?i)_Der2_Mean.xlsx", "") #Remove the latter part (i.e., '_Der2_Mean.xlsx') of the 'new_filename' character string
my_excel1 <- data_files[grepl("(?i)_Der2_Mean.xlsx", data_files)] #Upload the 2nd derivative data from the 'data_path' location
csv_file <- read.xlsx(my_excel1, colNames = TRUE) #Read the XLSX file

#This function calculates the half-max width of a dataset
fwhm <- function(x, y) {
  peak <- which.max(y)
  pre  <- seq(peak)
  post <- peak:length(x)
  half <- y[peak]/2
  xvals <- suppressWarnings(c(approx(y[pre], x[pre], xout = half)$y, 
                              approx(y[post], x[post], xout = half)$y))
  
  ss <- which(x > min(xvals) & x < max(xvals))
  data.frame(x = c(min(xvals), x[ss], max(xvals)),
             y = c(half, y[ss], half))
}

collect_id <- unique(csv_file$Collect_ID_Num) #Assign unique Collection IDs to a variable
csv_subset <- as.data.frame(section_file[grep(collect_id, section_file$file.ID), , drop=FALSE ]) #Create dataframe based on Collect_ID from 'csv_file' dataframe
concentrations <- unique(csv_file$Concentration) #Assign unique concentrations from the 'csv_file' dataframe to a variable
concentrations <- concentrations %>% str_replace("(?i)%", "") #Remove the percentage from the 'concentrations' variable
concentrations <- as.character(concentrations) #Convert 'concentrations' to a character variable

peak_data <- data.frame(ID = character(0), Concentration = character(0),first_x = numeric(0),peak_x = numeric(0),end_x = numeric(0),
                        max_value = numeric(0), region_width = numeric(0), half_max_width = numeric(0),curve_area = numeric(0)) #Create empty dataframe

for(u in 1:length(concentrations)){ #This for-loop determines the first and end wavelengths of each section, the peak wavelength, the 2nd derivative value of the peak wavelength,
                                    #the region width, the half-max width, and the area under the curve for the region
  
  concen_section <- as.data.frame(csv_subset[grep(paste0("(?i)",concentrations[1]), csv_subset$file.ID), , drop=FALSE ]) #Create dataframe based on 'concentrations' from the 
                                                                                                                         #'csv_subset' dataframe
  concen_data <- as.data.frame(csv_file[grep(concentrations[u], csv_file$Concentration), , drop=FALSE ]) #Create dataframe based on 'concentrations' from the 'csv_file' dataframe
  concen_data <- dplyr::select(concen_data, -c(7:14,144:246))
  
  for(i in 1:dim(concen_section)[1]){
    section_row <- concen_section[i,] #Subset a row from the 'concen_section' dataframe (line 396)
    section_subset <- concen_data %>% select((as.character(section_row$first_wave)):(as.character(section_row$end_wave))) #Create dataframe based on first and end wavelengths
                                                                                                                          #from the 'section_row'
    section_means <- as.data.frame(colMeans(section_subset)) #Calculate the means from the 'colMeans' function and assign to new dataframe
    colnames(section_means)[1] <- 'Values' #Rename the first column as 'Values'
    section_means <- tibble::rownames_to_column(section_means, "Wavelength") #Assign rownames to a new column and address as Wavelengths
    section_means$Wavelength <- as.numeric(section_means$Wavelength) #Convert to numeric
    ID <- new_filename #Assign to new variable
    Concentration <- concentrations[u] #Assign to new variable
    
    #Determine metrics
    first_x <- section_row$first_wave
    peak_x <- section_row$peak_wave
    end_x <- section_row$end_wave
    max_value <- section_row$Deriv_2nd
    region_width <- (end_x)-(first_x)
    
    #calculate hmw - this is split between positive and negative values
    #if/else if statements are used to determine if the section is positive/negative
    #and correctly caluclate the half-max width metric
    
    if(median(section_means$Values) > 0){
      half_max <- tryCatch(
        fwhm(section_means$Wavelength,section_means$Values), 
        error = function(e) return(NA)
      )
      if(length(half_max) > 1){
        half_max_start <- as.numeric(head(half_max$x,n=1))
        half_max_end <- as.numeric(tail(half_max$x,n=1))
        half_max_width <- (half_max_end)-(half_max_start)
        half_max_width <- as.numeric(half_max_width)
        half_max_width <- (format(round(as.numeric(half_max_width),5), scientific = FALSE))
        half_max_width <- as.numeric(half_max_width)
      } else if(is.na(half_max)==TRUE){
        half_max_width <- NA
      }
    } else if(median(section_means$Values) < 0){
      section_means$Values <- as.numeric(-1 * section_means$Values)
      half_max <- tryCatch(
        fwhm(section_means$Wavelength,section_means$Values), 
        error = function(e) return(NA)
      )
      if(length(half_max) > 1){
        half_max_start <- as.numeric(head(half_max$x,n=1))
        half_max_end <- as.numeric(tail(half_max$x,n=1))
        half_max_width <- (half_max_end)-(half_max_start)
        half_max_width <- as.numeric(half_max_width)
        half_max_width <- (format(round(as.numeric(half_max_width),5), scientific = FALSE))
        half_max_width <- as.numeric(half_max_width)
      } else if(is.na(half_max)==TRUE){
        half_max_width <- NA
      }
    }
    
    #calculate area under region curve
    region_auc <- DescTools::AUC(section_means$Wavelength,section_means$Values)
    
    #Convert to numeric and reduce decimal places
    max_value <- as.numeric(max_value)
    max_value <- (format(round(as.numeric(max_value),5), scientific = FALSE))
    max_value <- as.numeric(max_value)
    
    region_width <- as.numeric(region_width)
    region_width <- (format(round(as.numeric(region_width),3), scientific = FALSE))
    region_width <- as.numeric(region_width)
    
    region_auc <- as.numeric(region_auc)
    region_auc <- (format(round(as.numeric(region_auc),5), scientific = FALSE))
    region_auc <- as.numeric(region_auc)
    
    peak_data[nrow(peak_data) + 1, ] <- c(ID,Concentration,first_x,peak_x,end_x,max_value,region_width,half_max_width,region_auc) #Add data to the 'peak_data' dataframe
    
    #Remove variables to reset the for-loop
    try(rm(half_max_start))
    try(rm(half_max_end))
    try(rm(half_max_width))
  }
}

#Convert to numeric
peak_data$max_value <- as.numeric(peak_data$max_value)
peak_data$region_width <- as.numeric(peak_data$region_width)
peak_data$half_max_width <- as.numeric(peak_data$half_max_width)
peak_data$curve_area <- as.numeric(peak_data$curve_area)

#Create new folder called 'Peak_Data' within the 'file_path' variable (line 488)
Index <- paste0("Peak_Data")
newpath <- file.path(file_path,Index,"/")
if(!dir.exists(newpath)){
  dir.create(newpath)
}

file_path2 <- paste0("file_path/Hyperspec/Data_Review/Compiled_Data/ALL_GENERA") #File path where the new folder will be created and data will be stored
Index2 <- paste0("Peak_Data")
newpath2 <- file.path(file_path2,Index2,"/")
if(!dir.exists(newpath2)){
  dir.create(newpath2)
}

xlsx_save <- paste0(ID,"_Peak_Data.xlsx") #Create an XLSX file name based on the ID of the genus/species and combine with '_Peak_Data.xlsx'
write.xlsx(peak_data, file=paste0(newpath, xlsx_save)) #Save XLSX file
write.xlsx(peak_data, file=paste0(newpath2, xlsx_save)) #Save XLSX file


####05 - Combine all peak datasets####

#Set working directory
setwd("file_path/Hyperspec") 

#File path containing individual folders of each genus, which contain the peak data that was calculated in the previous chunk of code
file_path <- ("file_path/Hyperspec/Data_Review/Compiled_Data")

#This variable contains the name of all folders stored within the 'file_path' (line 478)
species <- c("Anabaena",
             "Anathece",
             "Aphanizomenon",
             "Microcystis",
             "Oscillatoria",
             "Pseudoanabaena",
             "Synechocystis")


peak_data_main <- list() #Create empty list
for(r in 1:length(species)){ #This for-loop takes each genus from the 'species' variable, opens its respective folder, 
                             #reads the peak data file, and stores its data into the 'peak_data_main' list (line 490)
  Index <- species[r]
  newpath <- file.path(file_path,Index,"Peak_Data//")
  peak_files <- list.files(newpath, full.names = T)
  peak_data <- list()
  for(y in 1:length(peak_files)){
    xlsx_file <- openxlsx::read.xlsx(peak_files[y],colNames = T)
    #Re-organize data
    xlsx_file$Concentration <- as.numeric(xlsx_file$Concentration)
    xlsx_file <- xlsx_file[order(xlsx_file$Concentration,decreasing=FALSE),]
    xlsx_list <- list(xlsx_file)
    peak_data <- append(peak_data,xlsx_list)
    rm(xlsx_list)
  }
  all_data <- do.call('rbind',peak_data)
  peak_list <- list(all_data)
  names(peak_list) = species[r]
  peak_data_main <- append(peak_data_main,peak_list)
  rm(peak_list)
}

all_peak_data <- do.call('rbind',peak_data_main) #Combine all data from the 'peak_data_main' list

#Save combined peak data to new XLSX file
file_path <- ("file_path/Hyperspec/Data_Review/Compiled_Data/ALL_GENERA")

xlsx_save <- paste0("/ALL_GENERA_Peak_Data.xlsx") #Assign XLSX file name
write.xlsx(all_peak_data, file=paste0(file_path, xlsx_save)) #Save XLSX file
