"""
Hyperspectral Data Processing Pipeline

This script automates the processing of hyperspectral data from raw CSV files through 
multiple stages of transformation:
1. Raw data organization and visualization
2. Smoothed data (weighted moving average)
3. Normalized data
4. First derivative data
5. Second derivative data

For each stage, it:
- Creates appropriately structured output directories
- Processes the data with the defined transformation
- Generates summary statistics (mean, std dev, min, max)
- Produces visualizations
- Exports results to CSV files and Excel summary sheets

Author: Tyler E. Harman
Version: 1.0
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend that doesn't require X server
import matplotlib.pyplot as plt
import openpyxl as px
import os
import argparse
import re
from pathlib import Path
from tqdm import tqdm
from joblib import Parallel, delayed

parser = argparse.ArgumentParser(description='Hyperspectral Data Processing Pipeline')
parser.add_argument('--force', action='store_true', 
                    help='Force reprocessing even if output files already exist')
parser.add_argument('--raw-path', type=str, default='../Hyperspec_Automated_Data/Raw_Data/',
                    help='Path to the raw data directory (default: %(default)s)')
parser.add_argument('--processed-path', type=str, default='../Hyperspec_Automated_Data/Processed_Data/',
                    help='Path to the processed data directory (default: %(default)s)')
parser.add_argument('--convert-bands', action='store_true',
                    help='Convert band indices to wavelengths when data contains band numbers without wavelengths')
parser.add_argument('--start-wavelength', type=float, default=400.0,
                    help='Starting wavelength in nm for band conversion (default: %(default)s)')
parser.add_argument('--wavelength-step', type=float, default=2.7165,
                    help='Wavelength step size in nm for band conversion (default: %(default)s)')
args = parser.parse_args()

# Use the provided paths from command line arguments
raw_file_path = args.raw_path
processed_file_path = args.processed_path

# Ensure paths end with a slash for consistency
if not raw_file_path.endswith('/') and not raw_file_path.endswith('\\'):
    raw_file_path += '/'
if not processed_file_path.endswith('/') and not processed_file_path.endswith('\\'):
    processed_file_path += '/'

def collect_csv_files_pathlib(parent_folder):
    """
    Collects all CSV files from a parent folder and its subdirectories using pathlib.
    
    Args:
        parent_folder (str): Path to the parent directory
        
    Returns:
        list: List of Path objects pointing to all CSV files found
    """
    parent_path = Path(parent_folder)
    
    # Verify the directory exists
    if not parent_path.exists():
        print(f"Warning: Directory not found: {parent_folder}")
        print("Please check that the path exists and is accessible.")
        
        # Try to check if parent directories exist
        parent_dirs = list(parent_path.parents)
        for i, parent_dir in enumerate(parent_dirs):
            print(f"Checking parent directory {i}: {parent_dir} - Exists: {parent_dir.exists()}")
            if parent_dir.exists():
                print(f"First existing parent directory: {parent_dir}")
                print(f"Try listing contents of this directory to find the correct path:")
                try:
                    contents = list(parent_dir.iterdir())
                    print(f"Contents ({len(contents)} items):")
                    for item in contents[:10]:  # Show first 10 items
                        print(f"  {'Directory' if item.is_dir() else 'File'}: {item.name}")
                    if len(contents) > 10:
                        print(f"  ... and {len(contents) - 10} more items")
                except PermissionError:
                    print(f"  Permission denied when trying to list contents of {parent_dir}")
                break
        
        return []
    
    # This recursively finds all CSV files (case insensitive)
    csv_files = []
    for pattern in ['**/*.csv', '**/*.CSV']:
        csv_files.extend(list(parent_path.glob(pattern)))
    
    # Remove duplicates that can occur on case-insensitive filesystems
    # Convert to set of absolute paths (as strings) to remove duplicates
    unique_files = list(set(str(f.resolve()) for f in csv_files))
    csv_files = [Path(f) for f in unique_files]
    
    print(f"Found {len(csv_files)} CSV files in {parent_folder}")
    if len(csv_files) > 0:
        print(f"Example CSV files: {[str(f) for f in csv_files[:3]]}")
    else:
        # Check what files/folders do exist
        top_level_items = list(parent_path.iterdir())
        print(f"Directory contains {len(top_level_items)} items:")
        for item in top_level_items[:5]:
            print(f"  {'Directory' if item.is_dir() else 'File'}: {item.name}")
            
            # If it's a directory, show contents
            if item.is_dir():
                try:
                    sub_items = list(item.iterdir())
                    print(f"    Contains {len(sub_items)} items")
                    for sub_item in sub_items[:3]:
                        print(f"    {'Directory' if sub_item.is_dir() else 'File'}: {sub_item.name}")
                except PermissionError:
                    print(f"    Permission denied when trying to list contents")
    
    return csv_files

all_csv_files = collect_csv_files_pathlib(raw_file_path)

for file in all_csv_files:
    print(file)

formatted_file_contents = []
for all_csv_file in all_csv_files:
    df = pd.read_csv(all_csv_file)
    df = df.iloc[:, 2:] # Skip the first two columns
    formatted_file_contents.append(df)

def check_file_exists(file_path):
    """
    Check if a file already exists and determine if processing can be skipped.
    
    Args:
        file_path (Path or str): Path to the file to check
        
    Returns:
        bool: True if file exists and processing can be skipped, False otherwise
    """
    if args.force:
        return False  # Always process if force flag is set
    
    if os.path.isfile(file_path):
        print(f"File already exists: {file_path}")
        return True
    return False

def clean_file_name(file_name):
    """
    Clean up file name by removing unwanted suffixes.
    
    Args:
        file_name (str): Original file name
        
    Returns:
        str: Cleaned file name
    """
    # Remove _cropped_spectral if it exists
    file_name = file_name.replace('_cropped_spectral', '')
    # Remove -cropped-spectral if it exists 
    file_name = file_name.replace('-cropped-spectral', '')
    return file_name

def convert_band_to_wavelength(band_index, start_wavelength=400.0, step_size=2.7165):
    """
    Convert band index to wavelength.
    
    Args:
        band_index (int): Band number (0-based from band labels like band_0, band_1, etc.)
        start_wavelength (float): Starting wavelength in nm
        step_size (float): Wavelength increment per band
        
    Returns:
        str: Wavelength in nm with 'nm' suffix, formatted to 4 decimal places
    """
    # band_index is already 0-based (e.g., band_0 -> index 0, band_1 -> index 1, etc.)
    # Use the index directly for calculation
    zero_based_index = max(0, band_index)  # Ensure non-negative
    
    wavelength = start_wavelength + (zero_based_index * step_size)
    return f"{wavelength:.4f}nm"

#___________________________________________________________________________________________#

# Create raw data formats

"""
Raw Data Processing Section

