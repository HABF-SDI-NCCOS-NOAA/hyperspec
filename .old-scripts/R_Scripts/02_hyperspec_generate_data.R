#use the following packages and install if not already done so
#library(dplyr)
#library(tidyr)
#library(tidyverse)
#library(openxlsx)
#library(xlsx)
#library(zoo)

####File path setup####

genus_path <- ('Microcystis/Microcystis_aeruginosa_UTEX2385') #**CHANGE GENUS-SPECIES FILE PATH HERE**

#ROI XLSX file path
file_path <- paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/Extracted_ROIs_XLSX") 

#Set working directory/file paths for locations of XLSX files
setwd(file_path)

#File path for raw mean data
file_path_raw <- paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/Extracted_ROIs_Raw_Mean") 

#Save file path for averaged data
data_save <- paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/")


#Create new file folder for raw mean and smoothed data calculations
raw_file_path <- paste0("file_path/Hyperspec/Data_Review/Formatted_Data/",genus_path,"/")

Index1<-paste0("/Extracted_ROIs_Raw_Mean")
newpath1<-file.path(raw_file_path,Index1,"/")
if(!dir.exists(newpath1)){
  dir.create(newpath1)
}

Index2<-paste0("/Extracted_ROIs_Smoothed")
newpath2<-file.path(raw_file_path,Index2,"/")
if(!dir.exists(newpath2)){
  dir.create(newpath2)
}

raw_save_path <- newpath1 #set file path variable to new name
smooth_save_path <- newpath2 #set file path variable to new name


####Read ROI files####

#List files within file path
files <- list.files(file_path)
spec_data <- list()

#Read in XLSX files and store within list
for(i in 1:length(files)){
  filename <- paste(files[i],sep="")
  xlsx_file <- assign(filename,openxlsx::read.xlsx(files[i], colNames = TRUE))
  spec_list <- list(xlsx_file)
  spec_data <- append(spec_data,spec_list)
  rm(spec_list)
}

####Build Raw Mean Database####

#Create wavelength vector
Wavelengths<-c(380.4966,
               383.2131,
               385.9296,
               388.6461,
               391.3626,
               394.0791,
               396.7956,
               399.5121,
               402.2286,
               404.9451,
               407.6616,
               410.3781,
               413.0946,
               415.8111,
               418.5276,
               421.2441,
               423.9606,
               426.6771,
               429.3936,
               432.1101,
               434.8266,
               437.5431,
               440.2596,
               442.9761,
               445.6926,
               448.4091,
               451.1256,
               453.8421,
               456.5586,
               459.2751,
               461.9916,
               464.7081,
               467.4246,
               470.1411,
               472.8576,
               475.5741,
               478.2906,
               481.0071,
               483.7236,
               486.4401,
               489.1566,
               491.8731,
               494.5896,
               497.3061,
               500.0226,
               502.7391,
               505.4556,
               508.1721,
               510.8886,
               513.6051,
               516.3216,
               519.0381,
               521.7546,
               524.4711,
               527.1876,
               529.9041,
               532.6206,
               535.3371,
               538.0536,
               540.7701,
               543.4866,
               546.2031,
               548.9196,
               551.6361,
               554.3526,
               557.0691,
               559.7856,
               562.5021,
               565.2186,
               567.9351,
               570.6516,
               573.3681,
               576.0846,
               578.8011,
               581.5176,
               584.2341,
               586.9506,
               589.6671,
               592.3836,
               595.1001,
               597.8166,
               600.5331,
               603.2496,
               605.9661,
               608.6826,
               611.3991,
               614.1156,
               616.8321,
               619.5486,
               622.2651,
               624.9816,
               627.6981,
               630.4146,
               633.1311,
               635.8476,
               638.5641,
               641.2806,
               643.9971,
               646.7136,
               649.4301,
               652.1466,
               654.8631,
               657.5796,
               660.2961,
               663.0126,
               665.7291,
               668.4456,
               671.1621,
               673.8786,
               676.5951,
               679.3116,
               682.0281,
               684.7446,
               687.4611,
               690.1776,
               692.8941,
               695.6106,
               698.3271,
               701.0436,
               703.7601,
               706.4766,
               709.1931,
               711.9096,
               714.6261,
               717.3426,
               720.0591,
               722.7756,
               725.4921,
               728.2086,
               730.9251,
               733.6416,
               736.3581,
               739.0746,
               741.7911,
               744.5076,
               747.2241,
               749.9406,
               752.6571,
               755.3736,
               758.0901,
               760.8066,
               763.5231,
               766.2396,
               768.9561,
               771.6726,
               774.3891,
               777.1056,
               779.8221,
               782.5386,
               785.2551,
               787.9716,
               790.6881,
               793.4046,
               796.1211,
               798.8376,
               801.5541,
               804.2706,
               806.9871,
               809.7036,
               812.4201,
               815.1366,
               817.8531,
               820.5696,
               823.2861,
               826.0026,
               828.7191,
               831.4356,
               834.1521,
               836.8686,
               839.5851,
               842.3016,
               845.0181,
               847.7346,
               850.4511,
               853.1676,
               855.8841,
               858.6006,
               861.3171,
               864.0336,
               866.7501,
               869.4666,
               872.1831,
               874.8996,
               877.6161,
               880.3326,
               883.0491,
               885.7656,
               888.4821,
               891.1986,
               893.9151,
               896.6316,
               899.3481,
               902.0646,
               904.7811,
               907.4976,
               910.2141,
               912.9306,
               915.6471,
               918.3636,
               921.0801,
               923.7966,
               926.5131,
               929.2296,
               931.9461,
               934.6626,
               937.3791,
               940.0956,
               942.8121,
               945.5286,
               948.2451,
               950.9616,
               953.6781,
               956.3946,
               959.1111,
               961.8276,
               964.5441,
               967.2606,
               969.9771,
               972.6936,
               975.4101,
               978.1266,
               980.8431,
               983.5596,
               986.2761,
               988.9926,
               991.7091,
               994.4256,
               997.1421,
               999.8586,
               1002.5751,
               1005.2916,
               1008.0081,
               1010.7246,
               1013.4411,
               1016.1576,
               1018.8741,
               1021.5906,
               1024.3071,
               1027.0236,
               1029.7401)

