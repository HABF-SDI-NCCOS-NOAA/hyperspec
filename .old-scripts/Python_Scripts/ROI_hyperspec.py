import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import openpyxl as px
import os
import argparse

# Prompt the user for each file path
base_path = input('Please enter the file path where the transformed data will be saved: ')
raw_path = input('Please enter the file path for the raw ROI data: ')
base_path2 = input('Please enter the file path where the output figures will be saved: ')


genus_species_data = {'File_Path_Name': [
    'Anabaena/Anabaena_flosaquae_UTEX1444/',
    'Anabaena/Anabaena_sp_PCC7120/',
    'Anabaena/Anabaena_sp_UTEX1448/',
    'Anathece/Anathece_sp_BLCCF164/',
    'Anathece/Anathece_sp_BLCCF163/',
    'Aphanizomenon/Aphanizomenon_gracile_BLCCF104/',
    'Microcystis/Microcystis_aeruginosa_UTEX3462/',
    'Microcystis/Microcystis_aeruginosa_UTEX2385/',
    'Microcystis/Microcystis_sp_BLCCF158/',
    'Microcystis/Microcystis_sp_BLCCF169/',
    'Oscillatoria/Oscillatoria_lutea_UTEX390/',
    'Pseudoanabaena/Pseudoanabaena_mucicola_BLCCF140/',
    'Pseudoanabaena/Pseudoanabaena_sp_BLCCF176/',
    'Pseudoanabaena/Pseudoanabaena_sp_BLCCF254/',
    'Synechocystis/Synechocystis_sp_PCC6803/'
]}

new_index = 'Extracted_ROIs_XLSX'

new_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    new_paths.append(os.path.join(base_path, genus_species, new_index))
    print(new_paths)

for new_path in new_paths:
    os.makedirs(new_path, exist_ok=True)

# Gather folder names from the raw ROI data
roi_folder = 'Extracted_ROIs/'

raw_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    raw_paths.append(os.path.join(raw_path, genus_species, roi_folder))

roi_folder_names = []
for raw_path in raw_paths:
    if os.path.isdir(raw_path):
        for item in os.listdir(raw_path):
            item_path = os.path.join(raw_path, item)
            if os.path.isdir(item_path):
                roi_folder_names.append(item_path + '/')

# List .txt files within each ROI folder
txt_files = []

for roi_folder_name in roi_folder_names:
    for item in os.listdir(roi_folder_name):
        if item.endswith('.txt'):
            txt_files.append(os.path.join(roi_folder_name, item))
#print(f"TXT files in {roi_folder_name}: {txt_files}")

# List of band names
basic_stats = [
    "Band.1","Band.2","Band.3","Band.4","Band.5","Band.6","Band.7","Band.8","Band.9",
    "Band.10","Band.11","Band.12","Band.13","Band.14","Band.15","Band.16","Band.17","Band.18","Band.19",
    "Band.20","Band.21","Band.22","Band.23","Band.24","Band.25","Band.26","Band.27","Band.28","Band.29",
    "Band.30","Band.31","Band.32","Band.33","Band.34","Band.35","Band.36","Band.37","Band.38","Band.39",
    "Band.40","Band.41","Band.42","Band.43","Band.44","Band.45","Band.46","Band.47","Band.48","Band.49",
    "Band.50","Band.51","Band.52","Band.53","Band.54","Band.55","Band.56","Band.57","Band.58","Band.59",
    "Band.60","Band.61","Band.62","Band.63","Band.64","Band.65","Band.66","Band.67","Band.68","Band.69",
    "Band.70","Band.71","Band.72","Band.73","Band.74","Band.75","Band.76","Band.77","Band.78","Band.79",
    "Band.80","Band.81","Band.82","Band.83","Band.84","Band.85","Band.86","Band.87","Band.88","Band.89",
    "Band.90","Band.91","Band.92","Band.93","Band.94","Band.95","Band.96","Band.97","Band.98","Band.99",
    "Band.100","Band.101","Band.102","Band.103","Band.104","Band.105","Band.106","Band.107","Band.108","Band.109",
    "Band.110","Band.111","Band.112","Band.113","Band.114","Band.115","Band.116","Band.117","Band.118","Band.119",
    "Band.120","Band.121","Band.122","Band.123","Band.124","Band.125","Band.126","Band.127","Band.128","Band.129",
    "Band.130","Band.131","Band.132","Band.133","Band.134","Band.135","Band.136","Band.137","Band.138","Band.139",
    "Band.140","Band.141","Band.142","Band.143","Band.144","Band.145","Band.146","Band.147","Band.148","Band.149",
    "Band.150","Band.151","Band.152","Band.153","Band.154","Band.155","Band.156","Band.157","Band.158","Band.159",
    "Band.160","Band.161","Band.162","Band.163","Band.164","Band.165","Band.166","Band.167","Band.168","Band.169",
    "Band.170","Band.171","Band.172","Band.173","Band.174","Band.175","Band.176","Band.177","Band.178","Band.179",
    "Band.180","Band.181","Band.182","Band.183","Band.184","Band.185","Band.186","Band.187","Band.188","Band.189",
    "Band.190","Band.191","Band.192","Band.193","Band.194","Band.195","Band.196","Band.197","Band.198","Band.199",
    "Band.200","Band.201","Band.202","Band.203","Band.204","Band.205","Band.206","Band.207","Band.208","Band.209",
    "Band.210","Band.211","Band.212","Band.213","Band.214","Band.215","Band.216","Band.217","Band.218","Band.219",
    "Band.220","Band.221","Band.222","Band.223","Band.224","Band.225","Band.226","Band.227","Band.228","Band.229",
    "Band.230","Band.231","Band.232","Band.233","Band.234","Band.235","Band.236","Band.237","Band.238","Band.239",
    "Band.240"
]