This section:
1. Processes each raw CSV file
2. Extracts metadata from filenames
3. Reorients data and applies consistent naming
4. Calculates statistics and saves raw data
5. Generates visualizations of raw data
"""

compiled_raw_mean = []
main_data_df = []
for i in range(len(formatted_file_contents)):
    raw_mean = formatted_file_contents[i]
    file_name = os.path.basename(all_csv_files[i])
    substring_to_remove = '.csv'
    file_name = file_name.replace(substring_to_remove, '')

    # Clean up the file name by removing suffixes like _cropped_spectral
    file_name = clean_file_name(file_name)

    # Reorient the DataFrame
    raw_mean = raw_mean.transpose()

    # Clean up wavelength values in the index - remove "band_#_" prefix
    if raw_mean.index.dtype == 'object':  # Only process if index contains strings
        # Extract wavelength values using regex
        new_index = []
        seen_wavelengths = set()  # Track wavelengths to avoid duplicates
        
        for idx in raw_mean.index:
            if isinstance(idx, str) and 'band_' in idx:
                # Check if this is a format with wavelengths (e.g., "band_167_749.8nm")
                match = re.search(r'band_\d+_(.+)', idx)
                if match:
                    # Existing format with wavelengths - extract the wavelength part
                    wavelength = match.group(1)
                    if wavelength not in seen_wavelengths:
                        new_index.append(wavelength)
                        seen_wavelengths.add(wavelength)
                    else:
                        # If duplicate, create a unique identifier
                        counter = 1
                        unique_wavelength = f"{wavelength}_dup{counter}"
                        while unique_wavelength in seen_wavelengths:
                            counter += 1
                            unique_wavelength = f"{wavelength}_dup{counter}"
                        new_index.append(unique_wavelength)
                        seen_wavelengths.add(unique_wavelength)
                else:
                    # Check if this is a simple band format (e.g., "band_1", "band_167")
                    simple_match = re.search(r'band_(\d+)$', idx)
                    if simple_match and args.convert_bands:
                        # Convert band number to wavelength
                        band_num = int(simple_match.group(1))
                        wavelength = convert_band_to_wavelength(band_num, args.start_wavelength, args.wavelength_step)
                        
                        # Debug print to help diagnose duplication (now checking for 4-decimal format)
                        if "380.5" in wavelength or wavelength.startswith("380."):
                            print(f"DEBUG: Converting {idx} (band_num={band_num}) -> {wavelength}")
                        
                        if wavelength not in seen_wavelengths:
                            new_index.append(wavelength)
                            seen_wavelengths.add(wavelength)
                        else:
                            print(f"WARNING: Duplicate wavelength detected: {wavelength} from {idx}")
                            # If duplicate, create a unique identifier
                            counter = 1
                            unique_wavelength = f"{wavelength}_dup{counter}"
                            while unique_wavelength in seen_wavelengths:
                                counter += 1
                                unique_wavelength = f"{wavelength}_dup{counter}"
                            new_index.append(unique_wavelength)
                            seen_wavelengths.add(unique_wavelength)
                    else:
                        # Keep original if no conversion requested or doesn't match pattern
                        original = idx
                        if original not in seen_wavelengths:
                            new_index.append(original)
                            seen_wavelengths.add(original)
                        else:
                            # If duplicate, create a unique identifier
                            counter = 1
                            unique_original = f"{original}_dup{counter}"
                            while unique_original in seen_wavelengths:
                                counter += 1
                                unique_original = f"{original}_dup{counter}"
                            new_index.append(unique_original)
                            seen_wavelengths.add(unique_original)
            else:
                original = idx
                if original not in seen_wavelengths:
                    new_index.append(original)
                    seen_wavelengths.add(original)
                else:
                    # If duplicate, create a unique identifier
                    counter = 1
                    unique_original = f"{original}_dup{counter}"
                    while unique_original in seen_wavelengths:
                        counter += 1
                        unique_original = f"{original}_dup{counter}"
                    new_index.append(unique_original)
                    seen_wavelengths.add(unique_original)
        
        # Set the cleaned values as the new index
        raw_mean.index = new_index

    raw_mean.index.name = 'Wavelengths'
    raw_mean['File_Name'] = file_name

    # First replace all hyphens with underscores for consistency
    file_name_processed = raw_mean['File_Name'].str.replace('-', '_')
    raw_mean['File_Name'] = file_name_processed

    # Then split on underscores
    split_columns = file_name_processed.str.split('_', expand=True)
    split_columns.columns = [f'Part_{i+1}' for i in range(split_columns.shape[1])]

    # Map columns to their expected meanings, with more flexible column handling
    max_cols = split_columns.shape[1]
    new_column_names = {}

    # Only rename columns that exist
    if max_cols >= 1:
        new_column_names['Part_1'] = 'Genus'
    if max_cols >= 2:
        new_column_names['Part_2'] = 'Species'  
    if max_cols >= 3:
        new_column_names['Part_3'] = 'Date'
    if max_cols >= 4:
        new_column_names['Part_4'] = 'Replicate'
    if max_cols >= 5:
        new_column_names['Part_5'] = 'Concentration'

    # Rename only the columns that exist
    split_columns = split_columns.rename(columns=new_column_names)

    # Add default values for any missing columns
    required_columns = ['Genus', 'Species', 'Date', 'Replicate', 'Concentration']
    for col in required_columns:
        if col not in split_columns.columns:
            split_columns[col] = 'Unknown'

    # Continue with the rest of your code
    merged_df = pd.concat([raw_mean, split_columns], axis=1)

    # Try/except block to handle potential errors in column merging
    try:
        columns_to_merge = ['Genus', 'Species', 'Date']
        merged_df['Merged_Column'] = merged_df[columns_to_merge].apply(
            lambda row: '_'.join(str(val) for val in row.values if pd.notna(val)), axis=1)

        columns_to_merge = ['Merged_Column', 'Concentration', 'Replicate']
        merged_df['Merged_Column'] = merged_df[columns_to_merge].apply(
            lambda row: '_'.join(str(val) for val in row.values if pd.notna(val)), axis=1)
    except Exception as e:
        print(f"Warning: Error in column merging for file {file_name}: {e}")
        # Create a fallback merged column using the original filename
        merged_df['Merged_Column'] = file_name
        
    merged_df = merged_df.drop(columns=['File_Name'])
    desired_order = ['Wavelengths', 
        'Merged_Column',
        'Genus', 'Species', 'Date', 
        'Concentration', 'Replicate'] + list(merged_df.columns.difference(['Wavelengths', 
        'Merged_Column',
        'Genus', 'Species', 'Date',
        'Concentration', 'Replicate']))
    # Only include columns that actually exist in the DataFrame
    existing_columns = [col for col in desired_order if col in merged_df.columns]
    merged_df = merged_df[existing_columns]
    # First reset the index to make wavelengths a column
    merged_df = merged_df.reset_index()

    # Get a list of all the numeric columns (columns containing spectral data)
    numeric_columns = [col for col in merged_df.columns if isinstance(col, int)]

    # Create a mapping dictionary for column renaming
    # This will rename numeric columns to "Pixel_X" where X is the original column number
    column_mapping = {col: f"Bloom_Pixels_{col}" for col in numeric_columns}

    # Apply the renaming
    merged_df = merged_df.rename(columns=column_mapping)

    # Export data to xlsx files in appropriate directories
    raw_path = Path(raw_file_path)
    processed_path = Path(processed_file_path)

    # Create the main processed folder
    os.makedirs(processed_file_path, exist_ok=True)

    # Extract genus-species from the filename, handling both hyphen and underscore formats
    # Try with hyphens first
    file_name_parts = file_name.split('-')
    if len(file_name_parts) >= 2:
        # Use the first two parts as genus-species
        genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
    else:
        # Try with underscores if hyphen splitting didn't work
        file_name_parts = file_name.split('_')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            # Fallback: just use the genus and species from the dataframe
            genus_species = f"{merged_df['Genus'].iloc[0]}-{merged_df['Species'].iloc[0]}"
            if pd.isna(genus_species) or genus_species == "Unknown-Unknown":
                genus_species = "Unknown_Genus"

    # Create the corresponding directory structure in the processed folder
    genus_species_dir = processed_path / genus_species
    os.makedirs(genus_species_dir, exist_ok=True)

    # Create Raw_Data directory directly under the genus_species directory
    raw_data_dir = genus_species_dir / "Raw_Data"
    os.makedirs(raw_data_dir, exist_ok=True)

    # Generate output file name
    output_file_name = f"{file_name}_raw.csv"
    output_file_path = raw_data_dir / output_file_name

    # Check if file already exists
    if check_file_exists(output_file_path):
        main_data_df.append(merged_df)  # Still add to the main data for subsequent processing
        print(f"Skipping raw file generation for: {file_name}")
        continue

    # Save the processed data
    main_data_df.append(merged_df)
    merged_df.to_csv(output_file_path, index=False)
    print(f"Saved file to: {output_file_path}")

    # Get a list of all the Bloom_Pixels columns
    bloom_pixel_columns = [col for col in merged_df.columns if col.startswith('Bloom_Pixels_')]

    # Calculate mean for each row, but only for the Bloom_Pixels columns
    mean_columns = pd.DataFrame(merged_df[bloom_pixel_columns].mean(axis=1), columns=['Bloom_Pixels_Mean'])

    # Add this mean column to your DataFrame
    merged_df = pd.concat([merged_df, mean_columns], axis=1)

    # Optionally, you can also calculate other statistics
    merged_df['Bloom_Pixels_StdDev'] = merged_df[bloom_pixel_columns].std(axis=1)
    merged_df['Bloom_Pixels_Min'] = merged_df[bloom_pixel_columns].min(axis=1)
    merged_df['Bloom_Pixels_Max'] = merged_df[bloom_pixel_columns].max(axis=1)

    # Create figure showing range and mean
    plt.figure(figsize=(10, 6))
    
    # Plot the shaded range area (min to max)
    plt.fill_between(merged_df['Wavelengths'], 
                    merged_df['Bloom_Pixels_Min'], 
                    merged_df['Bloom_Pixels_Max'],
                    alpha=0.3, color='lightblue', label='Range')
    
    # Plot mean as bold red line
    plt.plot(merged_df['Wavelengths'], merged_df['Bloom_Pixels_Mean'], 
            color='red', linewidth=2, label='Mean')
    
    # Add labels and title
    plt.xlabel('Wavelength (nm)')
    plt.ylabel('Intensity')
    plt.title(f'Spectral Profile: {file_name}')
    plt.legend()
    plt.grid(True, alpha=0.3)

    xtick_positions = merged_df['Wavelengths'][::15]
    plt.xticks(ticks=xtick_positions, rotation=45)

    # Create figures directory if it doesn't exist
    figures_dir = raw_data_dir / "Figures"
    os.makedirs(figures_dir, exist_ok=True)
    
    # Save the figure
    figure_file_name = f"{file_name}_raw_spectral_profile.png"
    figure_path = figures_dir / figure_file_name
    plt.savefig(figure_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved figure to: {figure_path}")

    # Create a summary DataFrame with just the key columns and statistics
    summary_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                  'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                  'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']
    summary_df = merged_df[summary_columns]
    compiled_raw_mean.append(summary_df)

final_compiled_df = pd.concat(compiled_raw_mean, ignore_index=True)

# Combine 'Genus' and 'Species' columns with an underscore
final_compiled_df['Combined_Column'] = final_compiled_df['Genus'] + '_' + final_compiled_df['Species']

#____________________________________________________________________________________________#

"""
Raw Data Summary Section