#Convert wavelength vector to dataframe
Wavelengths <- as.data.frame(Wavelengths)

#Create empty lists for smoothed mean datasets
spec_data_new <- list()

#Begin for-loop construction of raw mean datasets
spec_data_raw_new <- list()
for(z in 1:length(files)){
  spec_data_file <- spec_data[[z]] #subset a dataframe based on sequential number 'z'
  spec_data_file <- cbind(spec_data_file,Wavelengths) #merge wavelength dataframe with subsetted hyperspec data frame from previous line
  filename <- paste0(sub(".xlsx", replacement = "", x=files[z])) #generate character vector containing filename
  spec_data_file <- merge(spec_data_file,filename) #merge filename into a column on the subsetted dataframe from line 312
  spec_data_file <- spec_data_file %>%
    separate(y, sep="_", into = c("Genus", "Species","Culture_Collect","Collect_ID_Num","Concentration","Replicate")) #separate the information from the filename column into five
  #new columns
  spec_data_file <- spec_data_file %>% dplyr::select(.,Basic.Stats,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI.1,
                                                     ROI.2,
                                                     ROI.3,
                                                     ROI.4,
                                                     ROI.5,
                                                     ROI.6,
                                                     ROI.7,
                                                     ROI.8,
                                                     ROI.9,
                                                     ROI.10,
                                                     ROI.11,
                                                     ROI.12,
                                                     ROI.13,
                                                     ROI.14,
                                                     ROI.15) #subset the dataframe by removing the 'mean', 'std dev', and 'error' columns to focus only on the individual ROIs
  ROI_mean <- data.frame(ROI_mean=numeric(0)) #create a blank dataframe for the smoothed data means to be stored
  for(e in 1:dim(spec_data_file)[1]){ #for each row within the new dataframe from line 318, calculate the mean and store the results within the 'ROI_mean' dataframe
    mean_smooth<-rowMeans(spec_data_file[e,9:23])
    ROI_mean[nrow(ROI_mean) + 1, ] <- c(mean_smooth)
  }
  spec_data_file <- cbind(spec_data_file,ROI_mean) #merge the smoothed mean results with the dataframe
  spec_data_file_raw_m <- spec_data_file %>% dplyr::select(.,
                                                           Basic.Stats,
                                                           Wavelengths,
                                                           Genus,
                                                           Species,
                                                           Culture_Collect,
                                                           Collect_ID_Num,
                                                           Concentration,
                                                           Replicate,
                                                           ROI.1,
                                                           ROI.2,
                                                           ROI.3,
                                                           ROI.4,
                                                           ROI.5,
                                                           ROI.6,
                                                           ROI.7,
                                                           ROI.8,
                                                           ROI.9,
                                                           ROI.10,
                                                           ROI.11,
                                                           ROI.12,
                                                           ROI.13,
                                                           ROI.14,
                                                           ROI.15,
                                                           ROI_mean)
  #create a filepath to save the smoothed data dataframe to
  mean_xlsx_save<-paste0("/",filename,"_raw.xlsx") #rename the file containing the '_smoothed' insert
  write.xlsx(spec_data_file_raw_m, file=paste0(raw_save_path, mean_xlsx_save)) #write the dataframe as a csv file to the listed filepath
  
  spec_list_raw_new <- list(spec_data_file_raw_m) #store the smoothed data dataframe into a list
  spec_data_raw_new <- append(spec_data_raw_new,spec_list_raw_new) #stack the list from the previous line into a main list that eventually stores the data from each XLSX file
  rm(spec_list_raw_new) #remove the list from line 376 as the for-loop will restart
}

spec_data_raw_mean <- list() #create a new blank list for the smoothed mean data
for(s in 1:length(files)){
  spec_data_file <- spec_data_raw_new[[s]] #subset a dataframe from the new list containing smoothed data
  spec_data_file <- spec_data_file %>% dplyr::select(.,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI_mean) #subset the dataframe into the following columns
  spec_data_file <- spec_data_file %>% 
    group_by(Wavelengths) %>% 
    pivot_wider(
      names_from = Wavelengths,
      values_from = c(ROI_mean)
    ) #reorient the dataframe storing the individual wavelengths as columns containg the smoothed data for that particular dataframe
  
  spec_list_raw_mean <- list(spec_data_file) #add the reoriented dataframe into a list
  spec_data_raw_mean <- append(spec_data_raw_mean,spec_list_raw_mean) #stack the list frrom the previous line into a main list that stores the reoriented data from all files
  rm(spec_list_raw_mean) #remove the list from line 465 as the for-loop will restart
}

spec_data_raw_mean <- do.call("rbind",spec_data_raw_mean) #merge all the reoriented files together from the list on line 466 into one dataframe
spec_data_raw_mean <- spec_data_raw_mean[order(spec_data_raw_mean$Concentration,decreasing=FALSE),] #reorder the dataframe based on concentration

#gather the metadata into a character string
data_file <- paste(spec_data_raw_mean$Genus,spec_data_raw_mean$Species,spec_data_raw_mean$Culture_Collect,spec_data_raw_mean$Collect_ID_Num,sep="_")