# Create a DataFrame
df = pd.DataFrame(basic_stats, columns=['Basic.Stats'])

txt_file_contents = []
for txt_file in txt_files:
    with open(txt_file, 'r') as file:
        txt_file_contents.append(''.join(file.readlines()[3:]))

new_file_contents = []
for txt_file_content in txt_file_contents:
    updated_content = txt_file_content.replace('\n', '').strip()
    updated_content = updated_content.replace(' Band ', 'Band-').strip()
    updated_content = updated_content.replace('     Min', 'Min').strip()
    updated_content = updated_content.replace('     Max', 'Max').strip()
    updated_content = updated_content.replace('    Mean', 'Mean').strip()
    updated_content = updated_content.replace('   Stdev', 'Stdev').strip()
    updated_content = updated_content.replace('    Band-', '\tBand-').strip()
    updated_content = updated_content.replace('  Band-', '\tBand-').strip()
    updated_content = updated_content.replace(' Band-', '\tBand-').strip()
    updated_content = updated_content.replace('Basic Stats', 'Basic-Stats').strip()
    updated_content = updated_content.replace('\t',' ').strip()
    updated_content = updated_content.replace('  ', ' ').strip()
    new_file_contents.append(updated_content)

raw_path_file_len = [0]
for k in range(len(raw_paths)):
    roi_chunk_data_dict = {}
    folders_in_raw_path = [item for item in os.listdir(raw_paths[k]) if os.path.isdir(os.path.join(raw_paths[k], item))]
    raw_path_file_len.append(raw_path_file_len[-1]  + (len(folders_in_raw_path)*15))

roi_chunk_data_list = []
for k in range(len(raw_paths)):
    roi_test_list = []
    for i in range(len(raw_path_file_len) - 1):
        start_index = raw_path_file_len[i]
        end_index = raw_path_file_len[i + 1]
        roi_chunk_data = new_file_contents[start_index:end_index]
        roi_test_list.append(roi_chunk_data)
    roi_data = pd.DataFrame(roi_test_list[k])
    roi_chunk_data_list.append(roi_data)
#______________________________________________________________________________________________#

roi_files = []
for g in range(len(roi_chunk_data_list)):
    data = roi_chunk_data_list[g]
    roi_chunk_data = pd.DataFrame(data)
    ROI_xlsx = []
    for e in range(len(roi_chunk_data)):
        test_row = roi_chunk_data.iloc[e]

        row_data = test_row.values[0].split()
        column_names = row_data[:5]
        split_row_data = [row_data[5:][i:i+5] for i in range(0, len(row_data[5:]), 5)]
        
        new_df = pd.DataFrame(split_row_data, columns=column_names)
        ROI_mean = pd.DataFrame(new_df['Mean'])
        string_to_remove = 'Band-'
        column_to_check = 'Mean'
        ROI_mean = ROI_mean.rename(columns={'Mean': f'ROI_{e+1}'})
        ROI_xlsx.append(ROI_mean)
    for i in range(0, len(ROI_xlsx),15):
        merged_df = pd.concat(ROI_xlsx[i:i+15], axis=1)
        basic_stats_df = pd.DataFrame(basic_stats, columns=['Basic_Stats'])
        merged_df = pd.concat([basic_stats_df, merged_df], axis=1)
        ## Calculate the mean of each row for columns ROI_1 through ROI_15
        start_index = i + 1
        end_index = start_index + 14
        roi_columns = [f'ROI_{j}' for j in range(start_index, end_index + 1)]
        merged_df[roi_columns] = merged_df[roi_columns].apply(pd.to_numeric, errors='coerce')
        merged_df['Mean_ROI'] = merged_df[roi_columns].mean(axis=1)

        new_column_names = {old_name: f'ROI_{j+1}' for j, old_name in enumerate(roi_columns)}
        merged_df = merged_df.rename(columns=new_column_names)

        roi_files.append(merged_df)