This section:
1. Groups data by genus/species/culture
2. Creates pivot tables of statistics
3. Exports summary Excel files with multiple sheets
"""

# Get the unique values of Genus/Species

unique_genus_species = final_compiled_df['Combined_Column'].unique()
for i in range(len(unique_genus_species)):
    genus_species_subset = final_compiled_df[final_compiled_df['Combined_Column'] == unique_genus_species[i]]
    genus_species_subset.loc[:, 'Combined2_Column'] = genus_species_subset['Genus'] + '_' + genus_species_subset['Species'] + '_' + genus_species_subset['Date']
    unique_labels = genus_species_subset['Combined2_Column'].unique()
    for label in unique_labels:
        subset =  genus_species_subset[genus_species_subset['Combined2_Column'] == label]

        pixel_mean_dfs = []
        pixel_std_dfs = []
        pixel_min_dfs = []
        pixel_max_dfs = []

        metadata_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 
                       'Date', 'Concentration', 'Replicate']

        # Create subset DataFrames for each statistical measure
        pixel_mean_df = subset[metadata_columns + ['Bloom_Pixels_Mean']]
        pixel_std_df = subset[metadata_columns + ['Bloom_Pixels_StdDev']]
        pixel_min_df = subset[metadata_columns + ['Bloom_Pixels_Min']]
        pixel_max_df = subset[metadata_columns + ['Bloom_Pixels_Max']]

        # Transpose the mean data with wavelengths as column headers
        transposed_mean = pixel_mean_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Mean',
            aggfunc='mean'
        ).reset_index()

        transposed_std = pixel_std_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_StdDev',
            aggfunc='mean'
        ).reset_index()

        transposed_min = pixel_min_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Min',
            aggfunc='mean'
        ).reset_index()

        transposed_max = pixel_max_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Max',
            aggfunc='mean'
        ).reset_index()

        pixel_mean_dfs.append(transposed_mean)
        pixel_std_dfs.append(transposed_std)
        pixel_min_dfs.append(transposed_min)
        pixel_max_dfs.append(transposed_max)

        # Get genus-species with consistent format
        genus_name = subset['Genus'].unique()[0]
        species_name = subset['Species'].unique()[0]
        genus_species = f"{genus_name}-{species_name}"
        if genus_species == "Unknown-Unknown":
            genus_species = "Unknown_Genus"

        # Convert raw_summary_dir to a Path object
        raw_summary_dir = Path(f"{processed_file_path}/{genus_species}")

        # Create the directory if it doesn't exist
        os.makedirs(raw_summary_dir, exist_ok=True)
        summary_name = (f"{subset['Genus'].unique()[0]}_{subset['Species'].unique()[0]}_{subset['Date'].unique()[0]}")
        output_file_name = f"{summary_name}_raw_summary.xlsx"
        output_file_path = raw_summary_dir / output_file_name

        # Check if summary file already exists
        if check_file_exists(output_file_path):
            print(f"Skipping summary file generation: {output_file_name}")
            continue

        # Combine all the individual DataFrames from each list if needed
        combined_mean_df = pd.concat(pixel_mean_dfs, ignore_index=True) if pixel_mean_dfs else pd.DataFrame()
        combined_std_df = pd.concat(pixel_std_dfs, ignore_index=True) if pixel_std_dfs else pd.DataFrame()
        combined_min_df = pd.concat(pixel_min_dfs, ignore_index=True) if pixel_min_dfs else pd.DataFrame()
        combined_max_df = pd.concat(pixel_max_dfs, ignore_index=True) if pixel_max_dfs else pd.DataFrame()

        with pd.ExcelWriter(output_file_path, engine='openpyxl') as writer:
            combined_mean_df.to_excel(writer, sheet_name='Mean', index=False)
            combined_std_df.to_excel(writer, sheet_name='StdDev', index=False)
            combined_min_df.to_excel(writer, sheet_name='Min', index=False)
            combined_max_df.to_excel(writer, sheet_name='Max', index=False)

        print(f"Saved all statistics to: {raw_summary_dir}")

#____________________________________________________________________________________________#

# Function for generating wma data
"""
Smoothed Data Processing Section

This section:
1. Defines functions for WMA (weighted moving average) calculation
2. Processes each dataframe with parallel execution
3. Generates smoothed data files and visualizations
"""

def process_dataframe(df, processed_path):
    """
    Process a single DataFrame with weighted moving average (WMA) smoothing.
    
    The function:
    1. Applies a 3-point WMA with weights [0.2, 0.6, 0.2]
    2. Calculates statistics on the smoothed data
    3. Generates visualizations
    4. Saves the processed data to CSV
    
    Args:
        df (DataFrame): Input DataFrame to process
        processed_path (Path): Base path for output files
        
    Returns:
        dict: Dictionary with summary DataFrame, WMA columns DataFrame, and file path
    """

    # Setup file paths first to check if output already exists
    genus_species = df['Genus'].unique()[0] + "_" + df['Species'].unique()[0]
    culture_id = df['Date'].unique()[0]
    
    # Extract genus-species from the file name, keeping original format
    file_name = df['Merged_Column'].unique()[0]
    file_name_parts = file_name.split('-')
    if len(file_name_parts) >= 2:
        genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
    else:
        file_name_parts = file_name.split('_')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            genus_species = df['Genus'].unique()[0] + "-" + df['Species'].unique()[0]
            if genus_species == "Unknown-Unknown":
                genus_species = "Unknown_Genus"

    # Create directory structure
    genus_species_dir = processed_path / genus_species
    os.makedirs(genus_species_dir, exist_ok=True)
    culture_id_dir = genus_species_dir / "Smoothed_Data"
    os.makedirs(culture_id_dir, exist_ok=True)
    
    file_name = df['Merged_Column'].unique()[0]
    file_name = clean_file_name(file_name)
    output_file_name = f"{file_name}_smoothed.csv"
    output_file_path = culture_id_dir / output_file_name
    
    # Check if file already exists
    if check_file_exists(output_file_path):
        # Return a placeholder with the dataframe to maintain the flow
        meta_data = df.iloc[:, 0:7]
        return {
            'summary_df': df[['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                         'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                         'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']],
            'wma_columns': df,
            'file_path': str(output_file_path),
            'skipped': True
        }

    meta_data = df.iloc[:, 0:7]
    wma_columns = pd.DataFrame()
    
    # Calculate total columns
    total_columns = len(df.columns) - 9
    
    # Process each column (this part remains sequential within each worker)
    for n in range(8, len(df.columns) - 1):
        column_name = df.columns[n]
        separated_column = df.iloc[:, n]
        separated_column = separated_column.to_numpy()

        # Initialize wma with NaN
        wma = pd.DataFrame([np.nan] * len(separated_column)).astype(float)

        # Apply WMA formula
        for j in range(1, len(separated_column) - 1):
            wma_output = ((separated_column[j-1]*0.2) + (separated_column[j]*0.6) + (separated_column[j+1]*0.2)).astype(float)
            wma.iloc[j] = wma_output
        
        # Rename and concatenate
        wma.columns = [column_name]
        wma_columns = pd.concat([wma_columns, wma], axis=1)
    
    # Calculate mean
    mean_wma_columns = pd.DataFrame(wma_columns.mean(axis=1), columns=['Smoothed_Mean'])
    wma_columns = pd.concat([meta_data, wma_columns, mean_wma_columns], axis=1)
    
    # Set up file paths
    genus_species = df['Genus'].unique()[0] + "_" + df['Species'].unique()[0]
    culture_id = df['Date'].unique()[0]
    
    # Extract genus-species from the file name, keeping original format
    file_name = df['Merged_Column'].unique()[0]
    file_name_parts = file_name.split('-')
    if len(file_name_parts) >= 2:
        genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
    else:
        file_name_parts = file_name.split('_')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            genus_species = df['Genus'].unique()[0] + "-" + df['Species'].unique()[0]
            if genus_species == "Unknown-Unknown":
                genus_species = "Unknown_Genus"

    # Create directory structure
    genus_species_dir = processed_path / genus_species
    os.makedirs(genus_species_dir, exist_ok=True)
    culture_id_dir = genus_species_dir / "Smoothed_Data"
    os.makedirs(culture_id_dir, exist_ok=True)
    
    file_name = df['Merged_Column'].unique()[0]
    file_name = clean_file_name(file_name)
    output_file_name = f"{file_name}_smoothed.csv"
    output_file_path = culture_id_dir / output_file_name
    
    # Save to disk
    wma_columns.to_csv(output_file_path, index=False)
    
    # Calculate statistics
    bloom_pixel_columns = [col for col in wma_columns.columns if col.startswith('Bloom_Pixels_')]
    mean_columns = pd.DataFrame(wma_columns[bloom_pixel_columns].mean(axis=1), columns=['Bloom_Pixels_Mean'])
    merged_df = pd.concat([wma_columns, mean_columns], axis=1)
    merged_df['Bloom_Pixels_StdDev'] = merged_df[bloom_pixel_columns].std(axis=1)
    merged_df['Bloom_Pixels_Min'] = merged_df[bloom_pixel_columns].min(axis=1)
    merged_df['Bloom_Pixels_Max'] = merged_df[bloom_pixel_columns].max(axis=1)

    # Create figure showing range and mean
    plt.figure(figsize=(10, 6))
    
    # Plot the shaded range area (min to max)
    plt.fill_between(merged_df['Wavelengths'], 
                    merged_df['Bloom_Pixels_Min'], 
                    merged_df['Bloom_Pixels_Max'],
                    alpha=0.3, color='lightblue', label='Range')
    
    # Plot mean as bold red line
    plt.plot(merged_df['Wavelengths'], merged_df['Bloom_Pixels_Mean'], 
            color='red', linewidth=2, label='Mean')
    
    # Add labels and title
    plt.xlabel('Wavelength (nm)')
    plt.ylabel('Intensity')
    plt.title(f'Spectral Profile: {file_name}')
    plt.legend()
    plt.grid(True, alpha=0.3)

    xtick_positions = merged_df['Wavelengths'][::15]
    plt.xticks(ticks=xtick_positions, rotation=45)

    # Create figures directory if it doesn't exist
    figures_dir = culture_id_dir / "Figures"
    os.makedirs(figures_dir, exist_ok=True)
    
    # Save the figure
    figure_file_name = f"{file_name}_smoothed_spectral_profile.png"
    figure_path = figures_dir / figure_file_name
    plt.savefig(figure_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved figure to: {figure_path}")
    
    # Create summary DataFrame
    summary_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                  'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                  'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']
    summary_df = merged_df[summary_columns]
    
    return {
        'summary_df': summary_df,
        'wma_columns': wma_columns,
        'file_path': str(output_file_path),
        'skipped': False
    }

# Process data in parallel

def process_all_dataframes_joblib(dataframes, processed_path, max_workers=6):
    """
    Process multiple dataframes in parallel using joblib.
    
    Args:
        dataframes (list): List of DataFrames to process
        processed_path (Path): Base path for output files
        max_workers (int): Maximum number of parallel processes
        
    Returns:
        tuple: (compiled summaries, processed dataframes)
    """
    print(f"Starting parallel processing with {max_workers} workers...")
    
    results = Parallel(n_jobs=max_workers, verbose=10)(
        delayed(process_dataframe)(df, processed_path) for df in dataframes
    )
    
    compiled_summaries = [result['summary_df'] for result in results]
    processed_dfs = [result['wma_columns'] for result in results]
    
    return compiled_summaries, processed_dfs

#____________________________________________________________________________________________#

# Create smoothed data formats

compiled_smoothed_mean = []
main_data_df2 = []
for df in main_data_df:
    result = process_dataframe(df, processed_path)
    if result and not result.get('skipped', False):
        compiled_smoothed_mean.append(result['summary_df'])
        main_data_df2.append(result.get('wma_columns', df))

final_compiled_df2 = pd.concat(compiled_smoothed_mean, ignore_index=True)

# Combine 'Genus' and 'Species' columns with an underscore
final_compiled_df2['Combined_Column'] = final_compiled_df2['Genus'] + '_' + final_compiled_df2['Species']
#____________________________________________________________________________________________________#

"""
Smoothed Data Summary Section