data_file <- data_file[1] #take the first character from the previous character string and assign it to a new vector
xlsx_save<-paste0(data_file,"_Raw_Mean.xlsx") #save the file containing the information from the 'data_file' character vector along with a '_Smooth_Mean' insert
write.xlsx(spec_data_raw_mean, file=paste0(data_save, xlsx_save)) #write the XLSX file

#______________________________________________________________________________#

####Build Smoothed Mean Database####

#Begin for-loop construction of smoothed mean datasets
for(u in 1:length(files)){
  spec_data_file <- spec_data[[u]] #subset a dataframe based on sequential number 'u'
  spec_data_file <- cbind(spec_data_file,Wavelengths) #merge wavelength dataframe with subsetted hyperspec data frame from previous line
  filename <- paste0(sub(".xlsx", replacement = "", x=files[u])) #generate character vector containing filename
  spec_data_file <- merge(spec_data_file,filename) #merge filename into a column on the subsetted dataframe from line 422
  spec_data_file <- spec_data_file %>%
    separate(y, sep="_", into = c("Genus", "Species","Culture_Collect","Collect_ID_Num","Concentration","Replicate")) #separate the information from the filename column into five
  #new columns
  spec_data_file <- spec_data_file %>% dplyr::select(.,Basic.Stats,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI.1,
                                                     ROI.2,
                                                     ROI.3,
                                                     ROI.4,
                                                     ROI.5,
                                                     ROI.6,
                                                     ROI.7,
                                                     ROI.8,
                                                     ROI.9,
                                                     ROI.10,
                                                     ROI.11,
                                                     ROI.12,
                                                     ROI.13,
                                                     ROI.14,
                                                     ROI.15) #subset the dataframe by removing the 'mean', 'std dev', and 'error' columns to focus only on the individual ROIs
  
  smooth_data <- list() #create an empty list to store the results from the smooth data calculations
  for(t in 9:dim(spec_data_file)[2]){ #select a column in sequential order from the dataframe in regards to the individual ROIs
    test <- spec_data_file[,t] #subset the column into its own vector
    wma <- data.frame(wma = NA) #create new dataframe for the smoothed data to be inputted into - start with the first entry as NA
    wma$wma <- as.numeric(wma$wma) #convert vector to numeric
    
    for(i in 2:length(test)){ #calculate the weighted rolling mean here, starting with the second entry in the subsetted vector from line 454
      test_wma <- ((test[i-1]*0.2)+(test[i]*0.6)+(test[i+1]*0.2))
      wma[nrow(wma) + 1, ] <- c(test_wma)
    }
    col_name <- names(spec_data_file[t]) #gather the column names from the dataframe
    colnames(wma) = names(spec_data_file[t]) #assign the subsetted vector, now containing the weighted rolling mean results, its former column name from the dataframe 
    #(i.e. ROI.1, ROI.2, etc.)
    smooth_list <- list(wma) #store the weighted rolling mean results as a list
    smooth_data <- append(smooth_data,smooth_list) #merge the list from the previous line into a main list
    rm(smooth_list) #remove the list from line 465 as the for-loop will restart to calculate the smoothed data for the next column in line
  }
  smooth_data_main <- do.call("cbind",smooth_data) #once the previous for-loop is done calculating, use this function to merge all columns containing the smoothed data into a new dataframe
  meta_data <- spec_data_file %>% dplyr::select(.,Basic.Stats,
                                                Wavelengths,
                                                Genus,
                                                Species,
                                                Culture_Collect,
                                                Collect_ID_Num,
                                                Concentration,
                                                Replicate) #select the metadata and store as a dataframe
  spec_data_file_new <- cbind(meta_data,smooth_data_main) #merge the metadata with the newly calculated smoothed data here
  
  ROI_mean <- data.frame(ROI_mean=numeric(0)) #create a blank dataframe for the smoothed data means to be stored
  for(e in 1:dim(spec_data_file_new)[1]){ #for each row within the new dataframe from line 478, calculate the mean and store the results within the 'ROI_mean' dataframe
    mean_smooth<-rowMeans(spec_data_file_new[e,9:23])
    ROI_mean[nrow(ROI_mean) + 1, ] <- c(mean_smooth)
  }
  
  spec_data_file_new <- cbind(spec_data_file_new,ROI_mean) #merge the smoothed mean results with the dataframe
  spec_data_file_smooth <- spec_data_file_new %>% dplyr::select(.,
                                                                Basic.Stats,
                                                                Wavelengths,
                                                                Genus,
                                                                Species,
                                                                Culture_Collect,
                                                                Collect_ID_Num,
                                                                Concentration,
                                                                Replicate,
                                                                ROI.1,
                                                                ROI.2,
                                                                ROI.3,
                                                                ROI.4,
                                                                ROI.5,
                                                                ROI.6,
                                                                ROI.7,
                                                                ROI.8,
                                                                ROI.9,
                                                                ROI.10,
                                                                ROI.11,
                                                                ROI.12,
                                                                ROI.13,
                                                                ROI.14,
                                                                ROI.15,
                                                                ROI_mean) #subset the dataframe with the following columns of data
  #create a filepath to save the smoothed data dataframe to
  mean_xlsx_save<-paste0(filename,"_smoothed.xlsx") #rename the file containing the '_smoothed' insert
  write.xlsx(spec_data_file_smooth, file=paste0(smooth_save_path, mean_xlsx_save)) #write the dataframe as a csv file to the listed filepath
  
  spec_list_new <- list(spec_data_file_new) #store the smoothed data dataframe into a list
  spec_data_new <- append(spec_data_new,spec_list_new) #stack the list from the previous line into a main list that eventually stores the data from each XLSX file
  rm(spec_list_new) #remove the list from line 516 as the for-loop will restart
}