#Save files to their respective folder

print(len(raw_paths))
print(len(roi_folder_names))

matching_paths = set(roi_folder_names) & set(raw_paths)
num_matching_paths = len(matching_paths)

save_paths = []
for i in range(len(new_paths)):
    save_path = new_paths[i]
    particular_raw_path = raw_paths[i]
    nested_paths = [path for path in roi_folder_names if path.startswith(particular_raw_path)]
    for n in range(len(nested_paths)):
        normalized_path = os.path.normpath(nested_paths[n])
        folder_name = os.path.basename(normalized_path)
        file_name = f'{folder_name}.xlsx'
        file_path = os.path.join(save_path, file_name)
        save_paths.append(file_path)
print(save_paths)

for df, path in zip(roi_files, save_paths):
    df.to_excel(path, index=False)


#Generate RAW ROI file figures and save them to the respective folder

genus_species_data = {'File_Path_Name': [
    'Anabaena/Anabaena_flosaquae_UTEX1444/',
    'Anabaena/Anabaena_sp_PCC7120/',
    'Anabaena/Anabaena_sp_UTEX1448/',
    'Anathece/Anathece_sp_BLCCF164/',
    'Anathece/Anathece_sp_BLCCF163/',
    'Aphanizomenon/Aphanizomenon_gracile_BLCCF104/',
    'Microcystis/Microcystis_aeruginosa_UTEX3462/',
    'Microcystis/Microcystis_aeruginosa_UTEX2385/',
    'Microcystis/Microcystis_sp_BLCCF158/',
    'Microcystis/Microcystis_sp_BLCCF169/',
    'Oscillatoria/Oscillatoria_lutea_UTEX390/',
    'Pseudoanabaena/Pseudoanabaena_mucicola_BLCCF140/',
    'Pseudoanabaena/Pseudoanabaena_sp_BLCCF176/',
    'Pseudoanabaena/Pseudoanabaena_sp_BLCCF254/',
    'Synechocystis/Synechocystis_sp_PCC6803/'
]}

new_index2 = 'RAW_ROI_Figures/'

figure_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    figure_paths.append(os.path.join(base_path2, genus_species, new_index2))
    print(figure_paths)

for figure_path in figure_paths:
    os.makedirs(figure_path, exist_ok=True)

fig_save_paths = []
for i in range(len(figure_paths)):
    save_path = figure_paths[i]
    particular_raw_path = raw_paths[i]
    nested_paths = [path for path in roi_folder_names if path.startswith(particular_raw_path)]
    for n in range(len(nested_paths)):
        normalized_path = os.path.normpath(nested_paths[n])
        folder_name = os.path.basename(normalized_path)
        file_name = f'{folder_name}.png'
        file_path = os.path.join(save_path, file_name)
        fig_save_paths.append(file_path)
print(fig_save_paths)

for g in range(len(fig_save_paths)):
    # Assuming roi_files is a list of DataFrames and roi_files[0] is the DataFrame of interest
    df = roi_files[g]

    # Columns to plot
    roi_columns = [f'ROI_{i}' for i in range(1, 16)]
    basic_stats_column = 'Basic_Stats'

    # Plotting
    plt.figure(figsize=(10, 6))
    for column in roi_columns:
        plt.plot(df[basic_stats_column], df[column], label=column)

    plt.xlabel('ROI_Bands')
    plt.ylabel('ROI_Output')
    plt.legend(loc='upper center', bbox_to_anchor=(0.5, -0.3), ncol=5)

    # Clean up x-axis
    plt.xticks(ticks=df[basic_stats_column][::10],rotation=45, ha='right')  # Rotate x-axis labels for better visibility
    plt.gca().tick_params(axis='x', pad=10)  # Move x-axis labels slightly to the right
    plt.tight_layout()  # Adjust layout to make room for rotated labels

    plt.savefig(fig_save_paths[g], dpi=300)
    plt.close()