This section:
1. Groups smoothed data by genus/species/culture
2. Creates pivot tables of statistics for the smoothed data
3. Exports summary Excel files with multiple sheets
"""

# Process and export smoothed data summaries (similar structure as raw data summaries)

unique_genus_species = final_compiled_df2['Combined_Column'].unique()
for i in range(len(unique_genus_species)):
    genus_species_subset = final_compiled_df2[final_compiled_df2['Combined_Column'] == unique_genus_species[i]]
    genus_species_subset.loc[:, 'Combined2_Column'] = genus_species_subset['Genus'] + '_' + genus_species_subset['Species'] + '_' + genus_species_subset['Date']
    unique_labels = genus_species_subset['Combined2_Column'].unique()
    for label in unique_labels:
        subset =  genus_species_subset[genus_species_subset['Combined2_Column'] == label]

        pixel_mean_dfs = []
        pixel_std_dfs = []
        pixel_min_dfs = []
        pixel_max_dfs = []

        metadata_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 
                       'Date', 'Concentration', 'Replicate']

        # Create subset DataFrames for each statistical measure
        pixel_mean_df = subset[metadata_columns + ['Bloom_Pixels_Mean']]
        pixel_std_df = subset[metadata_columns + ['Bloom_Pixels_StdDev']]
        pixel_min_df = subset[metadata_columns + ['Bloom_Pixels_Min']]
        pixel_max_df = subset[metadata_columns + ['Bloom_Pixels_Max']]

        # Transpose the mean data with wavelengths as column headers
        transposed_mean = pixel_mean_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Mean',
            aggfunc='mean'
        ).reset_index()

        transposed_std = pixel_std_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_StdDev',
            aggfunc='mean'
        ).reset_index()

        transposed_min = pixel_min_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Min',
            aggfunc='mean'
        ).reset_index()

        transposed_max = pixel_max_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Max',
            aggfunc='mean'
        ).reset_index()

        pixel_mean_dfs.append(transposed_mean)
        pixel_std_dfs.append(transposed_std)
        pixel_min_dfs.append(transposed_min)
        pixel_max_dfs.append(transposed_max)

        # Get genus-species with consistent format
        genus_name = subset['Genus'].unique()[0]
        species_name = subset['Species'].unique()[0]
        genus_species = f"{genus_name}-{species_name}"
        if genus_species == "Unknown-Unknown":
            genus_species = "Unknown_Genus"

        # Convert raw_summary_dir to a Path object
        raw_summary_dir = Path(f"{processed_file_path}/{genus_species}")

        # Create the directory if it doesn't exist
        os.makedirs(raw_summary_dir, exist_ok=True)
        summary_name = (f"{subset['Genus'].unique()[0]}_{subset['Species'].unique()[0]}_{subset['Date'].unique()[0]}")
        output_file_name = f"{summary_name}_smoothed_summary.xlsx"
        output_file_path = raw_summary_dir / output_file_name

        # Check if summary file already exists
        if check_file_exists(output_file_path):
            print(f"Skipping summary file generation: {output_file_name}")
            continue

        # Combine all the individual DataFrames from each list if needed
        combined_mean_df = pd.concat(pixel_mean_dfs, ignore_index=True) if pixel_mean_dfs else pd.DataFrame()
        combined_std_df = pd.concat(pixel_std_dfs, ignore_index=True) if pixel_std_dfs else pd.DataFrame()
        combined_min_df = pd.concat(pixel_min_dfs, ignore_index=True) if pixel_min_dfs else pd.DataFrame()
        combined_max_df = pd.concat(pixel_max_dfs, ignore_index=True) if pixel_max_dfs else pd.DataFrame()

        with pd.ExcelWriter(output_file_path, engine='openpyxl') as writer:
            combined_mean_df.to_excel(writer, sheet_name='Mean', index=False)
            combined_std_df.to_excel(writer, sheet_name='StdDev', index=False)
            combined_min_df.to_excel(writer, sheet_name='Min', index=False)
            combined_max_df.to_excel(writer, sheet_name='Max', index=False)

        print(f"Saved all statistics to: {raw_summary_dir}")

#_____________________________________________________________________________________________________#

# Create normalized data formats
"""
Normalized Data Processing Section