spec_data_mean <- list() #create a new blank list for the smoothed mean data
for(s in 1:length(files)){
  spec_data_file <- spec_data_new[[s]] #subset a dataframe from the new list containing smoothed data
  spec_data_file <- spec_data_file %>% dplyr::select(.,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI_mean) #subset the dataframe into the following columns
  spec_data_file <- spec_data_file %>% 
    group_by(Wavelengths) %>% 
    pivot_wider(
      names_from = Wavelengths,
      values_from = c(ROI_mean)
    ) #reorient the dataframe storing the individual wavelengths as columns containg the smoothed data for that particular dataframe
  
  spec_list_mean <- list(spec_data_file) #add the reoriented dataframe into a list
  spec_data_mean <- append(spec_data_mean,spec_list_mean) #stack the list frrom the previous line into a main list that stores the reoriented data from all files
  rm(spec_list_mean) #remove the list from line 540 as the for-loop will restart
}

spec_data_smooth_mean <- do.call("rbind",spec_data_mean) #merge all the reoriented files together from the list on line 541 into one dataframe
spec_data_smooth_mean <- spec_data_smooth_mean[order(spec_data_smooth_mean$Concentration,decreasing=FALSE),] #reorder the dataframe based on concentration

#gather the metadata into a character string
data_file <- paste(spec_data_smooth_mean$Genus,spec_data_smooth_mean$Species,spec_data_smooth_mean$Culture_Collect,spec_data_smooth_mean$Collect_ID_Num,sep="_")

data_file <- data_file[1] #take the first character from the previous character string and assign it to a new vector
xlsx_save<-paste0(data_file,"_Smooth_Mean.xlsx") #save the file containing the information from the 'data_file' character vector along with a '_Smooth_Mean' insert
write.xlsx(spec_data_smooth_mean, file=paste0(data_save, xlsx_save)) #write the XLSX file

#______________________________________________________________________________#

####Build Smooth-Normalized Databases####

#create folders for normalize files
file_path_700 <- raw_file_path
Index2<-paste0("/smooth_norm")
newpath2<-file.path(file_path_700,Index2)
if(!dir.exists(newpath2)){
  dir.create(newpath2)
}

#set file paths for remaining save directories in the smooth_norm folder

norm_file_path_700 <- raw_file_path
Index2_700<-paste0("/smooth_norm/ROIs_Norm")
newpath2_700<-file.path(norm_file_path_700,Index2_700,"/")
if(!dir.exists(newpath2_700)){
  dir.create(newpath2_700)
}

der1_file_path_700 <- raw_file_path
Index3_700<-paste0("/smooth_norm/ROIs_1stDeriv")
newpath3_700<-file.path(der1_file_path_700,Index3_700,"/")
if(!dir.exists(newpath3_700)){
  dir.create(newpath3_700)
}

der2_file_path_700 <- raw_file_path
Index4_700<-paste0("/smooth_norm/ROIs_2ndDeriv")
newpath4_700<-file.path(der2_file_path_700,Index4_700,"/")
if(!dir.exists(newpath4_700)){
  dir.create(newpath4_700)
}

#assign fiel path variables to new names
norm_700_save <- newpath2_700
der1_700_save <- newpath3_700
der2_700_save <- newpath4_700

data_700_save <- newpath2

####Smooth-Norm: Normalize data####

#Create wavelength vector
Wavelengths<-c(380.4966,
               383.2131,
               385.9296,
               388.6461,
               391.3626,
               394.0791,
               396.7956,
               399.5121,
               402.2286,
               404.9451,
               407.6616,
               410.3781,
               413.0946,
               415.8111,
               418.5276,
               421.2441,
               423.9606,
               426.6771,
               429.3936,
               432.1101,
               434.8266,
               437.5431,
               440.2596,
               442.9761,
               445.6926,
               448.4091,
               451.1256,
               453.8421,
               456.5586,
               459.2751,
               461.9916,
               464.7081,
               467.4246,
               470.1411,
               472.8576,
               475.5741,
               478.2906,
               481.0071,
               483.7236,
               486.4401,
               489.1566,
               491.8731,
               494.5896,
               497.3061,
               500.0226,
               502.7391,
               505.4556,
               508.1721,
               510.8886,
               513.6051,
               516.3216,
               519.0381,
               521.7546,
               524.4711,
               527.1876,
               529.9041,
               532.6206,
               535.3371,
               538.0536,
               540.7701,
               543.4866,
               546.2031,
               548.9196,
               551.6361,
               554.3526,
               557.0691,
               559.7856,
               562.5021,
               565.2186,
               567.9351,
               570.6516,
               573.3681,
               576.0846,
               578.8011,
               581.5176,
               584.2341,
               586.9506,
               589.6671,
               592.3836,
               595.1001,
               597.8166,
               600.5331,
               603.2496,
               605.9661,
               608.6826,
               611.3991,
               614.1156,
               616.8321,
               619.5486,
               622.2651,
               624.9816,
               627.6981,
               630.4146,
               633.1311,
               635.8476,
               638.5641,
               641.2806,
               643.9971,
               646.7136,
               649.4301,
               652.1466,
               654.8631,
               657.5796,
               660.2961,
               663.0126,
               665.7291,
               668.4456,
               671.1621,
               673.8786,
               676.5951,
               679.3116,
               682.0281,
               684.7446,
               687.4611,
               690.1776,
               692.8941,
               695.6106,
               698.3271,
               701.0436,
               703.7601,
               706.4766,
               709.1931,
               711.9096,
               714.6261,
               717.3426,
               720.0591,
               722.7756,
               725.4921,
               728.2086,
               730.9251,
               733.6416,
               736.3581,
               739.0746,
               741.7911,
               744.5076,
               747.2241,
               749.9406,
               752.6571,
               755.3736,
               758.0901,
               760.8066,
               763.5231,
               766.2396,
               768.9561,
               771.6726,
               774.3891,
               777.1056,
               779.8221,
               782.5386,
               785.2551,
               787.9716,
               790.6881,
               793.4046,
               796.1211,
               798.8376,
               801.5541,
               804.2706,
               806.9871,
               809.7036,
               812.4201,
               815.1366,
               817.8531,
               820.5696,
               823.2861,
               826.0026,
               828.7191,
               831.4356,
               834.1521,
               836.8686,
               839.5851,
               842.3016,
               845.0181,
               847.7346,
               850.4511,
               853.1676,
               855.8841,
               858.6006,
               861.3171,
               864.0336,
               866.7501,
               869.4666,
               872.1831,
               874.8996,
               877.6161,
               880.3326,
               883.0491,
               885.7656,
               888.4821,
               891.1986,
               893.9151,
               896.6316,
               899.3481,
               902.0646,
               904.7811,
               907.4976,
               910.2141,
               912.9306,
               915.6471,
               918.3636,
               921.0801,
               923.7966,
               926.5131,
               929.2296,
               931.9461,
               934.6626,
               937.3791,
               940.0956,
               942.8121,
               945.5286,
               948.2451,
               950.9616,
               953.6781,
               956.3946,
               959.1111,
               961.8276,
               964.5441,
               967.2606,
               969.9771,
               972.6936,
               975.4101,
               978.1266,
               980.8431,
               983.5596,
               986.2761,
               988.9926,
               991.7091,
               994.4256,
               997.1421,
               999.8586,
               1002.5751,
               1005.2916,
               1008.0081,
               1010.7246,
               1013.4411,
               1016.1576,
               1018.8741,
               1021.5906,
               1024.3071,
               1027.0236,
               1029.7401)

