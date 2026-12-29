import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import openpyxl as px
import os
import argparse

# Prompt the user for each file path
#base_path = input('Please enter the file path where the transformed data will be saved: ')
#raw_path = input('Please enter the file path for the raw ROI data: ')
#base_path2 = input('Please enter the file path where the output figures will be saved: ')

wavelengths = [380.4966, 383.2131, 385.9296, 388.6461, 391.3626, 394.0791, 396.7956,
    399.5121, 402.2286, 404.9451, 407.6616, 410.3781, 413.0946, 415.8111,
    418.5276, 421.2441, 423.9606, 426.6771, 429.3936, 432.1101, 434.8266,
    437.5431, 440.2596, 442.9761, 445.6926, 448.4091, 451.1256, 453.8421,
    456.5586, 459.2751, 461.9916, 464.7081, 467.4246, 470.1411, 472.8576,
    475.5741, 478.2906, 481.0071, 483.7236, 486.4401, 489.1566, 491.8731,
    494.5896, 497.3061, 500.0226, 502.7391, 505.4556, 508.1721, 510.8886,
    513.6051, 516.3216, 519.0381, 521.7546, 524.4711, 527.1876, 529.9041,
    532.6206, 535.3371, 538.0536, 540.7701, 543.4866, 546.2031, 548.9196,
    551.6361, 554.3526, 557.0691, 559.7856, 562.5021, 565.2186, 567.9351,
    570.6516, 573.3681, 576.0846, 578.8011, 581.5176, 584.2341, 586.9506,
    589.6671, 592.3836, 595.1001, 597.8166, 600.5331, 603.2496, 605.9661,
    608.6826, 611.3991, 614.1156, 616.8321, 619.5486, 622.2651, 624.9816,
    627.6981, 630.4146, 633.1311, 635.8476, 638.5641, 641.2806, 643.9971,
    646.7136, 649.4301, 652.1466, 654.8631, 657.5796, 660.2961, 663.0126,
    665.7291, 668.4456, 671.1621, 673.8786, 676.5951, 679.3116, 682.0281,
    684.7446, 687.4611, 690.1776, 692.8941, 695.6106, 698.3271, 701.0436,
    703.7601, 706.4766, 709.1931, 711.9096, 714.6261, 717.3426, 720.0591,
    722.7756, 725.4921, 728.2086, 730.9251, 733.6416, 736.3581, 739.0746,
    741.7911, 744.5076, 747.2241, 749.9406, 752.6571, 755.3736, 758.0901,
    760.8066, 763.5231, 766.2396, 768.9561, 771.6726, 774.3891, 777.1056,
    779.8221, 782.5386, 785.2551, 787.9716, 790.6881, 793.4046, 796.1211,
    798.8376, 801.5541, 804.2706, 806.9871, 809.7036, 812.4201, 815.1366,
    817.8531, 820.5696, 823.2861, 826.0026, 828.7191, 831.4356, 834.1521,
    836.8686, 839.5851, 842.3016, 845.0181, 847.7346, 850.4511, 853.1676,
    855.8841, 858.6006, 861.3171, 864.0336, 866.7501, 869.4666, 872.1831,
    874.8996, 877.6161, 880.3326, 883.0491, 885.7656, 888.4821, 891.1986,
    893.9151, 896.6316, 899.3481, 902.0646, 904.7811, 907.4976, 910.2141,
    912.9306, 915.6471, 918.3636, 921.0801, 923.7966, 926.5131, 929.2296,
    931.9461, 934.6626, 937.3791, 940.0956, 942.8121, 945.5286, 948.2451,
    950.9616, 953.6781, 956.3946, 959.1111, 961.8276, 964.5441, 967.2606,
    969.9771, 972.6936, 975.4101, 978.1266, 980.8431, 983.5596, 986.2761,
    988.9926, 991.7091, 994.4256, 997.1421, 999.8586, 1002.5751, 1005.2916,
    1008.0081, 1010.7246, 1013.4411, 1016.1576, 1018.8741, 1021.5906,
    1024.3071, 1027.0236, 1029.7401]