This section:
1. Normalizes data relative to maximum values in 700-730nm range 
2. Processes each dataframe in parallel
3. Generates normalized data files and visualizations
"""

def process_dataframe_norm(df, processed_path):
    """
    Process a single DataFrame with normalization.
    
    The function:
    1. Normalizes data based on maximum values in 700-730nm range
    2. Calculates statistics on the normalized data
    3. Generates visualizations
    4. Saves the processed data to CSV
    
    Args:
        df (DataFrame): Input DataFrame to process
        processed_path (Path): Base path for output files
        
    Returns:
        dict: Dictionary with summary DataFrame, normalized columns DataFrame, and file path
    """

    # Setup file paths first to check if output already exists
    genus_species = df['Genus'].unique()[0] + "_" + df['Species'].unique()[0]
    culture_id = df['Date'].unique()[0]
    
    # Extract genus-species from the file name, keeping original format
    file_name = df['Merged_Column'].unique()[0]
    file_name_parts = file_name.split('-')
    if len(file_name_parts) >= 2:
        genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
    else:
        file_name_parts = file_name.split('_')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            genus_species = df['Genus'].unique()[0] + "-" + df['Species'].unique()[0]
            if genus_species == "Unknown-Unknown":
                genus_species = "Unknown_Genus"

    # Create directory structure
    genus_species_dir = processed_path / genus_species
    os.makedirs(genus_species_dir, exist_ok=True)
    culture_id_dir = genus_species_dir / "Normalized_Data"
    os.makedirs(culture_id_dir, exist_ok=True)
    
    file_name = df['Merged_Column'].unique()[0]
    file_name = clean_file_name(file_name)
    output_file_name = f"{file_name}_normalized.csv"
    output_file_path = culture_id_dir / output_file_name
    
    # Check if file already exists
    if check_file_exists(output_file_path):
        # Return a placeholder with the dataframe to maintain the flow
        return {
            'summary_df': df[['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                         'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                         'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']],
            'normalized_columns': df,
            'file_path': str(output_file_path),
            'skipped': True
        }

    # Use df instead of subset
    meta_data = df.iloc[:, 0:7]
    normalized_columns = pd.DataFrame()

    # Convert wavelengths to numeric
    df['Wavelengths'] = pd.to_numeric(df['Wavelengths'], errors='coerce')

    # Calculate total columns for progress bar
    total_columns = len(df.columns) - 9  # Subtract metadata columns
    
    # Find max values in 700-730nm range
    try:
        max_subset_data = df[(df['Wavelengths'] >= 700) & (df['Wavelengths'] <= 730)]
        
        # Process each column
        for n in range(8, len(df.columns) - 1):
            column_name = df.columns[n]
            separated_column = df.iloc[:, n].to_numpy()
            
            # Handle potential errors with max calculation
            try:
                if n < len(max_subset_data.columns):
                    max_data_column = max_subset_data.iloc[:, n]
                    # Avoid empty columns
                    max_value = max(max_data_column) if len(max_data_column) > 0 else 1.0
                    # Avoid division by zero
                    max_value = max_value if max_value != 0 else 1.0
                else:
                    max_value = 1.0
            except Exception as e:
                print(f"Warning in max calculation: {e}")
                max_value = 1.0
            
            # Calculate normalized values
            normalized = pd.DataFrame([np.nan] * len(separated_column)).astype(float)
            for k in range(1, len(separated_column)-1):
                if pd.notna(separated_column[k]) and max_value != 0:
                    normalized_output = (separated_column[k] / max_value).astype(float)
                    normalized.iloc[k] = normalized_output
            
            normalized.columns = [column_name]
            normalized_columns = pd.concat([normalized_columns, normalized], axis=1)
        
        # Rest of processing
        normalized_columns = pd.concat([meta_data, normalized_columns], axis=1)
        
        # Setup file paths
        genus_species = df['Genus'].unique()[0] + "_" + df['Species'].unique()[0]
        culture_id = df['Date'].unique()[0]
        
        # Extract genus-species from the file name, keeping original format
        file_name = df['Merged_Column'].unique()[0]
        file_name_parts = file_name.split('-')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            file_name_parts = file_name.split('_')
            if len(file_name_parts) >= 2:
                genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
            else:
                genus_species = df['Genus'].unique()[0] + "-" + df['Species'].unique()[0]
                if genus_species == "Unknown-Unknown":
                    genus_species = "Unknown_Genus"

        # Create directory structure
        genus_species_dir = processed_path / genus_species
        os.makedirs(genus_species_dir, exist_ok=True)
        culture_id_dir = genus_species_dir / "Normalized_Data"
        os.makedirs(culture_id_dir, exist_ok=True)
        
        file_name = df['Merged_Column'].unique()[0]
        file_name = clean_file_name(file_name)
        output_file_name = f"{file_name}_normalized.csv"
        output_file_path = culture_id_dir / output_file_name
        
        # Save the processed data
        normalized_columns.to_csv(output_file_path, index=False)
        
        # Calculate statistics
        bloom_pixel_columns = [col for col in normalized_columns.columns if col.startswith('Bloom_Pixels_')]
        mean_columns = pd.DataFrame(normalized_columns[bloom_pixel_columns].mean(axis=1), columns=['Bloom_Pixels_Mean'])
        merged_df = pd.concat([normalized_columns, mean_columns], axis=1)
        merged_df['Bloom_Pixels_StdDev'] = merged_df[bloom_pixel_columns].std(axis=1)
        merged_df['Bloom_Pixels_Min'] = merged_df[bloom_pixel_columns].min(axis=1)
        merged_df['Bloom_Pixels_Max'] = merged_df[bloom_pixel_columns].max(axis=1)

        # Create figure showing range and mean
        plt.figure(figsize=(10, 6))

        # Plot the shaded range area (min to max)
        plt.fill_between(merged_df['Wavelengths'], 
                        merged_df['Bloom_Pixels_Min'], 
                        merged_df['Bloom_Pixels_Max'],
                        alpha=0.3, color='lightblue', label='Range')

        # Plot mean as bold red line
        plt.plot(merged_df['Wavelengths'], merged_df['Bloom_Pixels_Mean'], 
                color='red', linewidth=2, label='Mean')

        # Add labels and title
        plt.xlabel('Wavelength (nm)')
        plt.ylabel('Intensity')
        plt.title(f'Spectral Profile: {file_name}')
        plt.legend()
        plt.grid(True, alpha=0.3)

        xtick_positions = merged_df['Wavelengths'][::15]
        plt.xticks(ticks=xtick_positions, rotation=45)

        # Create figures directory if it doesn't exist
        figures_dir = culture_id_dir / "Figures"
        os.makedirs(figures_dir, exist_ok=True)

        # Save the figure
        figure_file_name = f"{file_name}_norm_spectral_profile.png"
        figure_path = figures_dir / figure_file_name
        plt.savefig(figure_path, dpi=300, bbox_inches='tight')
        plt.close()

        print(f"Saved figure to: {figure_path}")
        
        # Create summary DataFrame
        summary_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                      'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                      'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']
        summary_df = merged_df[summary_columns]
        
        return {
            'summary_df': summary_df,
            'normalized_columns': normalized_columns,
            'file_path': str(output_file_path),
            'skipped': False
        }
        
    except Exception as e:
        print(f"Error in process_dataframe_norm: {e}")
        # Return empty dataframes to avoid crashing
        return {
            'summary_df': summary_df,
            'normalized_columns': normalized_columns,
            'file_path': str(output_file_path),
            'skipped': False
        }

# Process data in parallel

def process_norm_dataframes_joblib(dataframes, processed_path, max_workers=6):
    """
    Process multiple dataframes with normalization in parallel using joblib.
    
    Args:
        dataframes (list): List of DataFrames to process
        processed_path (Path): Base path for output files
        max_workers (int): Maximum number of parallel processes
        
    Returns:
        tuple: (compiled summaries, processed dataframes)
    """
    print(f"Starting parallel processing with {max_workers} workers...")
    
    results = Parallel(n_jobs=max_workers, verbose=10)(
        delayed(process_dataframe_norm)(df, processed_path) for df in dataframes
    )
    
    compiled_summaries = [result['summary_df'] for result in results]
    processed_dfs = [result['normalized_columns'] for result in results]
    
    return compiled_summaries, processed_dfs

#_____________________________________________________________________________________________________#

# Calculate normalized data formats

compiled_norm_mean = []
main_data_df3 = []
for df in main_data_df2:
    result = process_dataframe_norm(df, processed_path)
    if result and not result.get('skipped', False):
        compiled_norm_mean.append(result['summary_df'])
        main_data_df3.append(result.get('normalized_columns', df))

final_compiled_df3 = pd.concat(compiled_norm_mean, ignore_index=True)

# Combine 'Genus' and 'Species' columns with an underscore
final_compiled_df3['Combined_Column'] = final_compiled_df3['Genus'] + '_' + final_compiled_df3['Species']

#_____________________________________________________________________________________________________#

# Create summary statistics for normalized data

"""
Normalized Data Summary Section

This section:
1. Groups normalized data by genus/species/culture
2. Creates pivot tables of statistics for the normalized data
3. Exports summary Excel files with multiple sheets
"""

unique_genus_species = final_compiled_df3['Combined_Column'].unique()
for i in range(len(unique_genus_species)):
    genus_species_subset = final_compiled_df3[final_compiled_df3['Combined_Column'] == unique_genus_species[i]]
    genus_species_subset.loc[:, 'Combined2_Column'] = genus_species_subset['Genus'] + '_' + genus_species_subset['Species'] + '_' + genus_species_subset['Date']
    unique_labels = genus_species_subset['Combined2_Column'].unique()
    for label in unique_labels:
        subset =  genus_species_subset[genus_species_subset['Combined2_Column'] == label]

        pixel_mean_dfs = []
        pixel_std_dfs = []
        pixel_min_dfs = []
        pixel_max_dfs = []

        metadata_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 
                       'Date', 'Concentration', 'Replicate']

        # Create subset DataFrames for each statistical measure
        pixel_mean_df = subset[metadata_columns + ['Bloom_Pixels_Mean']]
        pixel_std_df = subset[metadata_columns + ['Bloom_Pixels_StdDev']]
        pixel_min_df = subset[metadata_columns + ['Bloom_Pixels_Min']]
        pixel_max_df = subset[metadata_columns + ['Bloom_Pixels_Max']]

        # Transpose the mean data with wavelengths as column headers
        transposed_mean = pixel_mean_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Mean',
            aggfunc='mean'
        ).reset_index()

        transposed_std = pixel_std_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_StdDev',
            aggfunc='mean'
        ).reset_index()

        transposed_min = pixel_min_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Min',
            aggfunc='mean'
        ).reset_index()

        transposed_max = pixel_max_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Max',
            aggfunc='mean'
        ).reset_index()

        pixel_mean_dfs.append(transposed_mean)
        pixel_std_dfs.append(transposed_std)
        pixel_min_dfs.append(transposed_min)
        pixel_max_dfs.append(transposed_max)

        # Get genus-species with consistent format
        genus_name = subset['Genus'].unique()[0]
        species_name = subset['Species'].unique()[0]
        genus_species = f"{genus_name}-{species_name}"
        if genus_species == "Unknown-Unknown":
            genus_species = "Unknown_Genus"

        # Convert raw_summary_dir to a Path object
        raw_summary_dir = Path(f"{processed_file_path}/{genus_species}")

        # Create the directory if it doesn't exist
        os.makedirs(raw_summary_dir, exist_ok=True)
        summary_name = (f"{subset['Genus'].unique()[0]}_{subset['Species'].unique()[0]}_{subset['Date'].unique()[0]}")
        output_file_name = f"{summary_name}_normalized_summary.xlsx"
        output_file_path = raw_summary_dir / output_file_name

        # Check if summary file already exists
        if check_file_exists(output_file_path):
            print(f"Skipping summary file generation: {output_file_name}")
            continue

        # Combine all the individual DataFrames from each list if needed
        combined_mean_df = pd.concat(pixel_mean_dfs, ignore_index=True) if pixel_mean_dfs else pd.DataFrame()
        combined_std_df = pd.concat(pixel_std_dfs, ignore_index=True) if pixel_std_dfs else pd.DataFrame()
        combined_min_df = pd.concat(pixel_min_dfs, ignore_index=True) if pixel_min_dfs else pd.DataFrame()
        combined_max_df = pd.concat(pixel_max_dfs, ignore_index=True) if pixel_max_dfs else pd.DataFrame()

        with pd.ExcelWriter(output_file_path, engine='openpyxl') as writer:
            combined_mean_df.to_excel(writer, sheet_name='Mean', index=False)
            combined_std_df.to_excel(writer, sheet_name='StdDev', index=False)
            combined_min_df.to_excel(writer, sheet_name='Min', index=False)
            combined_max_df.to_excel(writer, sheet_name='Max', index=False)

        print(f"Saved all statistics to: {raw_summary_dir}")

#_____________________________________________________________________________________________________#

# Create first derivative data formats
"""
First Derivative Data Processing Section