#Convert wavelength vector to dataframe
Wavelengths <- as.data.frame(Wavelengths)


#List files within file path
files <- list.files(smooth_save_path, full.names = T)
file_names <- list.files(file_path)
raw_data <- list()

#Read in XLSX files and store within list
for(i in 1:length(files)){
  filename <- paste(files[i],sep="")
  xlsx_file <- assign(filename,openxlsx::read.xlsx(files[i], colNames = TRUE))
  xlsx_file <- cbind(xlsx_file,Wavelengths)
  raw_list <- list(xlsx_file)
  raw_data <- append(raw_data,raw_list)
  rm(raw_list)
}

norm_700_data <- list() #Create empty list
for(d in 1:length(raw_data)){
  norm_700_data_col <- list() #Create empty list
  norm_700 <- raw_data[[d]] #Subset data based on a dataset within the raw_data list
  subset_norm_700 <- subset(norm_700, Wavelengths>400 & Wavelengths<756) #Subset data between 400-756nm
  for(g in 9:23){
    max_data_column <- subset_norm_700 %>% dplyr::select(all_of(g)) #Subset data (from line 864) based on a particular column
    max_data_column <- subset(max_data_column, Wavelengths>700 & Wavelengths<730) #Subset data from previous line between 700-730nm
    max_value <- max(max_data_column) #Calculate max value from the subsetted data from previous line
    data_column <- norm_700 %>% dplyr::select(all_of(g)) #Subset data from line 863 based on a particular column
    column_name <- colnames(data_column) #Assign column names from the previous line data frame to a variable
    norm_data_column <- data.frame(column=numeric(0)) #Create blank data frame
    names(norm_data_column)[1] <- column_name #Assign column name to new data frame
    for(y in 1:dim(data_column)[1]){ #Calculate the normalized data to the new data frame from line 869 based on the max value from line 868
      data_value <- data_column[y,] 
      norm_data_value <- data_value/max_value
      norm_data_column[nrow(norm_data_column) + 1, ] <- c(norm_data_value)
    }
    norm_700_list_col <- list(norm_data_column) #Turn the normalized results into a list
    norm_700_data_col <- append(norm_700_data_col,norm_700_list_col) #Place list from previous line into a new list
    #Remove previous variables to reset in for-loop
    rm(norm_700_list_col)
    rm(data_column)
    rm(max_value)
    rm(column_name)
  }
  norm_700_data_all_col <- do.call("cbind",norm_700_data_col) #Combine all lists into one data frame
  norm_700_list <- list(norm_700_data_all_col) #Place new data frame into a list
  norm_700_data <- append(norm_700_data,norm_700_list) #Place list from previous line into a new list
  #Remove previous variables to reset in for-loop
  rm(norm_700_list)
  rm(subset_norm_700)
  rm(norm_700_data_col)
  rm(norm_700_data_all_col)
}

