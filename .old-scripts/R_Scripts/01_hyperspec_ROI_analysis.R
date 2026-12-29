#library(dplyr)
#library(tidyr)
#library(tidyverse)
#library(openxlsx)
#library(xlsx)

xlsx_save <- ("file_path/Hyperspec/Data_Review/Formatted_Data/Microcystis/Microcystis_aeruginosa_UTEX2385")
Index1<-paste0("/Extracted_ROIs_XLSX")
xlsxpath<-file.path(xlsx_save,Index1)
if(!dir.exists(xlsxpath)){
  dir.create(xlsxpath)
}
xlsx_path<-paste0(xlsxpath,"/")
#change csv save directory

results<-list.files("file_path/Hyperspec/Data_Review/Raw_Data/Microcystis/Microcystis_aeruginosa_UTEX2385/Extracted_ROIs/Microcystis_aeruginosa_UTEX_2385_100%_3-roi/"
                    , pattern = 'txt',full.name=T)
#directory where text files are located

Basic.Stats<-c("Band.1","Band.2","Band.3","Band.4","Band.5","Band.6","Band.7","Band.8","Band.9"
               ,"Band.10","Band.11","Band.12","Band.13","Band.14","Band.15","Band.16","Band.17","Band.18","Band.19"
               ,"Band.20","Band.21","Band.22","Band.23","Band.24","Band.25","Band.26","Band.27","Band.28","Band.29"
               ,"Band.30","Band.31","Band.32","Band.33","Band.34","Band.35","Band.36","Band.37","Band.38","Band.39"
               ,"Band.40","Band.41","Band.42","Band.43","Band.44","Band.45","Band.46","Band.47","Band.48","Band.49"
               ,"Band.50","Band.51","Band.52","Band.53","Band.54","Band.55","Band.56","Band.57","Band.58","Band.59"
               ,"Band.60","Band.61","Band.62","Band.63","Band.64","Band.65","Band.66","Band.67","Band.68","Band.69"
               ,"Band.70","Band.71","Band.72","Band.73","Band.74","Band.75","Band.76","Band.77","Band.78","Band.79"
               ,"Band.80","Band.81","Band.82","Band.83","Band.84","Band.85","Band.86","Band.87","Band.88","Band.89"
               ,"Band.90","Band.91","Band.92","Band.93","Band.94","Band.95","Band.96","Band.97","Band.98","Band.99"
               ,"Band.100","Band.101","Band.102","Band.103","Band.104","Band.105","Band.106","Band.107","Band.108","Band.109"
               ,"Band.110","Band.111","Band.112","Band.113","Band.114","Band.115","Band.116","Band.117","Band.118","Band.119"
               ,"Band.120","Band.121","Band.122","Band.123","Band.124","Band.125","Band.126","Band.127","Band.128","Band.129"
               ,"Band.130","Band.131","Band.132","Band.133","Band.134","Band.135","Band.136","Band.137","Band.138","Band.139"
               ,"Band.140","Band.141","Band.142","Band.143","Band.144","Band.145","Band.146","Band.147","Band.148","Band.149"
               ,"Band.150","Band.151","Band.152","Band.153","Band.154","Band.155","Band.156","Band.157","Band.158","Band.159"
               ,"Band.160","Band.161","Band.162","Band.163","Band.164","Band.165","Band.166","Band.167","Band.168","Band.169"
               ,"Band.170","Band.171","Band.172","Band.173","Band.174","Band.175","Band.176","Band.177","Band.178","Band.179"
               ,"Band.180","Band.181","Band.182","Band.183","Band.184","Band.185","Band.186","Band.187","Band.188","Band.189"
               ,"Band.190","Band.191","Band.192","Band.193","Band.194","Band.195","Band.196","Band.197","Band.198","Band.199"
               ,"Band.200","Band.201","Band.202","Band.203","Band.204","Band.205","Band.206","Band.207","Band.208","Band.209"
               ,"Band.210","Band.211","Band.212","Band.213","Band.214","Band.215","Band.216","Band.217","Band.218","Band.219"
               ,"Band.220","Band.221","Band.222","Band.223","Band.224","Band.225","Band.226","Band.227","Band.228","Band.229"
               ,"Band.230","Band.231","Band.232","Band.233","Band.234","Band.235","Band.236","Band.237","Band.238","Band.239"
               ,"Band.240")

txt.file <- data.frame(Basic.Stats)

txt.results<-lapply(results[[1]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.1']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[2]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.2']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[3]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.3']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[4]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.4']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[5]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.5']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[6]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.6']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[7]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.7']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[8]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.8']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[9]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.9']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[10]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.10']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[11]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.11']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[12]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.12']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[13]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.13']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[14]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.14']<-c(txt.results[[1]]$Mean)
txt.results<-lapply(results[[15]],read.table, sep= "",dec=".", skip=3,header=T)
txt.file['ROI.15']<-c(txt.results[[1]]$Mean)

mean_res<-apply(txt.file[, c("ROI.1","ROI.2","ROI.3","ROI.4","ROI.5","ROI.6","ROI.7","ROI.8","ROI.9","ROI.10","ROI.11","ROI.12", "ROI.13","ROI.14","ROI.15")], 1, mean)
txt.file['MEAN']<-c(mean_res)
median_res<-apply(txt.file[, c("ROI.1","ROI.2","ROI.3","ROI.4","ROI.5","ROI.6","ROI.7","ROI.8","ROI.9","ROI.10","ROI.11","ROI.12","ROI.13","ROI.14","ROI.15")], 1, median)
txt.file['MEDIAN']<-c(median_res)
error_res<-apply(txt.file[, c("ROI.1","ROI.2","ROI.3","ROI.4","ROI.5","ROI.6","ROI.7","ROI.8","ROI.9","ROI.10","ROI.11","ROI.12","ROI.13","ROI.14","ROI.15")], 1, sd)
txt.file['ERROR']<-c(error_res)

data_file <- basename(dirname(results))[1] #take the first character from the previous character string and assign it to a new vector
data_file <- as.character(data_file)


data_file <- data_file %>% str_replace(paste0("(?i)-roi"), "") 

xlsx_name<-paste0(data_file,".xlsx")
write.xlsx(txt.file, file=paste0(xlsx_path, xlsx_name)) #change csv name here - KEEP BACK SLASH