This section:
1. Calculates first derivatives of spectral data
2. Processes each dataframe in parallel
3. Generates derivative data files and visualizations
"""

def process_dataframe_der1(df, processed_path):
    """
    Process a single DataFrame with first derivative calculations.
    
    The function:
    1. Calculates first derivatives of spectral data
    2. Calculates statistics on the derivative data
    3. Generates visualizations
    4. Saves the processed data to CSV
    
    Args:
        df (DataFrame): Input DataFrame to process
        processed_path (Path): Base path for output files
        
    Returns:
        dict: Dictionary with summary DataFrame, first derivative columns DataFrame, and file path
    """

    # Setup file paths first to check if output already exists
    genus_species = df['Genus'].unique()[0] + "_" + df['Species'].unique()[0]
    culture_id = df['Date'].unique()[0]
    
    # Extract genus-species from the file name, keeping original format
    file_name = df['Merged_Column'].unique()[0]
    file_name_parts = file_name.split('-')
    if len(file_name_parts) >= 2:
        genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
    else:
        file_name_parts = file_name.split('_')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            genus_species = df['Genus'].unique()[0] + "-" + df['Species'].unique()[0]
            if genus_species == "Unknown-Unknown":
                genus_species = "Unknown_Genus"

    # Create directory structure
    genus_species_dir = processed_path / genus_species
    os.makedirs(genus_species_dir, exist_ok=True)
    culture_id_dir = genus_species_dir / "Derivative_1_Data"
    os.makedirs(culture_id_dir, exist_ok=True)
    
    file_name = df['Merged_Column'].unique()[0]
    file_name = clean_file_name(file_name)
    output_file_name = f"{file_name}_der1.csv"
    output_file_path = culture_id_dir / output_file_name
    
    # Check if file already exists
    if check_file_exists(output_file_path):
        # Return a placeholder with the dataframe to maintain the flow
        return {
            'summary_df': df[['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                         'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                         'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']],
            'first_columns': df,
            'file_path': str(output_file_path),
            'skipped': True
        }

    # Use df instead of subset
    meta_data = df.iloc[:, 0:7]
    first_columns = pd.DataFrame()

    # Convert wavelengths to numeric
    df['Wavelengths'] = pd.to_numeric(df['Wavelengths'], errors='coerce')

    # Calculate total columns for progress bar
    total_columns = len(df.columns) - 9  # Subtract metadata columns
    
    # Find max values in 700-730nm range
    try:
        
        # Process each column
        for j in range(9, len(df.columns)):
            column_name = df.columns[j]
            separated_der1 = df.iloc[:, j]
            derivative_1 = pd.DataFrame([np.nan] * len(separated_der1)).astype(float)
            for k in range(2, len(separated_der1)-1):
                first_output = ((separated_der1[k]-separated_der1[k-1])/2.7165).astype(float)
                derivative_1.iloc[k] = first_output
            derivative_1.columns = [column_name]
            first_columns = pd.concat([first_columns, derivative_1], axis=1)

        # Rest of processing
        first_columns = pd.concat([meta_data, first_columns], axis=1)
        
        # Setup file paths
        genus_species = df['Genus'].unique()[0] + "_" + df['Species'].unique()[0]
        culture_id = df['Date'].unique()[0]
        
        # Extract genus-species from the file name, keeping original format
        file_name = df['Merged_Column'].unique()[0]
        file_name_parts = file_name.split('-')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            file_name_parts = file_name.split('_')
            if len(file_name_parts) >= 2:
                genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
            else:
                genus_species = df['Genus'].unique()[0] + "-" + df['Species'].unique()[0]
                if genus_species == "Unknown-Unknown":
                    genus_species = "Unknown_Genus"

        # Create directory structure
        genus_species_dir = processed_path / genus_species
        os.makedirs(genus_species_dir, exist_ok=True)
        culture_id_dir = genus_species_dir / "Derivative_1_Data"
        os.makedirs(culture_id_dir, exist_ok=True)
        
        file_name = df['Merged_Column'].unique()[0]
        file_name = clean_file_name(file_name)
        output_file_name = f"{file_name}_der1.csv"
        output_file_path = culture_id_dir / output_file_name
        
        # Save the processed data
        first_columns.to_csv(output_file_path, index=False)
        
        # Calculate statistics
        bloom_pixel_columns = [col for col in first_columns.columns if col.startswith('Bloom_Pixels_')]
        mean_columns = pd.DataFrame(first_columns[bloom_pixel_columns].mean(axis=1), columns=['Bloom_Pixels_Mean'])
        merged_df = pd.concat([first_columns, mean_columns], axis=1)
        merged_df['Bloom_Pixels_StdDev'] = merged_df[bloom_pixel_columns].std(axis=1)
        merged_df['Bloom_Pixels_Min'] = merged_df[bloom_pixel_columns].min(axis=1)
        merged_df['Bloom_Pixels_Max'] = merged_df[bloom_pixel_columns].max(axis=1)

        # Create figure showing range and mean
        plt.figure(figsize=(10, 6))

        # Plot the shaded range area (min to max)
        plt.fill_between(merged_df['Wavelengths'], 
                        merged_df['Bloom_Pixels_Min'], 
                        merged_df['Bloom_Pixels_Max'],
                        alpha=0.3, color='lightblue', label='Range')

        # Plot mean as bold red line
        plt.plot(merged_df['Wavelengths'], merged_df['Bloom_Pixels_Mean'], 
                color='red', linewidth=2, label='Mean')

        # Add labels and title
        plt.xlabel('Wavelength (nm)')
        plt.ylabel('Intensity')
        plt.title(f'Spectral Profile: {file_name}')
        plt.legend()
        plt.grid(True, alpha=0.3)

        xtick_positions = merged_df['Wavelengths'][::15]
        plt.xticks(ticks=xtick_positions, rotation=45)

        # Create figures directory if it doesn't exist
        figures_dir = culture_id_dir / "Figures"
        os.makedirs(figures_dir, exist_ok=True)

        # Save the figure
        figure_file_name = f"{file_name}_der1_spectral_profile.png"
        figure_path = figures_dir / figure_file_name
        plt.savefig(figure_path, dpi=300, bbox_inches='tight')
        plt.close()

        print(f"Saved figure to: {figure_path}")
        
        # Create summary DataFrame
        summary_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                      'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                      'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']
        summary_df = merged_df[summary_columns]
        
        return {
            'summary_df': summary_df,
            'first_columns': first_columns,
            'file_path': str(output_file_path),
            'skipped': False
        }
        
    except Exception as e:
        print(f"Error in process_dataframe_norm: {e}")
        # Return empty dataframes to avoid crashing
        return {
            'summary_df': summary_df,
            'first_columns': first_columns,
            'file_path': str(output_file_path),
            'skipped': False
        }
    
def process_der1_dataframes_joblib(dataframes, processed_path, max_workers=6):
    """
    Process multiple dataframes with first derivative calculations in parallel.
    
    Args:
        dataframes (list): List of DataFrames to process
        processed_path (Path): Base path for output files
        max_workers (int): Maximum number of parallel processes
        
    Returns:
        tuple: (compiled summaries, processed dataframes)
    """
    print(f"Starting parallel processing with {max_workers} workers...")
    
    results = Parallel(n_jobs=max_workers, verbose=10)(
        delayed(process_dataframe_der1)(df, processed_path) for df in dataframes
    )
    
    compiled_summaries = [result['summary_df'] for result in results]
    processed_dfs = [result['first_columns'] for result in results]
    
    return compiled_summaries, processed_dfs

#_______________________________________________________________________________________________________#

compiled_der1_mean = []
main_data_df4 = []
print(f"Processing first derivatives for {len(main_data_df3)} dataframes...")
for df in main_data_df3:
    result = process_dataframe_der1(df, processed_path)
    if result and not result.get('skipped', False):
        compiled_der1_mean.append(result['summary_df'])
        main_data_df4.append(result.get('first_columns', df))
        print(f"Successfully processed first derivative for: {result.get('file_path', 'unknown')}")
    else:
        print(f"Skipped first derivative processing for dataframe")

print(f"First derivative processing complete. main_data_df4 has {len(main_data_df4)} items")

# Check if we have any data before trying to concatenate
if len(compiled_der1_mean) == 0:
    print("ERROR: No first derivative data was processed successfully!")
    print("This might indicate an issue with the input data or the processing function.")
else:
    print(f"About to concatenate {len(compiled_der1_mean)} first derivative summary dataframes")

final_compiled_df4 = pd.concat(compiled_der1_mean, ignore_index=True)

# Combine 'Genus' and 'Species' columns with an underscore
final_compiled_df4['Combined_Column'] = final_compiled_df4['Genus'] + '_' + final_compiled_df4['Species']

#_______________________________________________________________________________________________________#

# Create summary statistics for first derivative data

"""
First Derivative Data Summary Section