norm_700_mean <- list() #Create empty list
for(z in 1:length(norm_700_data)){
  norm_data_file <- norm_700_data[[z]] #subset a dataframe based on sequential number 'z'
  norm_data_file <- cbind(norm_data_file,Wavelengths) #merge wavelength dataframe with subsetted hyperspec data frame from previous line
  filename <- paste0(sub("_raw.xlsx", replacement = "", x=file_names[z])) #generate character vector containing filename
  filename <- filename %>% str_replace(paste0("(?i).xlsx"), "") #remove '.xlsx' from the filename variable
  norm_data_file <- merge(norm_data_file,filename) #merge filename into a column on the subsetted dataframe
  norm_data_file <- norm_data_file %>%
    separate(y, sep="_", into = c("Genus", "Species","Culture_Collect","Collect_ID_Num","Concentration","Replicate")) #separate the information from the filename column into five
  #new columns
  norm_data_file <- norm_data_file %>% dplyr::select(.,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI.1,
                                                     ROI.2,
                                                     ROI.3,
                                                     ROI.4,
                                                     ROI.5,
                                                     ROI.6,
                                                     ROI.7,
                                                     ROI.8,
                                                     ROI.9,
                                                     ROI.10,
                                                     ROI.11,
                                                     ROI.12,
                                                     ROI.13,
                                                     ROI.14,
                                                     ROI.15) #subset the dataframe by removing the 'mean', 'std dev', and 'error' columns to focus only on the individual ROIs
  ROI_mean <- data.frame(ROI_mean=numeric(0)) #create a blank dataframe for the smoothed data means to be stored
  for(e in 1:dim(norm_data_file)[1]){ #for each row within the new dataframe from line 905, calculate the mean and store the results within the 'ROI_mean' dataframe
    mean_norm<-rowMeans(norm_data_file[e,8:22])
    ROI_mean[nrow(ROI_mean) + 1, ] <- c(mean_norm)
  }
  norm_data_file <- cbind(norm_data_file,ROI_mean) #merge the smoothed mean results with the dataframe
  
  #create a filepath to save the smoothed data dataframe to
  filename_norm <- filename %>% str_replace(paste0("(?i).xlsx"), "") 
  norm_xlsx_save<-paste0("/",filename_norm,"_norm.xlsx") #rename the file containing the '_smoothed' insert
  write.xlsx(norm_data_file, file=paste0(norm_700_save, norm_xlsx_save)) #write the dataframe as a csv file to the listed filepath
  
  norm_700_mean_list <- list(norm_data_file) #store the smoothed data dataframe into a list
  norm_700_mean <- append(norm_700_mean,norm_700_mean_list) #stack the list from the previous line into a main list that eventually stores the data from each XLSX file
  rm(norm_700_mean_list) #remove the list from line 940 as the for-loop will restart
}

compile_700_norm <- list() #create a new blank list for the smoothed mean data
for(s in 1:length(files)){
  norm_data_file <- norm_700_mean[[s]] #subset a dataframe from the new list containing smoothed data
  norm_data_file <- norm_data_file %>% dplyr::select(.,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI_mean) #subset the dataframe into the following columns
  norm_data_file <- norm_data_file %>% 
    group_by(Wavelengths) %>% 
    pivot_wider(
      names_from = Wavelengths,
      values_from = c(ROI_mean)
    ) #reorient the dataframe storing the individual wavelengths as columns containg the smoothed data for that particular dataframe
  
  norm_700_list_mean <- list(norm_data_file) #add the reoriented dataframe into a list
  compile_700_norm <- append(compile_700_norm,norm_700_list_mean) #stack the list from the previous line into a main list that stores the reoriented data from all files
  rm(norm_700_list_mean) #remove the list from line 964 as the for-loop will restart
}

compile_700_norm <- do.call("rbind",compile_700_norm) #merge all the reoriented files together from the list on line 965 into one dataframe
compile_700_norm <- compile_700_norm[order(compile_700_norm$Concentration,decreasing=FALSE),] #reorder the dataframe based on concentration

#gather the metadata into a character string
data_file <- paste(compile_700_norm$Genus,compile_700_norm$Species,compile_700_norm$Culture_Collect,compile_700_norm$Collect_ID_Num,sep="_")

data_file <- data_file[1] #take the first character from the previous character string and assign it to a new vector
xlsx_save<-paste0("/",data_file,"_Norm_Mean.xlsx") #save the file containing the information from the 'data_file' character vector along with a '_Smooth_Mean' insert
write.xlsx(compile_700_norm, file=paste0(data_700_save, xlsx_save)) #write the XLSX file

####Smooth-Norm: Generate 1st derivatives####