df_wavelengths = pd.DataFrame(wavelengths, columns=['Wavelengths'])

formatted_path = input('Please enter the file path that contains formatted data: ')
metrics_path = input('Please enter the file path that contains the metrics data: ')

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

formatted_index = 'Extracted_ROIs_XLSX/'

main_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    main_paths.append(os.path.join(formatted_path, genus_species))
    print(main_paths)

formatted1_paths = []
for main_path in main_paths:
    formatted1_paths.append(os.path.join(main_path, formatted_index))
    print(formatted1_paths)

xlsx_files = []
for formatted1_path in formatted1_paths:
    for item in os.listdir(formatted1_path):
        if item.endswith('.xlsx'):
            xlsx_files.append(os.path.join(formatted1_path, item))

formatted_file_contents = []
for xlsx_file in xlsx_files:
    df = pd.read_excel(xlsx_file) 
    formatted_file_contents.append(df)

# Create the raw_mean and smoothed directories for each genus_species

smooth_index = 'Extracted_ROIs_Smoothed/'

smoothed_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    smoothed_paths.append(os.path.join(formatted_path, genus_species, smooth_index))
    print(smoothed_paths)

for smoothed_path in smoothed_paths:
    os.makedirs(smoothed_path, exist_ok=True)

# Generate raw mean data for each genus_species - export as compiled xlsx