This section:
1. Groups first derivative data by genus/species/culture
2. Creates pivot tables of statistics
3. Exports summary Excel files with multiple sheets
"""

unique_genus_species = final_compiled_df4['Combined_Column'].unique()
for i in range(len(unique_genus_species)):
    genus_species_subset = final_compiled_df4[final_compiled_df4['Combined_Column'] == unique_genus_species[i]]
    genus_species_subset.loc[:, 'Combined2_Column'] = genus_species_subset['Genus'] + '_' + genus_species_subset['Species'] + '_' + genus_species_subset['Date']
    unique_labels = genus_species_subset['Combined2_Column'].unique()
    for label in unique_labels:
        subset =  genus_species_subset[genus_species_subset['Combined2_Column'] == label]

        pixel_mean_dfs = []
        pixel_std_dfs = []
        pixel_min_dfs = []
        pixel_max_dfs = []

        metadata_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 
                       'Date', 'Concentration', 'Replicate']

        # Create subset DataFrames for each statistical measure
        pixel_mean_df = subset[metadata_columns + ['Bloom_Pixels_Mean']]
        pixel_std_df = subset[metadata_columns + ['Bloom_Pixels_StdDev']]
        pixel_min_df = subset[metadata_columns + ['Bloom_Pixels_Min']]
        pixel_max_df = subset[metadata_columns + ['Bloom_Pixels_Max']]

        # Transpose the mean data with wavelengths as column headers
        transposed_mean = pixel_mean_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Mean',
            aggfunc='mean'
        ).reset_index()

        transposed_std = pixel_std_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_StdDev',
            aggfunc='mean'
        ).reset_index()

        transposed_min = pixel_min_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Min',
            aggfunc='mean'
        ).reset_index()

        transposed_max = pixel_max_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Max',
            aggfunc='mean'
        ).reset_index()

        pixel_mean_dfs.append(transposed_mean)
        pixel_std_dfs.append(transposed_std)
        pixel_min_dfs.append(transposed_min)
        pixel_max_dfs.append(transposed_max)

        # Get genus-species with consistent format
        genus_name = subset['Genus'].unique()[0]
        species_name = subset['Species'].unique()[0]
        genus_species = f"{genus_name}-{species_name}"
        if genus_species == "Unknown-Unknown":
            genus_species = "Unknown_Genus"

        # Convert raw_summary_dir to a Path object
        raw_summary_dir = Path(f"{processed_file_path}/{genus_species}")
        
        # Create the directory if it doesn't exist
        os.makedirs(raw_summary_dir, exist_ok=True)
        summary_name = (f"{subset['Genus'].unique()[0]}_{subset['Species'].unique()[0]}_{subset['Date'].unique()[0]}")
        output_file_name = f"{summary_name}_derivative1_summary.xlsx"
        output_file_path = raw_summary_dir / output_file_name

        # Check if summary file already exists
        if check_file_exists(output_file_path):
            print(f"Skipping summary file generation: {output_file_name}")
            continue

        # Combine all the individual DataFrames from each list if needed
        combined_mean_df = pd.concat(pixel_mean_dfs, ignore_index=True) if pixel_mean_dfs else pd.DataFrame()
        combined_std_df = pd.concat(pixel_std_dfs, ignore_index=True) if pixel_std_dfs else pd.DataFrame()
        combined_min_df = pd.concat(pixel_min_dfs, ignore_index=True) if pixel_min_dfs else pd.DataFrame()
        combined_max_df = pd.concat(pixel_max_dfs, ignore_index=True) if pixel_max_dfs else pd.DataFrame()

        with pd.ExcelWriter(output_file_path, engine='openpyxl') as writer:
            combined_mean_df.to_excel(writer, sheet_name='Mean', index=False)
            combined_std_df.to_excel(writer, sheet_name='StdDev', index=False)
            combined_min_df.to_excel(writer, sheet_name='Min', index=False)
            combined_max_df.to_excel(writer, sheet_name='Max', index=False)

        print(f"Saved all statistics to: {raw_summary_dir}")

#_______________________________________________________________________________________________________#

# Create second derivative data formats

"""
Second Derivative Data Processing Section