der1_700_mean <- list()
for(u in 1:length(files)){
  der1_data_file <- norm_700_mean[[u]] #subset a dataframe based on sequential number 'u'
  filename <- paste0(sub("_raw.xlsx", replacement = "", x=file_names[u])) #generate character vector containing filename
  der1_data_file <- der1_data_file %>% dplyr::select(.,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI.1,
                                                     ROI.2,
                                                     ROI.3,
                                                     ROI.4,
                                                     ROI.5,
                                                     ROI.6,
                                                     ROI.7,
                                                     ROI.8,
                                                     ROI.9,
                                                     ROI.10,
                                                     ROI.11,
                                                     ROI.12,
                                                     ROI.13,
                                                     ROI.14,
                                                     ROI.15) #subset the dataframe by removing the 'mean', 'std dev', and 'error' columns to focus only on the individual ROIs
  
  
  der1_data <- list() #create a new list to calculate the derivates from the smoothed data
  for(t in 8:(dim(der1_data_file)[2])){ #select a column in sequential order from the dataframe containing the smoothed data in regards to the individual ROIs
    test <- der1_data_file[,t] #subset the column into its own vector
    der <- data.frame(derivative = NA) #create new dataframe for the smoothed data to be inputted into - start with the first entry as NA as there is no data from the first wavelength
    der[nrow(der) + 1, ] <- NA #add another NA within the dataframe
    der$derivative <- as.numeric(der$derivative) #convert the dataframe to a numeric column
    for(i in 3:(length(test)-1)){ #starting with the third smoothed data entry from the column, calculate the derivative and store it within the 'der' dataframe
      test_der <- (test[i]-test[i-1])/2.7165
      der[nrow(der) + 1, ] <- c(test_der)
    }
    der[nrow(der) + 1, ] <- NA #add a final NA value to the 'der' dataframe to complete the calculations and make it comparable length wise (i.e. 240 rows)
    col_name <- names(der1_data_file[t]) #gather the column names from the dataframe
    colnames(der) = names(der1_data_file[t]) #assign the subsetted vector, now containing the derivative results, its former column name from the dataframe (i.e. ROI.1, ROI.2, etc.)
    der1_list <- list(der) #store the derivative results as a list
    der1_data <- append(der1_data,der1_list) #merge the list from the previous line into a main list
    rm(der1_list) #remove the list from line 1023 as the for-loop will restart to calculate the derivative data for the next column in line
  }
  
  der1_data_main <- do.call("cbind",der1_data) #once the previous for-loop is done calculating, use this function to merge all columns containing the derivative data into a new dataframe
  
  meta_data <- der1_data_file %>% dplyr::select(.,
                                                Wavelengths,
                                                Genus,
                                                Species,
                                                Culture_Collect,
                                                Collect_ID_Num,
                                                Concentration,
                                                Replicate) #select the metadata and store as a dataframe
  der1_data_new <- cbind(meta_data,der1_data_main) #merge the metadata with the newly calculated derivative data here
  
  ROI_der_mean <- data.frame(ROI_der_mean=numeric(0)) #create a blank dataframe for the smoothed data means to be stored
  for(e in 1:dim(der1_data_new)[1]){ #for each row within the new dataframe from line 1038, calculate the mean and store the results within the 'ROI_der_mean' dataframe
    mean_der<-rowMeans(der1_data_new[e,8:22])
    ROI_der_mean[nrow(ROI_der_mean) + 1, ] <- c(mean_der)
  }
  
  der1_data_new <- cbind(der1_data_new,ROI_der_mean) #merge the derivative results with the dataframe
  spec_data_file_derivative <- der1_data_new %>% dplyr::select(.,
                                                               Wavelengths,
                                                               Genus,
                                                               Species,
                                                               Culture_Collect,
                                                               Collect_ID_Num,
                                                               Concentration,
                                                               Replicate,
                                                               ROI.1,
                                                               ROI.2,
                                                               ROI.3,
                                                               ROI.4,
                                                               ROI.5,
                                                               ROI.6,
                                                               ROI.7,
                                                               ROI.8,
                                                               ROI.9,
                                                               ROI.10,
                                                               ROI.11,
                                                               ROI.12,
                                                               ROI.13,
                                                               ROI.14,
                                                               ROI.15,
                                                               ROI_der_mean) #subset the dataframe with the following columns of data
  #create a filepath to save the smoothed data dataframe to
  
  #create a filepath to save the derivative data dataframe to
  filename_der1 <- filename %>% str_replace(paste0("(?i).xlsx"), "") 
  der_xlsx_save<-paste0("/",filename_der1,"_der1.xlsx") #rename the file containing the '_derivative' insert
  write.xlsx(spec_data_file_derivative, file=paste0(der1_700_save, der_xlsx_save)) #write the dataframe as a csv file to the listed filepath
  
  der1_list_new <- list(der1_data_new) #store the derivative data dataframe into a list
  der1_700_mean <- append(der1_700_mean,der1_list_new) #stack the list from the previous line into a main list that eventually stores the data from each XLSX file
  rm(der1_list_new) #remove the list from line 1078 as the for-loop will restart
}

compile_700_der1 <- list() #create a new blank list for the derivative mean data
for(s in 1:length(files)){
  der1_data_file <- der1_700_mean[[s]] #subset a dataframe from the new list containing derivative mean data
  der1_data_file <- der1_data_file %>% dplyr::select(.,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI_der_mean) #subset the dataframe into the following columns
  der1_data_file <- der1_data_file %>% 
    group_by(Wavelengths) %>% 
    pivot_wider(
      names_from = Wavelengths,
      values_from = c(ROI_der_mean)
    ) #reorient the dataframe storing the individual wavelengths as columns containg the derivative data for that particular dataframe
  
  der1_700_list_mean <- list(der1_data_file) #add the reoriented dataframe into a list 
  compile_700_der1 <- append(compile_700_der1,der1_700_list_mean) #stack the list frrom the previous line into a main list that stores the reoriented data from all files
  rm(der1_700_list_mean) #remove the list from line 1102 as the for-loop will restart
}

compile_700_der1 <- do.call("rbind",compile_700_der1) #merge all the reoriented files together from the list on line 1103 into one dataframe
compile_700_der1 <- compile_700_der1[order(compile_700_der1$Concentration,decreasing=FALSE),] #reorder the dataframe based on concentration

#gather the metadata into a character string
data_file <- paste(compile_700_der1$Genus,compile_700_der1$Species,compile_700_der1$Culture_Collect,compile_700_der1$Collect_ID_Num,sep="_")

data_file <- data_file[1] #take the first character from the previous character string and assign it to a new vector
xlsx_save<-paste0("/",data_file,"_Der1_Mean.xlsx") #save the file containing the information from the 'data_file' character vector along with a '_Smooth_Mean' insert
write.xlsx(compile_700_der1, file=paste0(data_700_save, xlsx_save)) #write the XLSX file


####Smooth-norm: Generate 2nd derivatives####