compiled_raw_mean = pd.DataFrame()
for i in range(len(formatted_file_contents)):
    raw_mean = formatted_file_contents[i]
    merged_df = pd.concat([df_wavelengths,raw_mean], axis=1)
    file_name = os.path.basename(xlsx_files[i])
    substring_to_remove = '-roi.xlsx'
    file_name = file_name.replace(substring_to_remove, '')
    merged_df['File_Name'] = file_name
    split_columns = merged_df['File_Name'].str.split('_', expand=True)
    split_columns.columns = [f'Part_{i+1}' for i in range(split_columns.shape[1])]
    # Remove 'Part_6' column if it exists
    split_columns = split_columns.drop(columns=['Part_6'])
    new_column_names = {
        'Part_1': 'Genus',
        'Part_2': 'Species',
        'Part_3': 'Culture_Collection',
        'Part_4': 'Collection_ID',
        'Part_5': 'Concentration',
        'Part_7': 'Replicate'
    }
    
    split_columns = split_columns.rename(columns=new_column_names)
    merged_df = pd.concat([merged_df, split_columns], axis=1)
    columns_to_merge = ['Genus', 'Species', 'Culture_Collection']
    merged_df['Merged_Column'] = merged_df[columns_to_merge].apply(lambda row: '_'.join(row.values.astype(str)), axis=1)
    columns_to_merge = ['Merged_Column', 'Collection_ID']
    merged_df['Merged_Column'] = merged_df[columns_to_merge].apply(lambda row: ''.join(row.values.astype(str)), axis=1)
    merged_df = merged_df.drop(columns=['File_Name'])
    desired_order = ['Basic_Stats', 'Wavelengths', 
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration', 'Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15'] + list(merged_df.columns.difference(['Basic_Stats', 'Wavelengths', 
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration', 'Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15']))
    merged_df = merged_df[desired_order]
    pivot_df = merged_df.pivot(index=['Merged_Column', 'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 'Concentration', 'Replicate'], columns='Wavelengths', values='Mean_ROI')
    # Reset the index to flatten the DataFrame
    pivot_df = pivot_df.reset_index()
    compiled_raw_mean = pd.concat([compiled_raw_mean, pivot_df], ignore_index=True)
print(compiled_raw_mean)

# Export compiled genus_species raw mean data to xlsx

basename_folders = []
for path in main_paths:
    normalized_path = os.path.normpath(path)
    basename_folder = os.path.basename(normalized_path)
    basename_folders.append(basename_folder)

for basename_folder, path in zip(basename_folders, main_paths):
    subset_df = compiled_raw_mean[compiled_raw_mean['Merged_Column'].isin([basename_folder])]
    if not subset_df.empty:
        output_path = os.path.join(path, f'{basename_folder}_Compiled_Raw_Mean.xlsx')
        subset_df.to_excel(output_path, index=False)
        print(f'Saved {output_path}')
    else:
        print(f'No data found for {basename_folder}')

# Generate smoothed data for each genus_species

smoothed_folders = []
for xlsx_file in xlsx_files:
    smoothed_path = os.path.dirname(xlsx_file)
    xlsx_file_name = os.path.basename(xlsx_file)
    smoothed_path = os.path.dirname(smoothed_path)
    cleaned_xlsx_files = xlsx_file_name.replace('-roi.xlsx', '-smoothed.xlsx')
    smoothed_folders.append(os.path.join(smoothed_path, 'Extracted_ROIs_Smoothed/',cleaned_xlsx_files))
    
smoothed_data = []
for i in range(len(formatted_file_contents)):
    smooth_mean = formatted_file_contents[i]
    merged_df = pd.concat([df_wavelengths,smooth_mean], axis=1)
    file_name = os.path.basename(xlsx_files[i])
    substring_to_remove = '-roi.xlsx'
    file_name = file_name.replace(substring_to_remove, '')
    merged_df['File_Name'] = file_name
    split_columns = merged_df['File_Name'].str.split('_', expand=True)
    split_columns.columns = [f'Part_{i+1}' for i in range(split_columns.shape[1])]
    # Remove 'Part_6' column if it exists
    split_columns = split_columns.drop(columns=['Part_6'])
    new_column_names = {
        'Part_1': 'Genus',
        'Part_2': 'Species',
        'Part_3': 'Culture_Collection',
        'Part_4': 'Collection_ID',
        'Part_5': 'Concentration',
        'Part_7': 'Replicate'
    }
    split_columns = split_columns.rename(columns=new_column_names)
    merged_df = pd.concat([merged_df, split_columns], axis=1)
    merged_df = merged_df.drop(columns=['File_Name'])
    desired_order = ['Basic_Stats', 'Wavelengths', 
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration', 'Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15'] + list(merged_df.columns.difference(['Basic_Stats', 'Wavelengths', 
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration', 'Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15']))
    merged_df = merged_df[desired_order]
    print(merged_df)
    meta_data = merged_df.iloc[:, 0:8]
    wma_columns = pd.DataFrame()
    for n in range(8, len(merged_df.columns) - 1):
        column_name = merged_df.columns[n]
        separated_column = merged_df.iloc[:, n]
        separated_column = separated_column.to_numpy()

        # Initialize wma with NaN
        wma = pd.DataFrame([np.nan] * len(separated_column)).astype(float)

        for j in range(1, len(separated_column) - 1):
            wma_output = ((separated_column[j-1]*0.2) + (separated_column[j]*0.6) + (separated_column[j+1]*0.2)).astype(float)
            wma.iloc[j] = wma_output
        
        # Rename the column in wma
        wma.columns = [column_name]

        # Concatenate the new column to wma_columns
        wma_columns = pd.concat([wma_columns, wma], axis=1)
    mean_wma_columns = pd.DataFrame(wma_columns.mean(axis=1), columns=['Smoothed_Mean'])
    wma_columns = pd.concat([meta_data, wma_columns, mean_wma_columns], axis=1)
    print(wma_columns)

    # Export data to xlsx files in appropriate directories

    wma_columns.to_excel(smoothed_folders[i], index=False)

    # Append the smoothed data to the smoothed_data list
    smoothed_data.append(wma_columns)

# Generate compiled smoothed data for each genus_species

compiled_smoothed = pd.DataFrame()
for i in range(len(smoothed_data)):
    merged_df = smoothed_data[i]
    merged_df['Genus_Species'] = merged_df[['Genus', 'Species']].apply(lambda row: '_'.join(row.values.astype(str)), axis=1)
    merged_df['Culture_ID'] = merged_df[['Culture_Collection', 'Collection_ID']].apply(lambda row: ''.join(row.values.astype(str)), axis=1)
    merged_df['Merged_Column'] = merged_df[['Genus_Species', 'Culture_ID']].apply(lambda row: '_'.join(row.values.astype(str)), axis=1)
    merged_df = merged_df.drop(columns=['Genus_Species','Culture_ID'])

    desired_order = ['Basic_Stats', 'Wavelengths',
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration', 'Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15'] + list(merged_df.columns.difference([
        'Basic_Stats', 'Wavelengths',
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration','Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15']))
    merged_df = merged_df[desired_order]
    pivot_df = merged_df.pivot(index=['Merged_Column','Genus', 'Species', 'Culture_Collection', 'Collection_ID', 'Concentration', 'Replicate'], columns='Wavelengths', values='Smoothed_Mean')
    # Reset the index to flatten the DataFrame
    pivot_df = pivot_df.reset_index()
    compiled_smoothed = pd.concat([compiled_smoothed, pivot_df], ignore_index=True)
print(compiled_smoothed)

basename_folders = []
for path in main_paths:
    normalized_path = os.path.normpath(path)
    basename_folder = os.path.basename(normalized_path)
    basename_folders.append(basename_folder)

for basename_folder, path in zip(basename_folders, main_paths):
    subset_df = compiled_smoothed[compiled_smoothed['Merged_Column'].isin([basename_folder])]
    if not subset_df.empty:
        output_path = os.path.join(path, f'{basename_folder}_Compiled_Smoothed_Mean.xlsx')
        subset_df.to_excel(output_path, index=False)
        print(f'Saved {output_path}')
    else:
        print(f'No data found for {basename_folder}')

#______________________________________________________________________________________________________________________________________________________________________#

# Create folders for normalized, 1st, and 2nd derivative data

norm_index = 'Extracted_ROIs_Normalized/'

norm_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    norm_paths.append(os.path.join(formatted_path, genus_species, norm_index))
    print(norm_paths)

for norm_path in norm_paths:
    os.makedirs(norm_path, exist_ok=True)

first_index = 'Extracted_ROIs_1st_Derivative/'

first_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    first_paths.append(os.path.join(formatted_path, genus_species, first_index))
    print(first_paths)

for first_path in first_paths:
    os.makedirs(first_path, exist_ok=True)

second_index = 'Extracted_ROIs_2nd_Derivative/'

second_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    second_paths.append(os.path.join(formatted_path, genus_species, second_index))
    print(second_paths)

for second_path in second_paths:
    os.makedirs(second_path, exist_ok=True)

# Generate normalized data for each genus_species

norm_folders = []
for xlsx_file in xlsx_files:
    norm_path = os.path.dirname(xlsx_file)
    xlsx_file_name = os.path.basename(xlsx_file)
    norm_path = os.path.dirname(norm_path)
    cleaned_xlsx_files = xlsx_file_name.replace('-roi.xlsx', '-normalized.xlsx')
    norm_folders.append(os.path.join(norm_path, 'Extracted_ROIs_Normalized/',cleaned_xlsx_files))

norm_data = []
for h in range(len(smoothed_data)):
    subset_smoothed = smoothed_data[h]
    subset_smoothed = subset_smoothed.drop(columns=['Genus_Species', 'Culture_ID','Smoothed_Mean'])
    meta_data = subset_smoothed.iloc[:, 0:8]
    file_name = subset_smoothed.iloc[:, 23]
    max_subset_data = subset_smoothed[(subset_smoothed['Wavelengths'] >= 700) & (subset_smoothed['Wavelengths'] <= 730)]
    normalized_columns = pd.DataFrame()
    for j in range(8, len(subset_smoothed.columns) - 1):
        column_name = subset_smoothed.columns[j]
        separated_column = subset_smoothed.iloc[:, j]
        separated_column = separated_column.to_numpy()
        max_data_column = max_subset_data.iloc[:, j]
        max_value = max(max_data_column)
        normalized = pd.DataFrame([np.nan] * len(separated_column)).astype(float)
        for k in range(1, len(separated_column)-1):
            normalized_output = (separated_column[k] / max_value).astype(float)
            normalized.iloc[k] = normalized_output
        normalized.columns = [column_name]
        normalized_columns = pd.concat([normalized_columns, normalized], axis=1)
    mean_norm_columns = pd.DataFrame(normalized_columns.mean(axis=1), columns=['Normalized_Mean'])
    normalized_columns = pd.concat([file_name, meta_data, normalized_columns, mean_norm_columns], axis=1)
    normalized_columns.to_excel(norm_folders[h], index=False)
    norm_data.append(normalized_columns)

# Generate compiled normalized data for each genus_species

compiled_normalized = pd.DataFrame()
for i in range(len(norm_data)):
    merged_df = norm_data[i]
    desired_order = ['Basic_Stats', 'Wavelengths',
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration', 'Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15'] + list(merged_df.columns.difference([
        'Basic_Stats', 'Wavelengths',
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration','Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15']))
    merged_df = merged_df[desired_order]
    pivot_df = merged_df.pivot(index=['Merged_Column','Genus', 'Species', 'Culture_Collection', 'Collection_ID', 'Concentration', 'Replicate'], columns='Wavelengths', values='Normalized_Mean')
    # Reset the index to flatten the DataFrame
    pivot_df = pivot_df.reset_index()
    compiled_normalized = pd.concat([compiled_normalized, pivot_df], ignore_index=True)
print(compiled_normalized)

basename_folders = []
for path in main_paths:
    normalized_path = os.path.normpath(path)
    basename_folder = os.path.basename(normalized_path)
    basename_folders.append(basename_folder)

for basename_folder, path in zip(basename_folders, main_paths):
    subset_df = compiled_smoothed[compiled_smoothed['Merged_Column'].isin([basename_folder])]
    if not subset_df.empty:
        output_path = os.path.join(path, f'{basename_folder}_Compiled_Normalized_Mean.xlsx')
        subset_df.to_excel(output_path, index=False)
        print(f'Saved {output_path}')
    else:
        print(f'No data found for {basename_folder}')


# Generate 1st derivative data for each genus_species

first_folders = []
for xlsx_file in xlsx_files:
    first_path = os.path.dirname(xlsx_file)
    xlsx_file_name = os.path.basename(xlsx_file)
    first_path = os.path.dirname(first_path)
    cleaned_xlsx_files = xlsx_file_name.replace('-roi.xlsx', '-1st_derivative.xlsx')
    first_folders.append(os.path.join(first_path, 'Extracted_ROIs_1st_Derivative/',cleaned_xlsx_files))

first_data = []
for h in range(len(norm_data)):
    subset_norm = norm_data[h]
    subset_norm = subset_norm.drop(columns=['Normalized_Mean'])
    meta_data = subset_norm.iloc[:, 0:9]
    first_columns = pd.DataFrame()
    for j in range(9, len(subset_norm.columns)):
        column_name = subset_norm.columns[j]
        separated_norm = subset_norm.iloc[:, j]
        derivative_1 = pd.DataFrame([np.nan] * len(separated_norm)).astype(float)
        for k in range(2, len(separated_norm)-1):
            first_output = ((separated_norm[k]-separated_norm[k-1])/2.7165).astype(float)
            derivative_1.iloc[k] = first_output
        derivative_1.columns = [column_name]
        first_columns = pd.concat([first_columns, derivative_1], axis=1)
    mean_first_columns = pd.DataFrame(first_columns.mean(axis=1), columns=['Derivative_1_Mean'])
    first_columns = pd.concat([meta_data, first_columns, mean_first_columns], axis=1)
    first_columns.to_excel(first_folders[h], index=False)
    first_data.append(first_columns)

# Generate compiled 1st derivative data for each genus_species

compiled_first = pd.DataFrame()
for i in range(len(first_data)):
    merged_df = first_data[i]
    desired_order = ['Basic_Stats', 'Wavelengths',
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration', 'Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15'] + list(merged_df.columns.difference([
        'Basic_Stats', 'Wavelengths',
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration','Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15']))
    merged_df = merged_df[desired_order]
    pivot_df = merged_df.pivot(index=['Merged_Column','Genus', 'Species', 'Culture_Collection', 'Collection_ID', 'Concentration', 'Replicate'], columns='Wavelengths', values='Derivative_1_Mean')
    # Reset the index to flatten the DataFrame
    pivot_df = pivot_df.reset_index()
    compiled_first = pd.concat([compiled_first, pivot_df], ignore_index=True)
print(compiled_first)

basename_folders = []
for path in main_paths:
    normalized_path = os.path.normpath(path)
    basename_folder = os.path.basename(normalized_path)
    basename_folders.append(basename_folder)

for basename_folder, path in zip(basename_folders, main_paths):
    subset_df = compiled_first[compiled_first['Merged_Column'].isin([basename_folder])]
    if not subset_df.empty:
        output_path = os.path.join(path, f'{basename_folder}_Compiled_1st_Derivative_Mean.xlsx')
        subset_df.to_excel(output_path, index=False)
        print(f'Saved {output_path}')
    else:
        print(f'No data found for {basename_folder}')

# Generate 2nd derivative data for each genus_species

second_folders = []
for xlsx_file in xlsx_files:
    second_path = os.path.dirname(xlsx_file)
    xlsx_file_name = os.path.basename(xlsx_file)
    second_path = os.path.dirname(second_path)
    cleaned_xlsx_files = xlsx_file_name.replace('-roi.xlsx', '-2nd_derivative.xlsx')
    second_folders.append(os.path.join(second_path, 'Extracted_ROIs_2nd_Derivative/',cleaned_xlsx_files))

second_data = []
for h in range(len(first_data)):
    subset_first = first_data[h]
    subset_first = subset_first.drop(columns=['Derivative_1_Mean'])
    meta_data = subset_first.iloc[:, 0:9]
    second_columns = pd.DataFrame()
    for j in range(9, len(subset_first.columns)):
        column_name = subset_first.columns[j]
        separated_first = subset_first.iloc[:, j]
        derivative_2 = pd.DataFrame([np.nan] * len(separated_first)).astype(float)
        for k in range(3, len(separated_first)-1):
            second_output = ((separated_first[k]-separated_first[k-1])/2.7165).astype(float)
            derivative_2.iloc[k] = second_output
        derivative_2.columns = [column_name]
        second_columns = pd.concat([second_columns, derivative_2], axis=1)
    mean_second_columns = pd.DataFrame(second_columns.mean(axis=1), columns=['Derivative_2_Mean'])
    second_columns = pd.concat([meta_data, second_columns, mean_second_columns], axis=1)
    second_columns.to_excel(second_folders[h], index=False)
    second_data.append(second_columns)

# Generate compiled 2nd derivative data for each genus_species

compiled_second = pd.DataFrame()
for i in range(len(second_data)):
    merged_df = second_data[i]
    desired_order = ['Basic_Stats', 'Wavelengths',
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration', 'Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15'] + list(merged_df.columns.difference([
        'Basic_Stats', 'Wavelengths',
        'Merged_Column',
        'Genus', 'Species', 'Culture_Collection', 'Collection_ID', 
        'Concentration','Replicate',
        'ROI_1','ROI_2','ROI_3','ROI_4','ROI_5',
        'ROI_6','ROI_7','ROI_8','ROI_9','ROI_10',
        'ROI_11','ROI_12','ROI_13','ROI_14','ROI_15']))
    merged_df = merged_df[desired_order]
    pivot_df = merged_df.pivot(index=['Merged_Column','Genus', 'Species', 'Culture_Collection', 'Collection_ID', 'Concentration', 'Replicate'], columns='Wavelengths', values='Derivative_2_Mean')
    # Reset the index to flatten the DataFrame
    pivot_df = pivot_df.reset_index()
    compiled_second = pd.concat([compiled_second, pivot_df], ignore_index=True)
print(compiled_second)

basename_folders = []
for path in main_paths:
    normalized_path = os.path.normpath(path)
    basename_folder = os.path.basename(normalized_path)
    basename_folders.append(basename_folder)

for basename_folder, path in zip(basename_folders, main_paths):
    subset_df = compiled_second[compiled_second['Merged_Column'].isin([basename_folder])]
    if not subset_df.empty:
        output_path = os.path.join(path, f'{basename_folder}_Compiled_2nd_Derivative_Mean.xlsx')
        subset_df.to_excel(output_path, index=False)
        print(f'Saved {output_path}')
    else:
        print(f'No data found for {basename_folder}')

#______________________________________________________________________________________________________________________________________________________________________#

# Generate figures for each genus_species

smoothed_index = 'Smoothed_ROI_Figures/'
normal_index = 'Normalized_ROI_Figures/'
first_index = '1st_Derivative_ROI_Figures/'
second_index = '2nd_Derivative_ROI_Figures/'

smoothed_metric_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    smoothed_metric_paths.append(os.path.join(metrics_path, genus_species, smoothed_index))
    print(smoothed_metric_paths)

for smoothed_metric_path in smoothed_metric_paths:
    os.makedirs(smoothed_metric_path, exist_ok=True)

normal_metric_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    normal_metric_paths.append(os.path.join(metrics_path, genus_species, normal_index))
    print(normal_metric_paths)

for normal_metric_path in normal_metric_paths:
    os.makedirs(normal_metric_path, exist_ok=True)

first_metric_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    first_metric_paths.append(os.path.join(metrics_path, genus_species, first_index))
    print(first_metric_paths)

for first_metric_path in first_metric_paths:
    os.makedirs(first_metric_path, exist_ok=True)

second_metric_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    second_metric_paths.append(os.path.join(metrics_path, genus_species, second_index))
    print(second_metric_paths)

for second_metric_path in second_metric_paths:
    os.makedirs(second_metric_path, exist_ok=True)

# Generate figures for smoothed data

fig_save_paths = []
raw_index = 'RAW_ROI_Figures/'
for genus_species in genus_species_data['File_Path_Name']:
    fig_save_paths.append(os.path.join(metrics_path, genus_species, raw_index))
    print(fig_save_paths)

png_files =[]
for fig_save_path in fig_save_paths:
    for item in os.listdir(fig_save_path):
        if item.endswith('.png'):
            png_files.append(os.path.join(fig_save_path, item))

smoothed_fig_save_paths = []
for png_file in png_files:
    smoothed_png_path = os.path.dirname(png_file)
    smoothed_png_path = os.path.dirname(smoothed_png_path)
    png_file_name = os.path.basename(png_file)
    cleaned_png_files = png_file_name.replace('-roi.png', '_smoothed.png')
    smoothed_fig_save_paths.append(os.path.join(smoothed_png_path,smoothed_index,cleaned_png_files))

for g in range(len(smoothed_fig_save_paths)):
    # Assuming roi_files is a list of DataFrames and roi_files[0] is the DataFrame of interest
    df = smoothed_data[g]

    # Columns to plot
    roi_columns = [f'ROI_{i}' for i in range(1, 16)]
    basic_stats_column = 'Wavelengths'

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

    plt.savefig(smoothed_fig_save_paths[g], dpi=300)
    plt.close()

# Generate figures for normalized data

norm_fig_save_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    norm_fig_save_paths.append(os.path.join(metrics_path, genus_species, normal_index))
    print(norm_fig_save_paths)

png_files =[]
for fig_save_path in fig_save_paths:
    for item in os.listdir(fig_save_path):
        if item.endswith('.png'):
            png_files.append(os.path.join(fig_save_path, item))

norm_fig_save_paths = []
for png_file in png_files:
    normed_png_path = os.path.dirname(png_file)
    normed_png_path = os.path.dirname(normed_png_path)
    png_file_name = os.path.basename(png_file)
    cleaned_png_files = png_file_name.replace('-roi.png', '_normalized.png')
    norm_fig_save_paths.append(os.path.join(normed_png_path,normal_index,cleaned_png_files))

for g in range(len(norm_fig_save_paths)):
    # Assuming roi_files is a list of DataFrames and roi_files[0] is the DataFrame of interest
    df = norm_data[g]

    # Columns to plot
    roi_columns = [f'ROI_{i}' for i in range(1, 16)]
    basic_stats_column = 'Wavelengths'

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

    plt.savefig(norm_fig_save_paths[g], dpi=300)
    plt.close()

# Generate figures for 1st derivative data

first_fig_save_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    first_fig_save_paths.append(os.path.join(metrics_path, genus_species, first_index))
    print(first_fig_save_paths)

png_files =[]
for fig_save_path in fig_save_paths:
    for item in os.listdir(fig_save_path):
        if item.endswith('.png'):
            png_files.append(os.path.join(fig_save_path, item))

first_fig_save_paths = []
for png_file in png_files:
    first_png_path = os.path.dirname(png_file)
    first_png_path = os.path.dirname(first_png_path)
    png_file_name = os.path.basename(png_file)
    cleaned_png_files = png_file_name.replace('-roi.png', '_1st_derivative.png')
    first_fig_save_paths.append(os.path.join(first_png_path,first_index,cleaned_png_files))

for g in range(len(first_fig_save_paths)):
    # Assuming roi_files is a list of DataFrames and roi_files[0] is the DataFrame of interest
    df = first_data[g]

    # Columns to plot
    roi_columns = [f'ROI_{i}' for i in range(1, 16)]
    basic_stats_column = 'Wavelengths'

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

    plt.savefig(first_fig_save_paths[g], dpi=300)
    plt.close()

# Generate figures for 2nd derivative data

second_fig_save_paths = []
for genus_species in genus_species_data['File_Path_Name']:
    second_fig_save_paths.append(os.path.join(metrics_path, genus_species, second_index))
    print(second_fig_save_paths)

png_files =[]
for fig_save_path in fig_save_paths:
    for item in os.listdir(fig_save_path):
        if item.endswith('.png'):
            png_files.append(os.path.join(fig_save_path, item))

second_fig_save_paths = []
for png_file in png_files:
    second_png_path = os.path.dirname(png_file)
    second_png_path = os.path.dirname(second_png_path)
    png_file_name = os.path.basename(png_file)
    cleaned_png_files = png_file_name.replace('-roi.png', '_2nd_derivative.png')
    second_fig_save_paths.append(os.path.join(second_png_path,second_index,cleaned_png_files))

for g in range(len(second_fig_save_paths)):
    # Assuming roi_files is a list of DataFrames and roi_files[0] is the DataFrame of interest
    df = second_data[g]

    # Columns to plot
    roi_columns = [f'ROI_{i}' for i in range(1, 16)]
    basic_stats_column = 'Wavelengths'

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

    plt.savefig(second_fig_save_paths[g], dpi=300)
    plt.close()