This section:
1. Calculates second derivatives of spectral data (first derivative of the first derivative)
2. Processes each dataframe in parallel
3. Generates derivative data files and visualizations
"""

def process_dataframe_der2(df, processed_path):
    """
    Process a single DataFrame with second derivative calculations.
    
    The function:
    1. Calculates second derivatives of spectral data (first derivative of the first derivative)
    2. Calculates statistics on the second derivative data
    3. Generates visualizations
    4. Saves the processed data to CSV
    
    Args:
        df (DataFrame): Input DataFrame to process
        processed_path (Path): Base path for output files
        
    Returns:
        dict: Dictionary with summary DataFrame, second derivative columns DataFrame, and file path
    """

def process_dataframe_der2(df, processed_path):
    # Setup file paths first to check if output already exists
    genus_species = df['Genus'].unique()[0] + "_" + df['Species'].unique()[0]
    culture_id = df['Date'].unique()[0]
    
    # Extract genus-species from the file name, keeping original format
    file_name = df['Merged_Column'].unique()[0]
    file_name_parts = file_name.split('-')
    if len(file_name_parts) >= 2:
        genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
    else:
        file_name_parts = file_name.split('_')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            genus_species = df['Genus'].unique()[0] + "-" + df['Species'].unique()[0]
            if genus_species == "Unknown-Unknown":
                genus_species = "Unknown_Genus"

    # Create directory structure
    genus_species_dir = processed_path / genus_species
    os.makedirs(genus_species_dir, exist_ok=True)
    culture_id_dir = genus_species_dir / "Derivative_2_Data"
    os.makedirs(culture_id_dir, exist_ok=True)
    
    file_name = df['Merged_Column'].unique()[0]
    file_name = clean_file_name(file_name)
    output_file_name = f"{file_name}_der2.csv"
    output_file_path = culture_id_dir / output_file_name
    
    # Check if file already exists
    if check_file_exists(output_file_path):
        # Return a placeholder with the dataframe to maintain the flow
        return {
            'summary_df': df[['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                         'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                         'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']],
            'first_columns': df,
            'file_path': str(output_file_path),
            'skipped': True
        }

    # Use df instead of subset
    meta_data = df.iloc[:, 0:7]
    second_columns = pd.DataFrame()

    # Convert wavelengths to numeric
    df['Wavelengths'] = pd.to_numeric(df['Wavelengths'], errors='coerce')

    # Calculate total columns for progress bar
    total_columns = len(df.columns) - 9  # Subtract metadata columns
    
    # Find max values in 700-730nm range
    try:
        
        # Process each column
        for j in range(9, len(df.columns)):
            column_name = df.columns[j]
            separated_der2 = df.iloc[:, j]
            derivative_2 = pd.DataFrame([np.nan] * len(separated_der2)).astype(float)
            for k in range(2, len(separated_der2)-1):
                first_output = ((separated_der2[k]-separated_der2[k-1])/2.7165).astype(float)
                derivative_2.iloc[k] = first_output
            derivative_2.columns = [column_name]
           
            second_columns = pd.concat([second_columns, derivative_2], axis=1)

        # Rest of processing
        second_columns = pd.concat([meta_data, second_columns], axis=1)
        
        # Setup file paths
        genus_species = df['Genus'].unique()[0] + "_" + df['Species'].unique()[0]
        culture_id = df['Date'].unique()[0]
        
        # Extract genus-species from the file name, keeping original format
        file_name = df['Merged_Column'].unique()[0]
        file_name_parts = file_name.split('-')
        if len(file_name_parts) >= 2:
            genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
        else:
            file_name_parts = file_name.split('_')
            if len(file_name_parts) >= 2:
                genus_species = f"{file_name_parts[0]}-{file_name_parts[1]}"
            else:
                genus_species = df['Genus'].unique()[0] + "-" + df['Species'].unique()[0]
                if genus_species == "Unknown-Unknown":
                    genus_species = "Unknown_Genus"

        # Create directory structure
        genus_species_dir = processed_path / genus_species
        os.makedirs(genus_species_dir, exist_ok=True)
        culture_id_dir = genus_species_dir / "Derivative_2_Data"
        os.makedirs(culture_id_dir, exist_ok=True)
        
        file_name = df['Merged_Column'].unique()[0]
        file_name = clean_file_name(file_name)
        output_file_name = f"{file_name}_der2.csv"
        output_file_path = culture_id_dir / output_file_name
        
        # Save the processed data
        second_columns.to_csv(output_file_path, index=False)
        
        # Calculate statistics
        bloom_pixel_columns = [col for col in second_columns.columns if col.startswith('Bloom_Pixels_')]
        mean_columns = pd.DataFrame(second_columns[bloom_pixel_columns].mean(axis=1), columns=['Bloom_Pixels_Mean'])
        merged_df = pd.concat([second_columns, mean_columns], axis=1)
        merged_df['Bloom_Pixels_StdDev'] = merged_df[bloom_pixel_columns].std(axis=1)
        merged_df['Bloom_Pixels_Min'] = merged_df[bloom_pixel_columns].min(axis=1)
        merged_df['Bloom_Pixels_Max'] = merged_df[bloom_pixel_columns].max(axis=1)

        # Create figure showing range and mean
        plt.figure(figsize=(10, 6))

        # Plot the shaded range area (min to max)
        plt.fill_between(merged_df['Wavelengths'], 
                        merged_df['Bloom_Pixels_Min'], 
                        merged_df['Bloom_Pixels_Max'],
                        alpha=0.3, color='lightblue', label='Range')

        # Plot mean as bold red line
        plt.plot(merged_df['Wavelengths'], merged_df['Bloom_Pixels_Mean'], 
                color='red', linewidth=2, label='Mean')

        # Add labels and title
        plt.xlabel('Wavelength (nm)')
        plt.ylabel('Intensity')
        plt.title(f'Spectral Profile: {file_name}')
        plt.legend()
        plt.grid(True, alpha=0.3)

        xtick_positions = merged_df['Wavelengths'][::15]
        plt.xticks(ticks=xtick_positions, rotation=45)

        # Create figures directory if it doesn't exist
        figures_dir = culture_id_dir / "Figures"
        os.makedirs(figures_dir, exist_ok=True)

        # Save the figure
        figure_file_name = f"{file_name}_der2_spectral_profile.png"
        figure_path = figures_dir / figure_file_name
        plt.savefig(figure_path, dpi=300, bbox_inches='tight')
        plt.close()

        print(f"Saved figure to: {figure_path}")
        
        # Create summary DataFrame
        summary_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 'Date', 
                      'Concentration', 'Replicate', 'Bloom_Pixels_Mean', 
                      'Bloom_Pixels_StdDev', 'Bloom_Pixels_Min', 'Bloom_Pixels_Max']
        summary_df = merged_df[summary_columns]
        
        return {
            'summary_df': summary_df,
            'second_columns': second_columns,
            'file_path': str(output_file_path),
            'skipped': False
        }
        
    except Exception as e:
        print(f"Error in process_dataframe_norm: {e}")
        # Return empty dataframes to avoid crashing
        return {
            'summary_df': summary_df,
            'second_columns': second_columns,
            'file_path': str(output_file_path),
            'skipped': False
        }
    
def process_der2_dataframes_joblib(dataframes, processed_path, max_workers=6):
    """
    Process multiple dataframes with second derivative calculations in parallel.
    
    Args:
        dataframes (list): List of DataFrames to process
        processed_path (Path): Base path for output files
        max_workers (int): Maximum number of parallel processes
        
    Returns:
        tuple: (compiled summaries, processed dataframes)
    """
    print(f"Starting parallel processing with {max_workers} workers...")
    
    results = Parallel(n_jobs=max_workers, verbose=10)(
        delayed(process_dataframe_der2)(df, processed_path) for df in dataframes
    )
    
    compiled_summaries = [result['summary_df'] for result in results]
    processed_dfs = [result['second_columns'] for result in results]
    
    return compiled_summaries, processed_dfs

#________________________________________________________________________________________________________#

compiled_der2_mean = []
main_data_df5 = []
print(f"Processing second derivatives for {len(main_data_df4)} dataframes...")
for df in main_data_df4:
    result = process_dataframe_der2(df, processed_path)
    if result and not result.get('skipped', False):
        compiled_der2_mean.append(result['summary_df'])
        main_data_df5.append(result.get('second_columns', df))
        print(f"Successfully processed second derivative for: {result.get('file_path', 'unknown')}")
    else:
        print(f"Skipped second derivative processing for dataframe")

print(f"Second derivative processing complete. main_data_df5 has {len(main_data_df5)} items")

# Check if we have any data before trying to concatenate
if len(compiled_der2_mean) == 0:
    print("ERROR: No second derivative data was processed successfully!")
    print("This might indicate an issue with the first derivative data or the processing function.")
    # Create an empty DataFrame to prevent crashes in downstream code
    final_compiled_df5 = pd.DataFrame()
else:
    print(f"About to concatenate {len(compiled_der2_mean)} second derivative summary dataframes")
    final_compiled_df5 = pd.concat(compiled_der2_mean, ignore_index=True)

    # Combine 'Genus' and 'Species' columns with an underscore
    final_compiled_df5['Combined_Column'] = final_compiled_df5['Genus'] + '_' + final_compiled_df5['Species']

#________________________________________________________________________________________________________#

# Create summary statistics for second derivative data

"""
Second Derivative Data Summary Section

This section:
1. Groups second derivative data by genus/species/culture
2. Creates pivot tables of statistics
3. Exports summary Excel files with multiple sheets
"""

unique_genus_species = final_compiled_df5['Combined_Column'].unique()
for i in range(len(unique_genus_species)):
    genus_species_subset = final_compiled_df5[final_compiled_df5['Combined_Column'] == unique_genus_species[i]]
    genus_species_subset.loc[:, 'Combined2_Column'] = genus_species_subset['Genus'] + '_' + genus_species_subset['Species'] + '_' + genus_species_subset['Date']
    unique_labels = genus_species_subset['Combined2_Column'].unique()
    for label in unique_labels:
        subset =  genus_species_subset[genus_species_subset['Combined2_Column'] == label]

        pixel_mean_dfs = []
        pixel_std_dfs = []
        pixel_min_dfs = []
        pixel_max_dfs = []

        metadata_columns = ['Wavelengths', 'Merged_Column', 'Genus', 'Species', 
                       'Date', 'Concentration', 'Replicate']

        # Create subset DataFrames for each statistical measure
        pixel_mean_df = subset[metadata_columns + ['Bloom_Pixels_Mean']]
        pixel_std_df = subset[metadata_columns + ['Bloom_Pixels_StdDev']]
        pixel_min_df = subset[metadata_columns + ['Bloom_Pixels_Min']]
        pixel_max_df = subset[metadata_columns + ['Bloom_Pixels_Max']]

        # Transpose the mean data with wavelengths as column headers
        transposed_mean = pixel_mean_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Mean',
            aggfunc='mean'
        ).reset_index()

        transposed_std = pixel_std_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_StdDev',
            aggfunc='mean'
        ).reset_index()

        transposed_min = pixel_min_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Min',
            aggfunc='mean'
        ).reset_index()

        transposed_max = pixel_max_df.pivot_table(
            index=['Merged_Column', 'Genus', 'Species', 'Date', 'Concentration', 'Replicate'],
            columns='Wavelengths',
            values='Bloom_Pixels_Max',
            aggfunc='mean'
        ).reset_index()

        pixel_mean_dfs.append(transposed_mean)
        pixel_std_dfs.append(transposed_std)
        pixel_min_dfs.append(transposed_min)
        pixel_max_dfs.append(transposed_max)

        # Get genus-species with consistent format
        genus_name = subset['Genus'].unique()[0]
        species_name = subset['Species'].unique()[0]
        genus_species = f"{genus_name}-{species_name}"
        if genus_species == "Unknown-Unknown":
            genus_species = "Unknown_Genus"

        # Convert raw_summary_dir to a Path object
        raw_summary_dir = Path(f"{processed_file_path}/{genus_species}")
        
        # Create the directory if it doesn't exist
        os.makedirs(raw_summary_dir, exist_ok=True)
        summary_name = (f"{subset['Genus'].unique()[0]}_{subset['Species'].unique()[0]}_{subset['Date'].unique()[0]}")
        output_file_name = f"{summary_name}_derivative2_summary.xlsx"
        output_file_path = raw_summary_dir / output_file_name

        # Check if summary file already exists
        if check_file_exists(output_file_path):
            print(f"Skipping summary file generation: {output_file_name}")
            continue

        # Combine all the individual DataFrames from each list if needed
        combined_mean_df = pd.concat(pixel_mean_dfs, ignore_index=True) if pixel_mean_dfs else pd.DataFrame()
        combined_std_df = pd.concat(pixel_std_dfs, ignore_index=True) if pixel_std_dfs else pd.DataFrame()
        combined_min_df = pd.concat(pixel_min_dfs, ignore_index=True) if pixel_min_dfs else pd.DataFrame()
        combined_max_df = pd.concat(pixel_max_dfs, ignore_index=True) if pixel_max_dfs else pd.DataFrame()

        with pd.ExcelWriter(output_file_path, engine='openpyxl') as writer:
            combined_mean_df.to_excel(writer, sheet_name='Mean', index=False)
            combined_std_df.to_excel(writer, sheet_name='StdDev', index=False)
            combined_min_df.to_excel(writer, sheet_name='Min', index=False)
            combined_max_df.to_excel(writer, sheet_name='Max', index=False)

        print(f"Saved all statistics to: {raw_summary_dir}")