der2_700_mean <- list() #Create empty list
for(p in 1:length(files)){
  der2_data_file <- der1_700_mean[[p]] #Subset data from the 1st derivative data frame into a new data frame
  filename <- paste0(sub("_raw.xlsx", replacement = "", x=file_names[p])) #Remove the '.xlsx' from the file names
  der2_data_file <- der2_data_file %>% dplyr::select(.,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI.1,
                                                     ROI.2,
                                                     ROI.3,
                                                     ROI.4,
                                                     ROI.5,
                                                     ROI.6,
                                                     ROI.7,
                                                     ROI.8,
                                                     ROI.9,
                                                     ROI.10,
                                                     ROI.11,
                                                     ROI.12,
                                                     ROI.13,
                                                     ROI.14,
                                                     ROI.15) #Select the following columns within the data frame
  der2_data <- list() #create an empty list to store the results from the smooth data calculations
  for(t in 8:(dim(der2_data_file)[2])){ #select a column in sequential order from the dataframe containing the smoothed data in regards to the individual ROIs
    test <- der2_data_file[,t] #subset the column into its own vector
    der2 <- data.frame(derivative = NA) #create new dataframe for the smoothed data to be inputted into - start with the first entry as NA as there is no data from the first wavelength
    der2[nrow(der2) + 1, ] <- NA #add another NA within the dataframe
    der2[nrow(der2) + 1, ] <- NA #add another NA within the dataframe
    der2$derivative <- as.numeric(der2$derivative) #convert the dataframe to a numeric column
    for(i in 4:(length(test)-1)){ #starting with the third smoothed data entry from the column, calculate the derivative and store it within the 'der' dataframe
      test_der <- (test[i]-test[i-1])/2.7165
      der2[nrow(der2) + 1, ] <- c(test_der)
    }
    der2[nrow(der2) + 1, ] <- NA #add a final NA value to the 'der' dataframe to complete the calculations and make it comparable length wise (i.e. 240 rows)
    col_name <- names(der2_data_file[t]) #gather the column names from the dataframe
    colnames(der2) = names(der2_data_file[t]) #assign the subsetted vector, now containing the derivative results, its former column name from the dataframe (i.e. ROI.1, ROI.2, etc.)
    der2_list <- list(der2) #store the derivative results as a list
    der2_data <- append(der2_data,der2_list) #merge the list from the previous line into a main list
    rm(der2_list) #remove the list from line 1161 as the for-loop will restart to calculate the derivative data for the next column in line
  }
  data_der2 <- do.call("cbind",der2_data) #once the previous for-loop is done calculating, use this function to merge all columns containing the derivative data into a new dataframe
  
  meta_data <- der2_data_file %>% dplyr::select(.,
                                                Wavelengths,
                                                Genus,
                                                Species,
                                                Culture_Collect,
                                                Collect_ID_Num,
                                                Concentration,
                                                Replicate) #select the metadata and store as a dataframe
  data_der2_new <- cbind(meta_data,data_der2)
  
  ROI_der2_mean <- data.frame(ROI_der2_mean=numeric(0)) #create a blank dataframe for the smoothed data means to be stored
  for(e in 1:dim(data_der2_new)[1]){ #for each row within the new dataframe from line 1175, calculate the mean and store the results within the 'ROI_der_mean' dataframe
    mean_der2<-rowMeans(data_der2_new[e,8:22])
    ROI_der2_mean[nrow(ROI_der2_mean) + 1, ] <- c(mean_der2)
  }
  data_der2_new <- cbind(data_der2_new,ROI_der2_mean)
  
  #create a filepath to save the 2nd derivative data dataframe to
  filename_der2 <- filename %>% str_replace(paste0("(?i).xlsx"), "") 
  der_xlsx_save<-paste0("/",filename_der2,"_der2.xlsx") #rename the file containing the '_derivative' insert
  write.xlsx(data_der2_new, file=paste0(der2_700_save, der_xlsx_save)) #write the dataframe as a csv file to the listed filepath
  
  der2_list_new <- list(data_der2_new) #store the derivative data dataframe into a list
  der2_700_mean <- append(der2_700_mean,der2_list_new) #stack the list from the previous line into a main list that eventually stores the data from each XLSX file
  rm(der2_list_new) #remove the list from line 1189 as the for-loop will restart
}

compile_700_der2 <- list() #create a new blank list for the derivative mean data
for(s in 1:length(files)){
  der2_data_file <- der2_700_mean[[s]] #subset a dataframe from the new list containing derivative mean data
  der2_data_file <- der2_data_file %>% dplyr::select(.,
                                                     Wavelengths,
                                                     Genus,
                                                     Species,
                                                     Culture_Collect,
                                                     Collect_ID_Num,
                                                     Concentration,
                                                     Replicate,
                                                     ROI_der2_mean) #subset the dataframe into the following columns
  der2_data_file <- der2_data_file %>% 
    group_by(Wavelengths) %>% 
    pivot_wider(
      names_from = Wavelengths,
      values_from = c(ROI_der2_mean)
    ) #reorient the dataframe storing the individual wavelengths as columns containg the derivative data for that particular dataframe
  
  der2_700_list_mean <- list(der2_data_file) #add the reoriented dataframe into a list 
  compile_700_der2 <- append(compile_700_der2,der2_700_list_mean) #stack the list frrom the previous line into a main list that stores the reoriented data from all files
  rm(der2_700_list_mean) #remove the list from line 1213 as the for-loop will restart
}

compile_700_der2 <- do.call("rbind",compile_700_der2) #merge all the reoriented files together from the list on line 1214 into one dataframe
compile_700_der2 <- compile_700_der2[order(compile_700_der2$Concentration,decreasing=FALSE),] #reorder the dataframe based on concentration

#gather the metadata into a character string
data_file <- paste(compile_700_der2$Genus,compile_700_der2$Species,compile_700_der2$Culture_Collect,compile_700_der2$Collect_ID_Num,sep="_")

data_file <- data_file[1] #take the first character from the previous character string and assign it to a new vector
xlsx_save<-paste0("/",data_file,"_Der2_Mean.xlsx") #save the file containing the information from the 'data_file' character vector along with a '_Smooth_Mean' insert
write.xlsx(compile_700_der2, file=paste0(data_700_save, xlsx_save)) #write the XLSX file
