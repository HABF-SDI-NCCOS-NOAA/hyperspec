#!/usr/bin/env python3
"""
HyperSpec Processing Pipeline - Camera-Specific Module
Processes hyperspectral data through the complete pipeline with camera-specific calibrated wavelengths:
1. Spatial/Spectral Reduction
2. Pixel Extraction 
3. Derivative Analysis (with proper wavelength handling)
4. Summary Generation
"""

import numpy as np
import spectral
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import glob
import argparse
import sys
import time
import h5py
import pickle
from pathlib import Path
from tqdm import tqdm
from joblib import Parallel, delayed
import openpyxl
from openpyxl.utils.dataframe import dataframe_to_rows
import re
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import threading
import psutil

# Camera wavelength definitions (from actual sensor calibrations)
CAMERA_WAVELENGTHS = {
    'pika_l': [
        383.2, 385.2, 387.22, 389.24, 391.24, 393.26, 395.28, 397.3, 399.32, 401.34,
        403.36, 405.38, 407.4, 409.42, 411.44, 413.46, 415.48, 417.52, 419.54, 421.56,
        423.6, 425.62, 427.65, 429.68, 431.71, 433.74, 435.78, 437.81, 439.84, 441.88,
        443.92, 445.95, 447.99, 450.03, 452.07, 454.11, 456.15, 458.19, 460.23, 462.27,
        464.32, 466.36, 468.41, 470.46, 472.5, 474.55, 476.6, 478.64, 480.7, 482.75,
        484.8, 486.86, 488.9, 490.96, 493.02, 495.08, 497.13, 499.18, 501.24, 503.3,
        505.36, 507.42, 509.48, 511.55, 513.62, 515.67, 517.74, 519.81, 521.88, 523.94,
        526.01, 528.08, 530.15, 532.22, 534.29, 536.36, 538.43, 540.51, 542.58, 544.66,
        546.74, 548.81, 550.89, 552.97, 555.05, 557.13, 559.21, 561.29, 563.38, 565.46,
        567.54, 569.63, 571.72, 573.8, 575.89, 577.98, 580.07, 582.16, 584.24, 586.34,
        588.43, 590.52, 592.62, 594.72, 596.81, 598.9, 601.0, 603.1, 605.19, 607.3,
        609.4, 611.5, 613.6, 615.7, 617.81, 619.92, 622.02, 624.12, 626.24, 628.34,
        630.45, 632.56, 634.67, 636.78, 638.89, 641.0, 643.12, 645.23, 647.35, 649.46,
        651.58, 653.7, 655.82, 657.93, 660.05, 662.18, 664.3, 666.42, 668.54, 670.66,
        672.79, 674.92, 677.04, 679.17, 681.3, 683.42, 685.56, 687.68, 689.82, 691.95,
        694.08, 696.21, 698.35, 700.48, 702.62, 704.76, 706.9, 709.04, 711.18, 713.32,
        715.46, 717.6, 719.74, 721.88, 724.02, 726.18, 728.32, 730.46, 732.62, 734.76,
        736.91, 739.06, 741.21, 743.36, 745.52, 747.67, 749.82, 751.98, 754.13, 756.29,
        758.44, 760.6, 762.76, 764.92, 767.08, 769.24, 771.4, 773.57, 775.73, 777.9,
        780.06, 782.22, 784.4, 786.56, 788.73, 790.9, 793.07, 795.24, 797.41, 799.58,
        801.76, 803.93, 806.1, 808.29, 810.46, 812.64, 814.82, 817.0, 819.18, 821.36,
        823.54, 825.71, 827.9, 830.08, 832.26, 834.46, 836.64, 838.82, 841.02, 843.2,
        845.4, 847.58, 849.78, 851.96, 854.16, 856.35, 858.55, 860.74, 862.94, 865.14,
        867.33, 869.53, 871.73, 873.93, 876.13, 878.33, 880.53, 882.74, 884.94, 887.15,
        889.35, 891.56, 893.77, 895.97, 898.18, 900.39, 902.6, 904.82, 907.03, 909.24,
        911.46, 913.66, 915.88, 918.1, 920.32, 922.54, 924.76, 926.97, 929.2, 931.42,
        933.64, 935.86, 938.08, 940.3, 942.53, 944.76, 946.98, 949.21, 951.44, 953.67,
        955.9, 958.13, 960.36, 962.59, 964.82, 967.06, 969.3, 971.53, 973.77, 976.0,
        978.24, 980.48, 982.72, 984.96, 987.2, 989.44, 991.69, 993.93, 996.18, 998.42,
        1000.66, 1002.91, 1005.16, 1007.41, 1009.66, 1011.91, 1014.16, 1016.41, 1018.66, 1020.92
    ],
    'pika_xc': [
        380.4966, 383.2131, 385.9296, 388.6461, 391.3626, 394.0791, 396.7956, 399.5121, 402.2286, 404.9451,
        407.6616, 410.3781, 413.0946, 415.8111, 418.5276, 421.2441, 423.9606, 426.6771, 429.3936, 432.1101,
        434.8266, 437.5431, 440.2596, 442.9761, 445.6926, 448.4091, 451.1256, 453.8421, 456.5586, 459.2751,
        461.9916, 464.7081, 467.4246, 470.1411, 472.8576, 475.5741, 478.2906, 481.0071, 483.7236, 486.4401,
        489.1566, 491.8731, 494.5896, 497.3061, 500.0226, 502.7391, 505.4556, 508.1721, 510.8886, 513.6051,
        516.3216, 519.0381, 521.7546, 524.4711, 527.1876, 529.9041, 532.6206, 535.3371, 538.0536, 540.7701,
        543.4866, 546.2031, 548.9196, 551.6361, 554.3526, 557.0691, 559.7856, 562.5021, 565.2186, 567.9351,
        570.6516, 573.3681, 576.0846, 578.8011, 581.5176, 584.2341, 586.9506, 589.6671, 592.3836, 595.1001,
        597.8166, 600.5331, 603.2496, 605.9661, 608.6826, 611.3991, 614.1156, 616.8321, 619.5486, 622.2651,
        624.9816, 627.6981, 630.4146, 633.1311, 635.8476, 638.5641, 641.2806, 643.9971, 646.7136, 649.4301,
        652.1466, 654.8631, 657.5796, 660.2961, 663.0126, 665.7291, 668.4456, 671.1621, 673.8786, 676.5951,
        679.3116, 682.0281, 684.7446, 687.4611, 690.1776, 692.8941, 695.6106, 698.3271, 701.0436, 703.7601,
        706.4766, 709.1931, 711.9096, 714.6261, 717.3426, 720.0591, 722.7756, 725.4921, 728.2086, 730.9251,
        733.6416, 736.3581, 739.0746, 741.7911, 744.5076, 747.2241, 749.9406, 752.6571, 755.3736, 758.0901,
        760.8066, 763.5231, 766.2396, 768.9561, 771.6726, 774.3891, 777.1056, 779.8221, 782.5386, 785.2551,
        787.9716, 790.6881, 793.4046, 796.1211, 798.8376, 801.5541, 804.2706, 806.9871, 809.7036, 812.4201,
        815.1366, 817.8531, 820.5696, 823.2861, 826.0026, 828.7191, 831.4356, 834.1521, 836.8686, 839.5851,
        842.3016, 845.0181, 847.7346, 850.4511, 853.1676, 855.8841, 858.6006, 861.3171, 864.0336, 866.7501,
        869.4666, 872.1831, 874.8996, 877.6161, 880.3326, 883.0491, 885.7656, 888.4821, 891.1986, 893.9151,
        896.6316, 899.3481, 902.0646, 904.7811, 907.4976, 910.2141, 912.9306, 915.6471, 918.3636, 921.0801,
        923.7966, 926.5131, 929.2296, 931.9461, 934.6626, 937.3791, 940.0956, 942.8121, 945.5286, 948.2451,
        950.9616, 953.6781, 956.3946, 959.1111, 961.8276, 964.5441, 967.2606, 969.9771, 972.6936, 975.4101,
        978.1266, 980.8431, 983.5596, 986.2761, 988.9926, 991.7091, 994.4256, 997.1421, 999.8586, 1002.5751,
        1005.2916, 1008.0081, 1010.7246, 1013.4411, 1016.1576, 1018.8741, 1021.5906, 1024.3071, 1027.0236, 1029.7401
    ]
}

# Camera-specific base directories
def get_camera_base_dirs(camera_type):
    """Get base directories for specific camera"""
    camera_tag = f"-{camera_type.split('_')[1].upper()}"  # -L or -XC
    return {
        'reduced': Path(rf"E:\HyperSPEC-LabMethod\HYPERSPEC-IMAGE-PROCESSING{camera_tag}\REDUCED-FILES"),
        'extracted': Path(rf"E:\HyperSPEC-LabMethod\HYPERSPEC-IMAGE-PROCESSING{camera_tag}\EXTRACTED-PIXELS"),
        'processed': Path(rf"E:\HyperSPEC-LabMethod\HYPERSPEC-IMAGE-PROCESSING{camera_tag}\PROCESSED-PIXELS"),
        'summaries': Path(rf"E:\HyperSPEC-LabMethod\HYPERSPEC-IMAGE-PROCESSING{camera_tag}\SUMMARIES")
    }

class HyperSpecPipeline:
    """Camera-specific HyperSpec Processing Pipeline"""
    
    def __init__(self):
        # Camera selection first
        self.camera_type = None
        self.camera_wavelengths = None
        self.BASE_DIRS = None
        
        self.config = {
            'force_reprocess': False,
            'use_parallel': True,
            'max_workers': max(1, multiprocessing.cpu_count() // 2),
            'csv_chunksize': 20000,
            'skip_figures': False,
        }
        self.start_step = 3
        self._file_lock = threading.Lock()

    def select_camera(self):
        """Select camera type and set up directories"""
        print("\n" + "="*60)
        print("CAMERA SELECTION")
        print("="*60)
        print(f"1. Resonon Pika L ({CAMERA_WAVELENGTHS['pika_l'][0]}-{CAMERA_WAVELENGTHS['pika_l'][-1]}nm, {len(CAMERA_WAVELENGTHS['pika_l'])} bands)")
        print(f"2. Resonon Pika XC ({CAMERA_WAVELENGTHS['pika_xc'][0]}-{CAMERA_WAVELENGTHS['pika_xc'][-1]}nm, {len(CAMERA_WAVELENGTHS['pika_xc'])} bands)")
        
        while True:
            choice = input("\nSelect camera (1-2): ").strip()
            if choice == '1':
                self.camera_type = 'pika_l'
                self.camera_wavelengths = CAMERA_WAVELENGTHS['pika_l']
                break
            elif choice == '2':
                self.camera_type = 'pika_xc'
                self.camera_wavelengths = CAMERA_WAVELENGTHS['pika_xc']
                break
            else:
                print("❌ Please enter 1 or 2")
        
        # Set up camera-specific directories
        self.BASE_DIRS = get_camera_base_dirs(self.camera_type)
        self.setup_directories()
        
        print(f"✅ Selected: Resonon Pika {self.camera_type.split('_')[1].upper()}")
        print(f"   Wavelengths: {len(self.camera_wavelengths)} bands ({self.camera_wavelengths[0]}-{self.camera_wavelengths[-1]}nm)")
        print(f"   Data directory: {self.BASE_DIRS['processed'].parent}")

    def setup_directories(self):
        """Create all required directories"""
        for dir_path in self.BASE_DIRS.values():
            dir_path.mkdir(parents=True, exist_ok=True)

    def get_buffer_wavelength_indices(self, target_range=(400, 800), buffer_bands=2):
        """Get wavelength indices with buffer bands OUTSIDE the target range for proper derivative coverage"""
        wavelengths_array = np.array(self.camera_wavelengths)
        
        # Find closest indices to target range
        target_start_idx = np.argmin(np.abs(wavelengths_array - target_range[0]))
        target_end_idx = np.argmin(np.abs(wavelengths_array - target_range[1]))
        
        # Add buffer bands
        buffer_start = max(0, target_start_idx - buffer_bands)  # Go LOWER in wavelength
        buffer_end = min(len(wavelengths_array) - 1, target_end_idx + buffer_bands)  # Go HIGHER in wavelength
        
        print(f"🔍 Buffer band calculation:")
        print(f"   Target range: {target_range[0]}-{target_range[1]}nm")
        print(f"   Target indices: {target_start_idx}-{target_end_idx}")
        print(f"   Target wavelengths: {wavelengths_array[target_start_idx]:.1f}-{wavelengths_array[target_end_idx]:.1f}nm")
        print(f"   Buffer indices: {buffer_start}-{buffer_end}")
        print(f"   Buffer wavelengths: {wavelengths_array[buffer_start]:.1f}-{wavelengths_array[buffer_end]:.1f}nm")
        print(f"   Buffer bands added: {target_start_idx - buffer_start} before, {buffer_end - target_end_idx} after")
        
        return {
            'buffer_start': buffer_start,
            'buffer_end': buffer_end,
            'target_start': target_start_idx,
            'target_end': target_end_idx,
            'buffer_wavelengths': wavelengths_array[buffer_start:buffer_end+1],
            'target_wavelengths': wavelengths_array[target_start_idx:target_end_idx+1]
        }

    def get_wavelength_ranges_for_processing(self):
        """Define wavelength ranges for each processing level with progressive buffer removal"""
        buffer_info = self.get_buffer_wavelength_indices(buffer_bands=2)  # 2 buffer bands
        
        # Raw: full buffer range (e.g., 395-805nm)
        raw_wavelengths = buffer_info['buffer_wavelengths']
        
        # Smoothed: remove 1 band from each end (e.g., 397-803nm)
        smoothed_start = buffer_info['buffer_start'] + 1
        smoothed_end = buffer_info['buffer_end'] - 1
        smoothed_wavelengths = np.array(self.camera_wavelengths)[smoothed_start:smoothed_end+1]
        
        # Normalized: same as smoothed (e.g., 397-803nm)
        normalized_wavelengths = smoothed_wavelengths
        
        # 1st derivative: remove another band from each end (e.g., 399-801nm)
        der1_start = smoothed_start + 1
        der1_end = smoothed_end - 1
        der1_base_wavelengths = np.array(self.camera_wavelengths)[der1_start:der1_end+1]
        
        # Calculate mid-points for 1st derivative
        der1_wavelengths = []
        for i in range(len(der1_base_wavelengths) - 1):
            mid_point = (der1_base_wavelengths[i] + der1_base_wavelengths[i + 1]) / 2
            der1_wavelengths.append(mid_point)
        der1_wavelengths = np.array(der1_wavelengths)
        
        # 2nd derivative: remove final buffer band from each end (e.g., 401-799nm ≈ 400-800nm)
        der2_start = der1_start + 1
        der2_end = der1_end - 1
        der2_base_wavelengths = np.array(self.camera_wavelengths)[der2_start:der2_end+1]
        
        # Calculate mid-points for 2nd derivative
        der2_wavelengths = []
        for i in range(len(der2_base_wavelengths) - 1):
            mid_point = (der2_base_wavelengths[i] + der2_base_wavelengths[i + 1]) / 2
            der2_wavelengths.append(mid_point)
        der2_wavelengths = np.array(der2_wavelengths)
        
        return {
            'raw': raw_wavelengths,                    # 395-805nm (191 bands)
            'smoothed': smoothed_wavelengths,          # 397-803nm (189 bands)
            'normalized': normalized_wavelengths,      # 397-803nm (189 bands)
            'der1': der1_wavelengths,                 # ~398-802nm (188 mid-points)
            'der2': der2_wavelengths                  # ~400-800nm (187 mid-points)
        }

    def interactive_menu_by_stage(self):
        """Stage-specific interactive menu with manual step selection"""
        
        if not self.camera_type:
            self.select_camera()
        
        # Manual step selection FIRST
        print("\n" + "="*60)
        print("PIPELINE STEP SELECTION")
        print("="*60)
        print("Available steps:")
        print("  1. Spatial/Spectral Reduction (from raw .hdr files)")
        print("  2. Pixel Extraction (from reduced .bil files)")
        print("  3. Spectral Processing (from extracted CSV files)")
        print("  4. Summary Generation (from processed files)")
        
        while True:
            user_choice = input("\nWhich step do you want to start from (1-4): ").strip()
            try:
                chosen_step = int(user_choice)
                if chosen_step in [1, 2, 3, 4]:
                    self.start_step = chosen_step
                    break
                else:
                    print("❌ Please choose between 1 and 4")
            except ValueError:
                print("❌ Please enter a valid number")
        
        # Sub-menu for Step 3: Spectral Processing - REMOVE STEP 6
        if self.start_step == 3:
            print("\n" + "="*50)
            print("SPECTRAL PROCESSING SUB-MENU")
            print("="*50)
            print("Available processing levels:")
            print("  1. Raw Data Processing (from extracted CSV) → runs through all levels")
            print("  2. Smoothing (from raw processed data) → runs through remaining levels")
            print("  3. Normalization (from smoothed data) → runs through remaining levels")
            print("  4. 1st Derivative (from normalized data) → runs through remaining levels")
            print("  5. 2nd Derivative (from 1st derivative data) → final level only")
            
            while True:
                spectral_choice = input("\nWhich processing level to start from (1-5): ").strip()
                try:
                    spectral_step = int(spectral_choice)
                    if spectral_step in [1, 2, 3, 4, 5]:
                        self.config['spectral_start_step'] = spectral_step
                        break
                    else:
                        print("❌ Please choose between 1 and 5")
                except ValueError:
                    print("❌ Please enter a valid number")
            
            # Show what will be processed
            step_names = {
                1: "Raw Data Processing",
                2: "Smoothing", 
                3: "Normalization",
                4: "1st Derivative",
                5: "2nd Derivative"
            }
            
            print(f"\n🎯 Starting from: {step_names[spectral_step]}")
            if spectral_step < 5:
                remaining_steps = list(range(spectral_step, 6))
                step_list = " → ".join([str(s) for s in remaining_steps])
                print(f"   Will process steps: {step_list}")
            else:
                print(f"   Will process: Step 5 only")
        else:
            # Default to complete processing for other steps (start from step 1)
            self.config['spectral_start_step'] = 1
        
        print(f"\n🎯 Starting from Step {self.start_step}")
        
        print("\n" + "="*60)
        print(f"PIPELINE CONFIGURATION - {self.camera_type.upper()}")
        print("="*60)
        
        # Only show configuration for steps that will actually run
        
        # Stage 1: Reduction Configuration (only if starting from step 1)
        if self.start_step <= 1:
            print("\n🔧 STAGE 1: SPATIAL/SPECTRAL REDUCTION")
            print("-" * 40)
            
            # Input directory (only needed for Stage 1)
            while True:
                input_dir = input("Input directory path (raw .hdr files): ").strip().strip('"')
                if os.path.isdir(input_dir):
                    self.config['input_dir'] = Path(input_dir)
                    break
                else:
                    print(f"❌ Directory not found: {input_dir}")
            
            # Reduction parameters
            self.config['threshold'] = self.get_float_input("Sample detection threshold", 0.2, 0.1, 0.5)
            self.config['brightest_percent'] = self.get_float_input("Keep middle X% of pixels by brightness", 70.0, 50.0, 90.0)
            self.config['remove_brightest'] = self.get_float_input("Remove top X% brightest pixels", 5.0, 1.0, 10.0)
            
            # Spectral filtering with camera-aware defaults
            buffer_info = self.get_buffer_wavelength_indices()
            print(f"\n🔍 Camera range: {self.camera_wavelengths[0]}-{self.camera_wavelengths[-1]}nm")
            print(f"   Target range: {buffer_info['target_wavelengths'][0]:.1f}-{buffer_info['target_wavelengths'][-1]:.1f}nm")
            print(f"   With buffers: {buffer_info['buffer_wavelengths'][0]:.1f}-{buffer_info['buffer_wavelengths'][-1]:.1f}nm")
            
            filter_input = input("Apply spectral filter (400-800nm with buffer bands)? (y/n) [y]: ").strip().lower()
            self.config['spectral_filter'] = filter_input not in ['n', 'no']
            
            boundary_input = input("🖼️ Generate boundary images? (y/n) [n]: ").strip().lower()
            self.config['show_boundaries'] = boundary_input in ['y', 'yes']
        
        # Stage 2: Extraction Configuration (only if starting from step 1 or 2)
        if self.start_step <= 2:
            print("\n🔧 STAGE 2: PIXEL EXTRACTION")
            print("-" * 40)
            print("📄 Format: CSV (automatic)")
            print("📍 Coordinates: Not included (automatic)")
            
            self.config['extraction_format'] = 'csv'  # Always CSV
            self.config['include_coordinates'] = False  # NO coordinates needed
        
        # Stage 3: Processing Configuration (only if starting from step 1, 2, or 3)
        if self.start_step <= 3:
            print("\n🔧 STAGE 3: SPECTRAL PROCESSING")
            print("-" * 40)
            
            # Show selected spectral processing steps
            if self.config['spectral_start_step'] == 6:
                print("🔄 Processing: All levels (Raw → Smoothed → Normalized → 1st Der → 2nd Der)")
            else:
                step_names = {
                    1: "Raw Data Processing",
                    2: "Smoothing", 
                    3: "Normalization",
                    4: "1st Derivative",
                    5: "2nd Derivative"
                }
                start_name = step_names[self.config['spectral_start_step']]
                print(f"🔄 Processing: Starting from {start_name}")
            
            figures_input = input("📊 Generate figures for processed levels? (y/n) [y]: ").strip().lower()
            self.config['skip_figures'] = figures_input in ['n', 'no']
        
        # Stage 4: Summary Configuration (only if starting from step 1, 2, 3, or 4)
        if self.start_step <= 4:
            print("\n🔧 STAGE 4: SUMMARY GENERATION")
            print("-" * 40)
            print("📄 Format: CSV (automatic)")
            
            self.config['summary_format'] = 'csv'  # Always CSV for combined summaries
        
        # General Performance Settings (always show)
        print("\n🔧 PERFORMANCE SETTINGS")
        print("-" * 40)
        
        reprocess_input = input("🔄 Reprocess existing files? (y/n) [n]: ").strip().lower()
        self.config['force_reprocess'] = reprocess_input in ['y', 'yes']
        
        self.config['use_parallel'] = True
        self.config['max_workers'] = 'auto'
        self.config['csv_chunksize'] = 15000
        
        return True

    def get_float_input(self, prompt, default, min_val=None, max_val=None):
        """Get float input with validation"""
        while True:
            try:
                value = input(f"{prompt} (default: {default}): ").strip()
                if not value:
                    return default
                value = float(value)
                if min_val is not None and value < min_val:
                    print(f"❌ Value must be >= {min_val}")
                    continue
                if max_val is not None and value > max_val:
                    print(f"❌ Value must be <= {max_val}")
                    continue
                return value
            except ValueError:
                print("❌ Please enter a valid number")

    def get_yes_no(self, prompt, default=True):
        """Get yes/no input"""
        default_str = "Y/n" if default else "y/N"
        while True:
            response = input(f"{prompt} ({default_str}): ").strip().lower()
            if not response:
                return default
            if response in ['y', 'yes', 'true', '1']:
                return True
            elif response in ['n', 'no', 'false', '0']:
                return False
            else:
                print("❌ Please enter y/n")

    def extract_spectral_matrix(self, input_file):
        """Extract all valid pixels with full spectral information - EXACT COPY from working file"""
        print(f"Loading: {input_file}")
        
        input_path = Path(input_file)
        
        # Handle different file scenarios
        if input_path.suffix.lower() == '.bil':
            # Case 1: We have a .bil file, look for corresponding header file
            # Try .bil.hdr first, then .hdr
            bil_hdr_file = input_path.with_suffix('.bil.hdr')
            hdr_file = input_path.with_suffix('.hdr')
            
            if bil_hdr_file.exists():
                print(f"Using .bil data file with .bil.hdr header: {bil_hdr_file}")
                img = spectral.open_image(str(bil_hdr_file))
            elif hdr_file.exists():
                print(f"Using .bil data file with .hdr header: {hdr_file}")
                img = spectral.open_image(str(hdr_file))
            else:
                # Try to open .bil directly
                try:
                    img = spectral.open_image(str(input_file))
                except Exception as e:
                    raise FileNotFoundError(f"No .hdr or .bil.hdr file found for {input_file} and direct .bil open failed: {e}")
        
        elif input_path.suffix.lower() == '.hdr':
            # Case 2: We have a .hdr file, open it directly
            print(f"Using .hdr file: {input_file}")
            img = spectral.open_image(str(input_file))
        
        else:
            # Case 3: Unknown extension, try direct open
            try:
                img = spectral.open_image(str(input_file))
            except Exception as e:
                raise ValueError(f"Unsupported file type: {input_path.suffix}. Error: {e}")
        
        data = img.load()
        
        print(f"Image shape: {data.shape}")
        print(f"Data type: {data.dtype}")
        print(f"Data range: {np.nanmin(data):.4f} to {np.nanmax(data):.4f}")
        
        # Find valid pixels (not NaN)
        # Check first band for NaN mask (assuming all bands have same mask)
        valid_mask = ~np.isnan(data[:, :, 0])
        # FORCE 2D - remove any extra dimensions
        valid_mask = np.squeeze(valid_mask)
        # Ensure it's exactly 2D
        if valid_mask.ndim != 2:
            print(f"Warning: valid_mask has {valid_mask.ndim} dimensions, reshaping to 2D")
            valid_mask = valid_mask.reshape(data.shape[0], data.shape[1])

        valid_pixel_count = np.sum(valid_mask)
        
        print(f"Valid pixels: {valid_pixel_count:,} / {data.shape[0] * data.shape[1]:,} ({100*valid_pixel_count/(data.shape[0]*data.shape[1]):.1f}%)")
        
        if valid_pixel_count == 0:
            raise ValueError("No valid pixels found in image!")
        
        # Get coordinates of valid pixels
        valid_coords = np.where(valid_mask)
        # Make sure we're getting the expected number of coordinate arrays
        if len(valid_coords) != 2:
            print(f"Warning: Unexpected coordinate dimensionality ({len(valid_coords)}), adjusting...")
            # Handle different dimensionality
            if len(valid_coords) > 2:
                # Use just the first two dimensions if there are more
                rows, cols = valid_coords[0], valid_coords[1]
            else:
                # Create synthetic coordinates if there's only one dimension
                rows = valid_coords[0]
                cols = np.zeros_like(rows)
        else:
            # Normal 2D case
            rows, cols = valid_coords
        
        # Extract spectral data for valid pixels more safely
        try:
            # Original method
            spectral_matrix = data[valid_mask, :]
        except IndexError:
            print(f"Warning: Using alternative extraction method due to dimensionality issues")
            # Alternative extraction method
            rows_flat, cols_flat = rows.flatten(), cols.flatten()
            bands = data.shape[2]
            spectral_matrix = np.zeros((len(rows_flat), bands))
            
            # Extract each pixel manually
            for i, (r, c) in enumerate(zip(rows_flat, cols_flat)):
                spectral_matrix[i, :] = data[r, c, :]
        
        print(f"Spectral matrix shape: {spectral_matrix.shape}")
        print(f"Memory usage: {spectral_matrix.nbytes / (1024**2):.1f} MB")

        print(f"Detailed shape info:")
        print(f" - data shape: {data.shape}")
        print(f" - valid_mask shape: {valid_mask.shape}")
        print(f" - valid_mask dtype: {valid_mask.dtype}")
        print(f" - valid_coords length: {len(valid_coords)}")
        
        # Verify no NaN values in extracted data
        nan_count = np.sum(np.isnan(spectral_matrix))
        if nan_count > 0:
            print(f"⚠️ Warning: {nan_count} NaN values found in extracted spectral matrix")
        
        result = {'spectral_matrix': spectral_matrix}
        
        # Include coordinates if requested
        if self.config.get('include_coordinates', False):
            coordinates = np.column_stack([rows, cols])
            result['coordinates'] = coordinates
            print(f"Coordinates shape: {coordinates.shape}")
        
        # Include metadata with FILE'S wavelengths (not camera wavelengths)
        metadata = {
            'original_shape': data.shape,
            'valid_pixel_count': valid_pixel_count,
            'total_pixel_count': data.shape[0] * data.shape[1],
            'input_file': str(input_file),
            'camera_type': self.camera_type
        }
        
        # Use FILE metadata wavelengths if available
        if 'wavelength' in img.metadata:
            wavelengths = [float(w) for w in img.metadata['wavelength']]
            metadata['wavelengths'] = wavelengths
            metadata['wavelength_range'] = [min(wavelengths), max(wavelengths)]
            print(f"Using {len(wavelengths)} file wavelengths: {min(wavelengths):.1f}-{max(wavelengths):.1f}nm")
        else:
            # Fallback to camera wavelengths only if file has no metadata
            actual_bands = data.shape[2]
            used_wavelengths = self.camera_wavelengths[:actual_bands]
            metadata['wavelengths'] = used_wavelengths
            metadata['wavelength_range'] = [used_wavelengths[0], used_wavelengths[-1]]
            print(f"Using {len(used_wavelengths)} camera wavelengths: {used_wavelengths[0]:.1f}-{used_wavelengths[-1]:.1f}nm")
        
        result['metadata'] = metadata
        return result

    def save_spectral_data(self, data_dict, output_path, format='csv'):
        """Save spectral data using ACTUAL wavelengths as headers"""
        output_path = Path(output_path)
        
        if format == 'csv':
            output_file = output_path.with_suffix('.csv')
            spectral_df = pd.DataFrame(data_dict['spectral_matrix'])
            
            # Use ACTUAL camera wavelengths as headers
            if 'metadata' in data_dict and 'wavelengths' in data_dict['metadata']:
                wavelengths = data_dict['metadata']['wavelengths']
                spectral_df.columns = [f"{w:.4f}nm" for w in wavelengths]  # Keep all decimal places
            else:
                spectral_df.columns = [f"band_{i}" for i in range(spectral_df.shape[1])]
            
            # NO coordinates - just spectral data
            final_df = spectral_df
            
        if self.optimized_csv_write(final_df, output_file, skip_existing=not self.config.get('force_reprocess', False)):
            print(f"✓ Saved to CSV: {output_file}")
            print(f"   Using {len(wavelengths) if 'wavelengths' in data_dict['metadata'] else final_df.shape[1]} calibrated wavelengths")
            return output_file 
        
        return output_file

    def spatial_reduction(self, data: np.ndarray, metadata: dict, output_path: str):
        """Spatial reduction using camera-specific wavelength filtering with buffer bands"""
        threshold = self.config['threshold']
        brightest_percent = self.config['brightest_percent']
        remove_brightest = self.config['remove_brightest']
        spectral_filter = self.config['spectral_filter']
        show_boundaries = self.config['show_boundaries']
        create_input_preview = not self.config.get('no_input_preview', False)
        
        print(f"Spatial reduction (threshold: {threshold}, keep middle {brightest_percent}% after removing top {remove_brightest}%)")
        if spectral_filter:
            print("SPECTRAL FILTERING: Will keep only 400-800nm bands with buffer bands")
        print(f"Input shape: {data.shape}")
        
        # Generate input preview
        if create_input_preview:
            try:
                preview_path = self.generate_input_preview(data, metadata, output_path)
                print(f"Input preview generated: {preview_path}")
            except Exception as e:
                print(f"⚠️ Warning: Could not generate input preview: {e}")
        
        # Apply spectral filtering using ACTUAL camera wavelengths WITH BUFFER BANDS
        if spectral_filter:
            print("Starting spectral filtering with buffer bands...")
            
            # Use our camera wavelengths instead of metadata wavelengths
            wavelengths = np.array(self.camera_wavelengths[:data.shape[2]])
            
            # Get buffer band indices (includes buffer bands for derivative calculations)
            buffer_info = self.get_buffer_wavelength_indices()
            buffer_mask = np.zeros(len(wavelengths), dtype=bool)
            buffer_mask[buffer_info['buffer_start']:buffer_info['buffer_end']+1] = True
            
            # Apply buffer band filtering
            buffer_bands = np.where(buffer_mask)[0]
            
            if len(buffer_bands) > 0:
                data = data[:, :, buffer_bands]
                filtered_wavelengths = wavelengths[buffer_bands]
                
                # Update metadata with ACTUAL wavelengths
                new_metadata = metadata.copy()
                new_metadata['wavelength'] = [str(w) for w in filtered_wavelengths]
                new_metadata['bands'] = len(buffer_bands)
                new_metadata['camera_type'] = self.camera_type
                metadata = new_metadata
                
                print(f"Spectral filtering applied:")
                print(f"  Original bands: {len(wavelengths)} ({wavelengths[0]:.1f}-{wavelengths[-1]:.1f}nm)")
                print(f"  Buffer bands: {len(buffer_bands)} ({filtered_wavelengths[0]:.1f}-{filtered_wavelengths[-1]:.1f}nm)")
                print(f"  Target range: {buffer_info['target_wavelengths'][0]:.1f}-{buffer_info['target_wavelengths'][-1]:.1f}nm")
                print(f"  New shape: {data.shape}")
                print(f"  Spectral reduction: {100*(1-len(buffer_bands)/len(wavelengths)):.1f}%")
        
        rows, cols, bands = data.shape
        center_y, center_x = rows // 2, cols // 2
        
        # Data validity checks
        if np.all(np.isnan(data)):
            print("⚠️ ERROR: All data values are NaN")
            return False
        
        valid_pixels = np.sum(~np.isnan(data))
        total_pixels = data.size
        valid_percentage = (valid_pixels / total_pixels) * 100
        
        print(f"Data validity: {valid_pixels:,}/{total_pixels:,} valid pixels ({valid_percentage:.1f}%)")
        
        if valid_percentage < 5:
            print(f"⚠️ ERROR: Too few valid pixels ({valid_percentage:.1f}%)")
            return False
        
        # Create grayscale and masks
        grayscale = np.nanmean(data, axis=2)
        basic_mask = (~np.isnan(grayscale)) & (grayscale > threshold)
        
        sample_pixels = grayscale[basic_mask]
        if len(sample_pixels) > 0:
            median_brightness = np.median(sample_pixels)
            std_brightness = np.std(sample_pixels)
            
            extreme_bright_threshold = median_brightness + 2.5 * std_brightness
            low_percentile = 100 - brightest_percent - remove_brightest
            brightness_low = np.percentile(sample_pixels, low_percentile)
            
            final_mask = basic_mask & (grayscale >= brightness_low) & (grayscale <= extreme_bright_threshold)
            brightness_high = extreme_bright_threshold
            
            print(f"Brightness filtering:")
            print(f"  Basic sample pixels: {np.sum(basic_mask)}")
            print(f"  Middle pixels (filtered): {np.sum(final_mask)}")
            print(f"  Reduction from brightness filtering: {100*(1-np.sum(final_mask)/np.sum(basic_mask)):.1f}%")
        else:
            final_mask = basic_mask
            brightness_low = threshold
            brightness_high = np.nanmax(grayscale) if not np.all(np.isnan(grayscale)) else threshold
        
        # Boundary detection
        thresholded_spectrum = grayscale.copy()
        thresholded_spectrum[~final_mask] = 0
        
        boundary_distances = []
        boundary_points = []
        
        for angle_deg in range(360):
            angle_rad = np.radians(angle_deg)
            dx = np.cos(angle_rad)
            dy = np.sin(angle_rad)
            
            distance = 0
            while True:
                distance += 1
                next_x = center_x + distance * dx
                next_y = center_y + distance * dy
                ix, iy = int(round(next_x)), int(round(next_y))
                
                if ix < 0 or ix >= cols or iy < 0 or iy >= rows or thresholded_spectrum[iy, ix] == 0:
                    boundary_distances.append(distance)
                    boundary_points.append((iy, ix))
                    break
        
        # Create final sample mask
        sample_mask = np.zeros((rows, cols), dtype=bool)
        for row in range(rows):
            for col in range(cols):
                pixel_distance = np.sqrt((row - center_y)**2 + (col - center_x)**2)
                if col == center_x and row == center_y:
                    angle_deg = 0
                else:
                    angle_rad = np.arctan2(row - center_y, col - center_x)
                    angle_deg = int(np.degrees(angle_rad)) % 360
                
                boundary_dist = boundary_distances[angle_deg]
                if pixel_distance <= boundary_dist * 0.95 and final_mask[row, col]:
                    sample_mask[row, col] = True
        
        # CHECK IF SAMPLE MASK HAS ANY VALID PIXELS
        if not np.any(sample_mask):
            print("⚠️ ERROR: No valid sample pixels found after boundary detection!")
            print("   This might indicate the sample is too small or the threshold is too high.")
            print(f"   Try lowering the threshold (current: {threshold}) or adjusting brightness filtering.")
            return False
        
        # Generate boundary visualization if requested
        if show_boundaries:
            try:
                self.generate_boundary_visualization(data, sample_mask, boundary_points, output_path)
            except Exception as e:
                print(f"⚠️ Warning: Could not generate boundary visualization: {e}")
        
        # Get bounding box and crop - WITH ERROR CHECKING
        sample_coords = np.where(sample_mask)
        
        if len(sample_coords[0]) == 0 or len(sample_coords[1]) == 0:
            print("⚠️ ERROR: No sample coordinates found for cropping!")
            return False
        
        min_y = np.min(sample_coords[0])
        max_y = np.max(sample_coords[0])
        min_x = np.min(sample_coords[1])
        max_x = np.max(sample_coords[1])
        
        cropped_data = data[min_y:max_y+1, min_x:max_x+1, :]
        cropped_mask = sample_mask[min_y:max_y+1, min_x:max_x+1]
        
        final_cropped = cropped_data.copy().astype(np.float32)
        final_cropped[~cropped_mask, :] = np.nan
        
        print(f"Reduced shape: {final_cropped.shape}")
        print(f"Sample pixels with data: {np.sum(cropped_mask)}")
        
        # Save the reduced data - PRESERVE ORIGINAL FORMAT
        try:
            output_hdr = output_path + '.hdr'
            
            new_metadata = metadata.copy()
            new_metadata['lines'] = final_cropped.shape[0]
            new_metadata['samples'] = final_cropped.shape[1]
            new_metadata['bands'] = final_cropped.shape[2]
            new_metadata['interleave'] = 'bil'
            
            final_cropped = final_cropped.astype(np.float32)
            
            spectral.envi.save_image(output_hdr, final_cropped, 
                                metadata=new_metadata, 
                                force=True, 
                                ext='')
            
            # Rename files to .bil/.bil.hdr format - EXACTLY LIKE PIPELINE12
            bil_target = output_path + '.bil'
            hdr_target = output_path + '.bil.hdr'
            
            created_files = []
            for ext in ['', '.bil', '.bip', '.bsq']:
                test_file = output_path + ext
                if os.path.exists(test_file):
                    created_files.append(test_file)
            
            if created_files and not os.path.exists(bil_target):
                os.rename(created_files[0], bil_target)
                
            if os.path.exists(output_hdr) and output_hdr != hdr_target:
                os.rename(output_hdr, hdr_target)
            
            # Verify
            test_img = spectral.open_image(hdr_target)
            test_data = test_img.load()
            
            if test_data.shape == final_cropped.shape:
                print("✓ Verification successful!")
                return True
            else:
                print(f"⚠️ Shape mismatch: {test_data.shape} vs {final_cropped.shape}")
                return False
                
        except Exception as e:
            print(f"Error saving: {e}")
            return False

    def generate_input_preview(self, data: np.ndarray, metadata: dict, output_path: str):
        """Generate and save RGB preview image"""
        print("Generating input preview image...")
        
        wavelengths = metadata.get('wavelength', [])
        rgb_preview = self.create_rgb_preview(data, wavelengths, natural_color=True)
        
        contrast = 1.0
        rgb_preview = ((rgb_preview - 0.5) * contrast) + 0.5
        rgb_preview = np.clip(rgb_preview, 0, 1)
        rgb_preview = rgb_preview * 2.2
        
        plt.figure(figsize=(10, 8))
        plt.imshow(rgb_preview, interpolation='bilinear')
        plt.title("Input Hyperspectral Data (RGB Preview)", fontsize=14)
        plt.axis('off')
        
        rows, cols, bands = data.shape
        info_text = f"Shape: {rows} × {cols} × {bands}\n"
        
        if wavelengths and len(wavelengths) > 0:
            try:
                wave_floats = [float(w) for w in wavelengths]
                info_text += f"Wavelength range: {min(wave_floats):.1f} - {max(wave_floats):.1f}nm\n"
                
                wavelengths_array = np.array(wave_floats)
                r_band = np.argmin(np.abs(wavelengths_array - 641.0))
                g_band = np.argmin(np.abs(wavelengths_array - 550.9))
                b_band = np.argmin(np.abs(wavelengths_array - 460.2))
                
                info_text += f"RGB bands: R={wavelengths_array[r_band]:.1f}nm, "
                info_text += f"G={wavelengths_array[g_band]:.1f}nm, "
                info_text += f"B={wavelengths_array[b_band]:.1f}nm\n"
            except:
                pass
        
        info_text += f"Data range: {np.nanmin(data):.4f} to {np.nanmax(data):.4f}"
        
        plt.figtext(0.02, 0.02, info_text, fontsize=10, 
                    bbox=dict(facecolor='white', alpha=0.8, boxstyle="round,pad=0.5"),
                    verticalalignment='bottom')
        
        preview_path = output_path + '_RGB.png'
        plt.savefig(preview_path, dpi=200, bbox_inches='tight', 
                    facecolor='white', edgecolor='none')
        plt.close()
        print(f"✓ Saved natural color preview: {preview_path}")
        return preview_path

    def create_rgb_preview(self, data: np.ndarray, wavelengths: list = None, natural_color: bool = True):
        """Create RGB preview from hyperspectral data matching Spectranon exactly"""
        if wavelengths is None or len(wavelengths) == 0:
            num_bands = data.shape[2]
            r_band = int(num_bands * 0.75)
            g_band = int(num_bands * 0.45) 
            b_band = int(num_bands * 0.15)
        else:
            wavelengths = np.array([float(w) for w in wavelengths])
            r_band = np.argmin(np.abs(wavelengths - 641.0))
            g_band = np.argmin(np.abs(wavelengths - 550.9))
            b_band = np.argmin(np.abs(wavelengths - 460.2))
        
        rgb = np.zeros((data.shape[0], data.shape[1], 3))
        rgb[:, :, 0] = np.squeeze(data[:, :, r_band])
        rgb[:, :, 1] = np.squeeze(data[:, :, g_band])
        rgb[:, :, 2] = np.squeeze(data[:, :, b_band])
        
        if natural_color:
            for i in range(3):
                band = rgb[:, :, i]
                valid_data = band[~np.isnan(band)]
                
                if len(valid_data) > 0:
                    min_val = np.min(valid_data)
                    max_val = np.max(valid_data)
                    
                    if max_val > min_val:
                        rgb[:, :, i] = (band - min_val) / (max_val - min_val)
                    else:
                        rgb[:, :, i] = 0.5
            
            rgb = np.clip(rgb, 0, 1)
            
            # Color balance adjustment
            rgb[:, :, 0] *= 0.62  # Reduce red slightly
            rgb[:, :, 1] *= 0.63  # Reduce green slightly  
            rgb[:, :, 2] *= 1.40  # Boost blue
            
            rgb = np.clip(rgb, 0, 1)
            
        return rgb

    def generate_boundary_visualization(self, data: np.ndarray, sample_mask: np.ndarray, boundary_points: list, output_path: str):
        """Generate boundary visualization image"""
        try:
            wavelengths = self.camera_wavelengths[:data.shape[2]]
            rgb_preview = self.create_rgb_preview(data, wavelengths, natural_color=True)
            
            # Create overlay
            overlay = rgb_preview.copy()
            
            # Highlight boundary points in red
            for point in boundary_points:
                y, x = point
                if 0 <= y < overlay.shape[0] and 0 <= x < overlay.shape[1]:
                    overlay[y, x, :] = [1, 0, 0]  # Red
            
            # Show sample mask as semi-transparent overlay
            mask_overlay = np.zeros_like(overlay)
            mask_overlay[:, :, 1] = sample_mask.astype(float) * 0.3  # Green tint
            
            final_overlay = np.clip(overlay + mask_overlay, 0, 1)
            
            plt.figure(figsize=(12, 8))
            plt.imshow(final_overlay)
            plt.title("Sample Boundary Detection", fontsize=14)
            plt.axis('off')
            
            boundary_path = output_path + '_boundaries.png'
            plt.savefig(boundary_path, dpi=200, bbox_inches='tight')
            plt.close()
            
            print(f"✓ Saved boundary visualization: {boundary_path}")
            
        except Exception as e:
            print(f"⚠️ Warning: Could not create boundary visualization: {e}")

    def process_raw_data(self, csv_files):
        """Process raw CSV data using camera-specific wavelengths with buffer bands"""
        print("Processing raw data...")
        
        main_data_df = []
        wavelength_ranges = self.get_wavelength_ranges_for_processing()
        
        for csv_file in csv_files:
            try:
                print(f"🔄 Processing raw data for: {csv_file.name}")
                
                # Read the CSV file with error handling
                try:
                    df = pd.read_csv(csv_file)
                except Exception:
                    df = pd.read_csv(csv_file, engine='python')
                
                # Remove coordinate columns (coordinates not needed)
                coordinate_cols = ['row', 'col']
                spectral_cols = [col for col in df.columns if col not in coordinate_cols]
                
                # Get just the spectral data (pixels × wavelengths)
                spectral_data = df[spectral_cols]
                
                # TRANSPOSE: wavelengths become rows, pixels become columns
                transposed_data = spectral_data.T
                
                # Use ACTUAL camera wavelengths for raw data (with buffer bands)
                raw_wavelengths = wavelength_ranges['raw']
                num_spectral_cols = min(len(spectral_data.columns), len(raw_wavelengths))
                wavelength_labels = [f"{w:.4f}nm" for w in raw_wavelengths[:num_spectral_cols]]
                
                # Create all pixel columns at once
                pixel_cols = {}
                for i, pixel_data in enumerate(transposed_data.columns):
                    pixel_cols[f'Bloom_Pixels_{i}'] = transposed_data.iloc[:num_spectral_cols, i].values
                
                # Create result dataframe with ACTUAL wavelengths
                result_df = pd.DataFrame({
                    'Wavelengths': wavelength_labels,
                    **pixel_cols  
                })
                
                print(f"   Using {len(wavelength_labels)} calibrated wavelengths: {raw_wavelengths[0]:.1f}-{raw_wavelengths[-1]:.1f}nm")
                
                # SPECIALIZED NAMING - SAME AS HYPERSPEC_PIPELINE12
                file_stem = csv_file.stem if csv_file.stem else csv_file.name.replace('.csv', '')

                # FIXED: Remove _reduced tags before adding _raw
                file_stem = file_stem.replace('_reduced', '')           # Remove _reduced
                file_name = file_stem + '_raw'                          # Add _raw

                file_name = self.clean_file_name(file_name)
                
                genus_species = self.parse_filename_for_directory(file_name)
                
                # Create directory
                genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                genus_species_dir.mkdir(parents=True, exist_ok=True)
                
                # Save CSV with clean naming
                output_file_name = f"{file_name}.csv" 
                output_file_path = genus_species_dir / output_file_name
                
                if self.optimized_csv_write(result_df, output_file_path, skip_existing=not self.config.get('force_reprocess', False)):
                    print(f"💾 Saved pixel matrix CSV: {output_file_path}")
                    print(f"   Format: {len(wavelength_labels)} wavelengths × {len(pixel_cols)} pixels")
                    csv_was_written = True
                else:
                    csv_was_written = False
                
                main_data_df.append(result_df)

                # CREATE SUMMARY FILE - TRANSPOSED FORMAT WITH MULTIPLE TABS (SAME AS HYPERSPEC_PIPELINE12)
                pixel_cols = [col for col in result_df.columns if col.startswith('Bloom_Pixels_') and not col.endswith(('_Mean', '_Std', '_Min', '_Max'))]
                pixel_data = result_df[pixel_cols]

                # Calculate all statistics
                mean_values = pixel_data.mean(axis=1)
                std_values = pixel_data.std(axis=1)
                min_values = pixel_data.min(axis=1)
                max_values = pixel_data.max(axis=1)

                clean_sample_name = file_name.replace('_raw', '') 

                # Create base metadata using SPECIALIZED NAMING
                components = self.parse_sample_components(clean_sample_name)
                base_data = {
                    'Processing_Level': 'Raw',
                    'Genus': components['Genus'],
                    'Species': components['Species'], 
                    'Strain_ID': components['Strain_ID'],
                    'Class': components['Class'],
                    'Habitat': components['Habitat'],
                    'Date': components['Date'],
                    'Replicate': components['Replicate'],
                    'Concentration': components['Concentration']
                }

                # Create separate dataframes for each statistic - TRANSPOSED FORMAT
                summary_tabs = {}

                # Mean tab
                mean_data = base_data.copy()
                for i, wavelength in enumerate(result_df['Wavelengths']):
                    mean_data[wavelength] = mean_values.iloc[i]
                summary_tabs['Mean'] = pd.DataFrame([mean_data])

                # Std tab
                std_data = base_data.copy()
                for i, wavelength in enumerate(result_df['Wavelengths']):
                    std_data[wavelength] = std_values.iloc[i]
                summary_tabs['Std'] = pd.DataFrame([std_data])

                # Min tab
                min_data = base_data.copy()
                for i, wavelength in enumerate(result_df['Wavelengths']):
                    min_data[wavelength] = min_values.iloc[i]
                summary_tabs['Min'] = pd.DataFrame([min_data])

                # Max tab
                max_data = base_data.copy()
                for i, wavelength in enumerate(result_df['Wavelengths']):
                    max_data[wavelength] = max_values.iloc[i]
                summary_tabs['Max'] = pd.DataFrame([max_data])

                # Save all tabs to one Excel file
                summary_file_name = f"{file_name}_summary.xlsx"
                summary_file_path = genus_species_dir / summary_file_name

                with pd.ExcelWriter(summary_file_path, engine='openpyxl') as writer:
                    for tab_name, tab_df in summary_tabs.items():
                        tab_df.to_excel(writer, sheet_name=tab_name, index=False)

                print(f"💾 Saved raw summary with 4 tabs: {summary_file_path}")
                
                # FIGURE GENERATION - SAME AS HYPERSPEC_PIPELINE12
                if csv_was_written and not self.config.get('skip_figures', False):
                    figures_dir = genus_species_dir / "Figures"
                    figures_dir.mkdir(parents=True, exist_ok=True)
                    
                    # Calculate statistics for figure generation
                    pixel_cols = [col for col in result_df.columns if col.startswith('Bloom_Pixels_')]
                    pixel_data = result_df[pixel_cols]
                    
                    # Create stats dataframe for figure
                    stats_df = result_df[['Wavelengths']].copy()
                    stats_df['Bloom_Pixels_Mean'] = pixel_data.mean(axis=1)
                    stats_df['Bloom_Pixels_Std'] = pixel_data.std(axis=1)
                    
                    self.create_spectral_figure(stats_df, file_name, 'Raw Data', figures_dir)

            except Exception as e:
                print(f"❌ Error processing {csv_file}: {e}")
                continue
        
        return main_data_df, []

    def parse_sample_components(self, sample_name):
        """Parse sample name into components with date/replicate extraction and cleaning"""
        # Remove processing level suffixes FIRST for parsing
        clean_name = sample_name
        for suffix in ['_raw', '_smoothed', '_normalized', '_der1', '_der2']:
            clean_name = clean_name.replace(suffix, '')
        
        parts = clean_name.split('_')
        
        # Helper function to extract date and replicate
        def extract_date_and_replicate(parts_list):
            date_found = None
            replicate_found = None
            remaining_parts = []
            
            import re
            
            for part in parts_list:
                # Check if this part looks like a date (8 digits)
                if re.match(r'^\d{8}$', part):
                    # Convert MMDDYYYY to MM/DD/YYYY format
                    if len(part) == 8:
                        date_found = f"{part[:2]}/{part[2:4]}/{part[4:]}"
                    continue
                
                # Check if this part is a single digit (replicate)
                if re.match(r'^\d{1,2}$', part):
                    replicate_found = part
                    continue
                
                # Check if this part contains concentration info (like 25pct, 75pct)
                if re.match(r'^\d+pct$', part.lower()):
                    remaining_parts.append(part)
                    continue
                    
                # Keep other parts
                remaining_parts.append(part)
            
            return date_found, replicate_found, remaining_parts
        
        # Extract date and replicate from parts
        date_extracted, replicate_extracted, filtered_parts = extract_date_and_replicate(parts)
        
        # Initialize components with cleaned data
        components = {
            'Genus': filtered_parts[0] if len(filtered_parts) > 0 else '',
            'Species': filtered_parts[1] if len(filtered_parts) > 1 else '',
            'Strain_ID': filtered_parts[2] if len(filtered_parts) > 2 else '',
            'Class': filtered_parts[3] if len(filtered_parts) > 3 else '',
            'Habitat': filtered_parts[4] if len(filtered_parts) > 4 else '',
            'Date': date_extracted or '',  # Use extracted date
            'Replicate': replicate_extracted or '',  # Use extracted replicate
            'Concentration': filtered_parts[-1] if len(filtered_parts) > 0 and 'pct' in str(filtered_parts[-1]).lower() else ''
        }
        
        # Special handling for Water and Reference samples
        if len(filtered_parts) > 0:
            first_part = filtered_parts[0].lower()
            
            if first_part == 'water':
                components.update({
                    'Genus': 'Water',
                    'Species': '',
                    'Strain_ID': '',
                    'Class': '',
                    'Habitat': 'Control',
                    'Concentration': ''
                })
            elif first_part == 'reference':
                components.update({
                    'Genus': 'Reference',
                    'Species': '',
                    'Strain_ID': '',
                    'Class': '',
                    'Habitat': 'Standard',
                    'Concentration': ''
                })
        
        return components

    def clean_file_name(self, filename):
        """Clean filename for consistent naming - SAME AS HYPERSPEC_PIPELINE12"""
        # Handle None or empty filename
        if not filename:
            return 'Unknown'
        
        # Convert to string if not already
        filename = str(filename)
        
        # Remove file extension if present
        clean_name = filename.replace('.csv', '')
        
        # Replace problematic characters
        clean_name = re.sub(r'[<>:"/\\|?*]', '_', clean_name)
        
        # Remove multiple underscores
        clean_name = re.sub(r'_+', '_', clean_name)
        
        # Remove leading/trailing underscores
        clean_name = clean_name.strip('_')
        
        return clean_name if clean_name else 'Unknown'

    def parse_filename_for_directory(self, filename):
        """Parse filename to create genus_species directory structure with special handling for Water and Reference"""
        # Remove common suffixes
        clean_name = filename.replace('_reduced_spectral', '').replace('_spectral', '').replace('_reduced', '')
        
        # Split by underscores
        parts = clean_name.split('_')
        
        # Special handling for Water and Reference files
        if len(parts) >= 1:
            first_part = parts[0].lower()
            
            # If it starts with "water" (like Water_04292025_1), put it in "Water" folder
            if first_part == 'water':
                return 'Water'
            
            # If it starts with "reference" (like Reference_04292025_1), put it in "Reference" folder
            if first_part == 'reference':
                return 'Reference'
        
        # Handle normal organism files
        if len(parts) >= 2:
            # Check if first part looks like a genus (starts with capital letter)
            if parts[0][0].isupper():
                # Pattern: Genus_species_... or Genus_sp_...
                if len(parts) >= 2:
                    genus = parts[0]
                    species = parts[1]
                    return f"{genus}_{species}"
            else:
                # Pattern might be other controls, etc.
                return parts[0].capitalize()
        
        # Fallback: use first part or 'Unknown'
        return parts[0].capitalize() if parts else 'Unknown'

    def optimized_csv_write(self, df, file_path, skip_existing=True):
        """Optimized CSV writing with skip logic"""
        if skip_existing and file_path.exists() and not self.config.get('force_reprocess', False):
            print(f"⏭️  Skipping existing file: {file_path.name}")
            return False  # ← Change this to False when skipping!
            
        try:
            # Use optimized parameters for faster CSV writing
            df.to_csv(file_path, 
                    index=False, 
                    chunksize=self.config.get('csv_chunksize', 20000),
                    compression=None)  # No compression for speed
            return True
        except Exception as e:
            print(f"❌ Error writing CSV {file_path}: {e}")
            return False

    def process_dataframe_smoothed(self, df, file_name, genus_species_dir):
        """Apply center band weighted rolling mean smoothing and REMOVE 1 BAND FROM EACH END"""
        try:
            wavelength_ranges = self.get_wavelength_ranges_for_processing()
            
            # Get wavelengths and pixel columns
            wavelengths = df['Wavelengths']
            pixel_cols = [col for col in df.columns if col.startswith('Bloom_Pixels_') and not col.endswith(('_Mean', '_Std', '_Min', '_Max'))]
            
            # Convert wavelengths to numeric for filtering
            wavelengths_numeric = pd.to_numeric(wavelengths.str.replace('nm', ''), errors='coerce')
            
            # Define weights: [0.2, 0.6, 0.2] for 3-point rolling mean
            weights = np.array([0.2, 0.6, 0.2])
            
            # Apply weighted rolling mean to each pixel column
            smoothed_pixels = {}
            for col in pixel_cols:
                pixel_values = df[col].values
                smoothed_values = np.convolve(pixel_values, weights, mode='same')
                
                # Handle edge cases (first and last points)
                smoothed_values[0] = pixel_values[0]  # Keep first value unchanged
                smoothed_values[-1] = pixel_values[-1]  # Keep last value unchanged
                
                smoothed_pixels[col] = smoothed_values
            
            # REMOVE 1 BAND FROM EACH END (progressive buffer removal)
            smoothed_wavelengths = wavelength_ranges['smoothed']  # This is now 397-803nm
            
            # Find indices that match smoothed wavelengths (within tolerance)
            smoothed_indices = []
            smoothed_labels = []
            
            for smooth_wl in smoothed_wavelengths:
                # Find closest wavelength
                closest_idx = np.argmin(np.abs(wavelengths_numeric - smooth_wl))
                if np.abs(wavelengths_numeric.iloc[closest_idx] - smooth_wl) < 1.0:  # Within 1nm tolerance
                    smoothed_indices.append(closest_idx)
                    smoothed_labels.append(f"{smooth_wl:.4f}nm")
            
            # Filter wavelengths and pixel data to SMOOTHED range (1 band removed from each end)
            filtered_pixels = {}
            for col in pixel_cols:
                filtered_pixels[col] = [smoothed_pixels[col][i] for i in smoothed_indices]
            
            # Create result dataframe with SMOOTHED wavelengths (1 band removed from each end)
            smoothed_df = pd.DataFrame({
                'Wavelengths': smoothed_labels,
                **{col: vals for col, vals in filtered_pixels.items()}
            })
            
            print(f"📊 Smoothed data (1 band removed from each end): {len(smoothed_labels)} wavelengths")
            print(f"   Smoothed range: {smoothed_wavelengths[0]:.1f}-{smoothed_wavelengths[-1]:.1f}nm")
            
            # Save the pixel matrix with SMOOTHED wavelengths
            output_file_name = f"{file_name.replace('_raw', '_smoothed')}.csv"
            output_file_path = genus_species_dir / output_file_name
            
            if self.optimized_csv_write(smoothed_df, output_file_path, skip_existing=not self.config.get('force_reprocess', False)):
                print(f"💾 Saved smoothed pixel matrix: {output_file_path}")
                print(f"   Format: {len(smoothed_labels)} wavelengths × {len(pixel_cols)} pixels")
                csv_was_written = True
            else:
                csv_was_written = False
            
            # CREATE SUMMARY FILE - TRANSPOSED FORMAT WITH MULTIPLE TABS
            # For summary, use only TARGET range (400-800nm) for cleaner output
            target_wavelengths = wavelength_ranges['smoothed']  # ADD THIS LINE - use smoothed range for target
            target_indices = []
            target_labels_for_summary = []
            
            for target_wl in target_wavelengths:
                # Find closest wavelength in our smoothed data
                smoothed_wavelengths_numeric = pd.to_numeric(pd.Series(smoothed_labels).str.replace('nm', ''), errors='coerce')
                closest_idx = np.argmin(np.abs(smoothed_wavelengths_numeric - target_wl))
                if np.abs(smoothed_wavelengths_numeric.iloc[closest_idx] - target_wl) < 1.0:
                    target_indices.append(closest_idx)
                    target_labels_for_summary.append(smoothed_labels[closest_idx])
            
            # Calculate statistics using only target range for summary
            target_pixel_data = {}
            for col in pixel_cols:
                target_pixel_data[col] = [filtered_pixels[col][i] for i in target_indices]
            
            target_pixel_df = pd.DataFrame(target_pixel_data)
            mean_values = target_pixel_df.mean(axis=1)
            std_values = target_pixel_df.std(axis=1)
            min_values = target_pixel_df.min(axis=1)
            max_values = target_pixel_df.max(axis=1)

            clean_sample_name = file_name.replace('_smoothed', '') 

            # Create base metadata
            components = self.parse_sample_components(clean_sample_name)
            base_data = {
                'Processing_Level': 'Smoothed',
                'Genus': components['Genus'],
                'Species': components['Species'], 
                'Strain_ID': components['Strain_ID'],
                'Class': components['Class'],
                'Habitat': components['Habitat'],
                'Date': components['Date'],
                'Replicate': components['Replicate'],
                'Concentration': components['Concentration']
            }

            # Create separate dataframes for each statistic using TARGET range
            summary_tabs = {}

            # Mean, Std, Min, Max tabs
            for stat_name, stat_values in [('Mean', mean_values), ('Std', std_values), ('Min', min_values), ('Max', max_values)]:
                stat_data = base_data.copy()
                for i, wavelength in enumerate(target_labels_for_summary):
                    stat_data[wavelength] = stat_values.iloc[i]
                summary_tabs[stat_name] = pd.DataFrame([stat_data])

            # Save all tabs
            summary_file_name = f"{file_name.replace('_raw', '_smoothed')}_summary.xlsx"
            summary_file_path = genus_species_dir / summary_file_name

            with pd.ExcelWriter(summary_file_path, engine='openpyxl') as writer:
                for tab_name, tab_df in summary_tabs.items():
                    tab_df.to_excel(writer, sheet_name=tab_name, index=False)

            print(f"💾 Saved smoothed summary with 4 tabs: {summary_file_path}")

            # Generate figure using TARGET range for cleaner visualization
            if csv_was_written and not self.config.get('skip_figures', False):
                figures_dir = genus_species_dir / "Figures"
                figures_dir.mkdir(parents=True, exist_ok=True)
                
                # Create figure dataframe with target range only
                temp_stats_df = pd.DataFrame({
                    'Wavelengths': target_labels_for_summary,
                    'Bloom_Pixels_Mean': mean_values,
                    'Bloom_Pixels_Std': std_values
                })
                
                self.create_spectral_figure(temp_stats_df, file_name.replace('_raw', '_smoothed'), 'Smoothed Data', figures_dir)
            
            return smoothed_df  # Return the FULL smoothed dataframe with buffer bands
            
        except Exception as e:
            print(f"❌ Error in smoothing {file_name}: {e}")
            return None

    def process_dataframe_normalized(self, df, file_name, genus_species_dir):
        """Apply normalization to max between 700-730nm and save ONLY pixel matrix"""
        try:
            wavelength_ranges = self.get_wavelength_ranges_for_processing()
            
            # Get wavelengths and pixel columns
            wavelengths = df['Wavelengths']
            pixel_cols = [col for col in df.columns if col.startswith('Bloom_Pixels_') and not col.endswith(('_Mean', '_Std', '_Min', '_Max'))]
            
            # Convert wavelengths to numeric for filtering
            wavelengths_numeric = pd.to_numeric(wavelengths.str.replace('nm', ''), errors='coerce')
            
            # Find indices for 700-730nm range
            norm_range_mask = (wavelengths_numeric >= 700) & (wavelengths_numeric <= 730)
            norm_indices = wavelengths_numeric[norm_range_mask].index
            
            # Apply normalization to each pixel column
            normalized_pixels = {}
            for col in pixel_cols:
                pixel_values = df[col].values
                
                # Find max value in 700-730nm range for this pixel
                max_val_in_range = np.max(pixel_values[norm_indices])
                
                # Normalize by dividing by the max in 700-730nm range
                if max_val_in_range != 0:
                    normalized_pixels[col] = pixel_values / max_val_in_range
                else:
                    normalized_pixels[col] = pixel_values  # Keep original if max is 0
            
            # KEEP BUFFER WAVELENGTHS for derivative calculations (same as smoothed)
            buffer_wavelengths = wavelength_ranges['raw']  # Keep buffer bands
            target_wavelengths = wavelength_ranges['normalized']  # For summary only
            
            # Use existing wavelengths from smoothed data (which already has buffer bands)
            existing_wavelengths = wavelengths.values
            
            # Create result dataframe with BUFFER wavelengths (same as input)
            normalized_df = pd.DataFrame({
                'Wavelengths': existing_wavelengths,
                **{col: vals for col, vals in normalized_pixels.items()}
            })
            
            print(f"📊 Normalized data with buffer bands: {len(existing_wavelengths)} wavelengths")
            print(f"   Buffer range: {wavelengths_numeric.iloc[0]:.1f}-{wavelengths_numeric.iloc[-1]:.1f}nm")
            
            # Save the pixel matrix with BUFFER wavelengths
            output_file_name = f"{file_name.replace('_smoothed', '_normalized')}.csv"
            output_file_path = genus_species_dir / output_file_name
            
            if self.optimized_csv_write(normalized_df, output_file_path, skip_existing=not self.config.get('force_reprocess', False)):
                print(f"💾 Saved normalized pixel matrix: {output_file_path}")
                print(f"   Format: {len(existing_wavelengths)} wavelengths × {len(pixel_cols)} pixels")
                csv_was_written = True
            else:
                csv_was_written = False
            
            # CREATE SUMMARY FILE - Use TARGET range for cleaner output
            target_indices = []
            target_labels_for_summary = []
            
            for target_wl in target_wavelengths:
                # Find closest wavelength in our normalized data
                closest_idx = np.argmin(np.abs(wavelengths_numeric - target_wl))
                if np.abs(wavelengths_numeric.iloc[closest_idx] - target_wl) < 1.0:
                    target_indices.append(closest_idx)
                    target_labels_for_summary.append(existing_wavelengths[closest_idx])
            
            # Calculate statistics using only target range for summary
            target_pixel_data = {}
            for col in pixel_cols:
                target_pixel_data[col] = [normalized_pixels[col][i] for i in target_indices]
            
            target_pixel_df = pd.DataFrame(target_pixel_data)
            mean_values = target_pixel_df.mean(axis=1)
            std_values = target_pixel_df.std(axis=1)
            min_values = target_pixel_df.min(axis=1)
            max_values = target_pixel_df.max(axis=1)

            clean_sample_name = file_name.replace('_normalized', '') 

            # Create base metadata
            components = self.parse_sample_components(clean_sample_name)
            base_data = {
                'Processing_Level': 'Normalized',
                'Genus': components['Genus'],
                'Species': components['Species'], 
                'Strain_ID': components['Strain_ID'],
                'Class': components['Class'],
                'Habitat': components['Habitat'],
                'Date': components['Date'],
                'Replicate': components['Replicate'],
                'Concentration': components['Concentration']
            }

            # Create separate dataframes for each statistic using TARGET range
            summary_tabs = {}

            # Mean, Std, Min, Max tabs
            for stat_name, stat_values in [('Mean', mean_values), ('Std', std_values), ('Min', min_values), ('Max', max_values)]:
                stat_data = base_data.copy()
                for i, wavelength in enumerate(target_labels_for_summary):
                    stat_data[wavelength] = stat_values.iloc[i]
                summary_tabs[stat_name] = pd.DataFrame([stat_data])

            # Save all tabs
            summary_file_name = f"{file_name.replace('_smoothed', '_normalized')}_summary.xlsx"
            summary_file_path = genus_species_dir / summary_file_name

            with pd.ExcelWriter(summary_file_path, engine='openpyxl') as writer:
                for tab_name, tab_df in summary_tabs.items():
                    tab_df.to_excel(writer, sheet_name=tab_name, index=False)

            print(f"💾 Saved normalized summary with 4 tabs: {summary_file_path}")

            # Generate figure using TARGET range for cleaner visualization
            if csv_was_written and not self.config.get('skip_figures', False):
                figures_dir = genus_species_dir / "Figures"
                figures_dir.mkdir(parents=True, exist_ok=True)
                
                # Create figure dataframe with target range only
                temp_stats_df = pd.DataFrame({
                    'Wavelengths': target_labels_for_summary,
                    'Bloom_Pixels_Mean': mean_values,
                    'Bloom_Pixels_Std': std_values
                })
                
                self.create_spectral_figure(temp_stats_df, file_name.replace('_smoothed', '_normalized'), 'Normalized Data', figures_dir)
            
            return normalized_df  # Return the FULL normalized dataframe with buffer bands
            
        except Exception as e:
            print(f"❌ Error in normalization {file_name}: {e}")
            return None

    def process_dataframe_der1(self, df, file_name, genus_species_dir):
        """Calculate 1st derivative from normalized data - slope between adjacent wavelengths"""
        try:
            wavelength_ranges = self.get_wavelength_ranges_for_processing()
            
            # Get wavelengths and pixel columns from NORMALIZED data
            wavelengths = df['Wavelengths']
            pixel_cols = [col for col in df.columns if col.startswith('Bloom_Pixels_') and not col.endswith(('_Mean', '_Std', '_Min', '_Max'))]
            
            # Calculate mean intensity across all pixels at each wavelength FROM NORMALIZED DATA
            pixel_data = df[pixel_cols]
            mean_intensity = pixel_data.mean(axis=1).values
            
            # Convert wavelengths to numeric for calculation
            wavelengths_numeric = pd.to_numeric(wavelengths.str.replace('nm', ''), errors='coerce')
            
            print(f"Calculating 1st derivative:")
            print(f"  Wavelength range: {wavelengths_numeric.iloc[0]:.1f} - {wavelengths_numeric.iloc[-1]:.1f} nm")
            print(f"  Intensity range: {np.min(mean_intensity):.6f} - {np.max(mean_intensity):.6f}")
            
            # Calculate 1st derivative: slope = (y2-y1)/(x2-x1) between adjacent points
            # where x = wavelength (nm), y = normalized intensity
            der1_values = []
            der1_wavelengths = []
            
            for i in range(len(mean_intensity) - 1):
                # Calculate slope between point i and i+1
                dy = mean_intensity[i+1] - mean_intensity[i]  # Change in intensity
                dx = wavelengths_numeric.iloc[i+1] - wavelengths_numeric.iloc[i]  # Change in wavelength (nm)
                
                if dx != 0:
                    slope = dy / dx  # Units: intensity/nm
                    der1_values.append(slope)
                    # Use midpoint wavelength
                    mid_wavelength = (wavelengths_numeric.iloc[i] + wavelengths_numeric.iloc[i+1]) / 2
                    der1_wavelengths.append(mid_wavelength)
            
            # Convert to numpy arrays - NO SCALING
            der1_values = np.array(der1_values)
            der1_wavelengths = np.array(der1_wavelengths)
            
            print(f"  1st derivative range: {np.min(der1_values):.8f} - {np.max(der1_values):.8f} intensity/nm")
            
            # Create wavelength labels
            der1_wavelength_labels = [f"{w:.4f}nm" for w in der1_wavelengths]
            
            print(f"📊 1st derivative calculated: {len(der1_wavelength_labels)} points")
            print(f"   Range: {der1_wavelengths[0]:.1f}-{der1_wavelengths[-1]:.1f}nm")
            
            # Create result dataframe
            der1_df = pd.DataFrame({
                'Wavelengths': der1_wavelength_labels,
                'Bloom_Pixels_Mean': der1_values
            })
            
            # Save the derivative data
            output_file_name = f"{file_name.replace('_normalized', '_der1')}.csv"
            output_file_path = genus_species_dir / output_file_name
            
            if self.optimized_csv_write(der1_df, output_file_path, skip_existing=not self.config.get('force_reprocess', False)):
                print(f"💾 Saved 1st derivative: {output_file_path}")
                csv_was_written = True
            else:
                csv_was_written = False
            
            clean_sample_name = file_name.replace('_der1', '') 

            # CREATE SUMMARY FILE - Only Mean tab for derivatives
            components = self.parse_sample_components(clean_sample_name)
            base_data = {
                'Processing_Level': '1st_Derivative',
                'Genus': components['Genus'],
                'Species': components['Species'], 
                'Strain_ID': components['Strain_ID'],
                'Class': components['Class'],
                'Habitat': components['Habitat'],
                'Date': components['Date'],
                'Replicate': components['Replicate'],
                'Concentration': components['Concentration']
            }

            # Create only Mean tab for derivatives
            summary_tabs = {}
            mean_data = base_data.copy()
            for i, wavelength in enumerate(der1_df['Wavelengths']):
                mean_data[wavelength] = der1_df['Bloom_Pixels_Mean'].iloc[i]
            summary_tabs['Mean'] = pd.DataFrame([mean_data])

            # Save only Mean tab
            summary_file_name = f"{file_name.replace('_normalized', '_der1')}_summary.xlsx"
            summary_file_path = genus_species_dir / summary_file_name

            with pd.ExcelWriter(summary_file_path, engine='openpyxl') as writer:
                for tab_name, tab_df in summary_tabs.items():
                    tab_df.to_excel(writer, sheet_name=tab_name, index=False)

            print(f"💾 Saved 1st derivative summary with 1 tab: {summary_file_path}")
            
            # Generate figure
            if csv_was_written and not self.config.get('skip_figures', False):
                figures_dir = genus_species_dir / "Figures"
                figures_dir.mkdir(parents=True, exist_ok=True)
                self.create_spectral_figure(der1_df, file_name.replace('_normalized', '_der1'), '1st Derivative', figures_dir)

            return der1_df
            
        except Exception as e:
            print(f"❌ Error in 1st derivative {file_name}: {e}")
            return None

    def process_dataframe_der2(self, df, file_name, genus_species_dir):
        """Calculate 2nd derivative from 1st derivative data - slope of the slopes"""
        try:
            # Get wavelengths and mean from 1st derivative data
            wavelengths = df['Wavelengths']
            der1_values = df['Bloom_Pixels_Mean'].values
            
            # Convert wavelengths to numeric for calculation
            wavelengths_numeric = pd.to_numeric(wavelengths.str.replace('nm', ''), errors='coerce')
            
            print(f"Calculating 2nd derivative:")
            print(f"  1st der wavelength range: {wavelengths_numeric.iloc[0]:.1f} - {wavelengths_numeric.iloc[-1]:.1f} nm")
            print(f"  1st der value range: {np.min(der1_values):.8f} - {np.max(der1_values):.8f} intensity/nm")
            
            # Calculate 2nd derivative: slope of the 1st derivative
            # Units: (intensity/nm)/nm = intensity/nm²
            der2_values = []
            der2_wavelengths = []
            
            for i in range(len(der1_values) - 1):
                # Calculate slope between 1st derivative point i and i+1
                dy = der1_values[i+1] - der1_values[i]  # Change in 1st derivative (intensity/nm)
                dx = wavelengths_numeric.iloc[i+1] - wavelengths_numeric.iloc[i]  # Change in wavelength (nm)
                
                if dx != 0:
                    slope = dy / dx  # Units: (intensity/nm)/nm = intensity/nm²
                    der2_values.append(slope)
                    # Use midpoint wavelength
                    mid_wavelength = (wavelengths_numeric.iloc[i] + wavelengths_numeric.iloc[i+1]) / 2
                    der2_wavelengths.append(mid_wavelength)
            
            # Convert to numpy arrays - NO SCALING
            der2_values = np.array(der2_values)
            der2_wavelengths = np.array(der2_wavelengths)
            
            print(f"  2nd derivative range: {np.min(der2_values):.10f} - {np.max(der2_values):.10f} intensity/nm²")
            
            # Create wavelength labels
            der2_wavelength_labels = [f"{w:.4f}nm" for w in der2_wavelengths]
            
            print(f"📊 2nd derivative calculated: {len(der2_wavelength_labels)} points")
            print(f"   Range: {der2_wavelengths[0]:.1f}-{der2_wavelengths[-1]:.1f}nm")
            
            # Verify wavelength range is smaller than 1st derivative
            if len(der2_wavelengths) > 0 and len(wavelengths_numeric) > 0:
                print(f"   1st der range: {wavelengths_numeric.iloc[0]:.1f}-{wavelengths_numeric.iloc[-1]:.1f}nm")
                print(f"   2nd der range: {der2_wavelengths[0]:.1f}-{der2_wavelengths[-1]:.1f}nm")
            
            # Create result dataframe
            der2_df = pd.DataFrame({
                'Wavelengths': der2_wavelength_labels,
                'Bloom_Pixels_Mean': der2_values
            })
            
            # Save the derivative data
            output_file_name = f"{file_name.replace('_der1', '_der2')}.csv"
            output_file_path = genus_species_dir / output_file_name
            
            if self.optimized_csv_write(der2_df, output_file_path, skip_existing=not self.config.get('force_reprocess', False)):
                print(f"💾 Saved 2nd derivative: {output_file_path}")
                csv_was_written = True
            else:
                csv_was_written = False
            
            clean_sample_name = file_name.replace('_raw', '') 

            # CREATE SUMMARY FILE - Only Mean tab for derivatives
            components = self.parse_sample_components(clean_sample_name)
            base_data = {
                'Processing_Level': '2nd_Derivative',
                'Genus': components['Genus'],
                'Species': components['Species'], 
                'Strain_ID': components['Strain_ID'],
                'Class': components['Class'],
                'Habitat': components['Habitat'],
                'Date': components['Date'],
                'Replicate': components['Replicate'],
                'Concentration': components['Concentration']
            }

            # Create only Mean tab for derivatives
            summary_tabs = {}
            mean_data = base_data.copy()
            for i, wavelength in enumerate(der2_df['Wavelengths']):
                mean_data[wavelength] = der2_df['Bloom_Pixels_Mean'].iloc[i]
            summary_tabs['Mean'] = pd.DataFrame([mean_data])

            # Save only Mean tab
            summary_file_name = f"{file_name.replace('_der1', '_der2')}_summary.xlsx"
            summary_file_path = genus_species_dir / summary_file_name

            with pd.ExcelWriter(summary_file_path, engine='openpyxl') as writer:
                for tab_name, tab_df in summary_tabs.items():
                    tab_df.to_excel(writer, sheet_name=tab_name, index=False)

            print(f"💾 Saved 2nd derivative summary with 1 tab: {summary_file_path}")
            
            # Generate figure
            if csv_was_written and not self.config.get('skip_figures', False):
                figures_dir = genus_species_dir / "Figures"
                figures_dir.mkdir(parents=True, exist_ok=True)
                self.create_spectral_figure(der2_df, file_name.replace('_der1', '_der2'), '2nd Derivative', figures_dir)

            return der2_df
            
        except Exception as e:
            print(f"❌ Error in 2nd derivative {file_name}: {e}")
            return None

    def create_spectral_figure(self, df, file_name, processing_level, data_dir):
        """Create spectral profile figure with processing level label"""
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            
            figure_file_name = f"{file_name}.png"
            figure_path = data_dir / figure_file_name
            
            # FORCE DELETE existing figure if it exists
            if figure_path.exists():
                try:
                    figure_path.unlink()  # Delete the existing file
                    print(f"🗑️ Deleted existing figure: {figure_path.name}")
                except Exception as e:
                    print(f"⚠️ Could not delete existing figure: {e}")
            
            print(f"🎨 Creating figure: {figure_path.name}")
            
            plt.ioff()
            fig, ax = plt.subplots(figsize=(10, 6))
            
            wavelengths_numeric = pd.to_numeric(df['Wavelengths'].str.replace('nm', ''), errors='coerce')
            mean_vals = df['Bloom_Pixels_Mean']
            
            # Check if we have standard deviation data (for raw, smoothed, normalized)
            if 'Bloom_Pixels_Std' in df.columns:
                std_vals = df['Bloom_Pixels_Std']
                # Plot mean ± 1 standard deviation
                ax.fill_between(wavelengths_numeric, 
                            mean_vals - std_vals, 
                            mean_vals + std_vals,
                            alpha=0.3, color='lightblue', label='±1 Std Dev')
                ax.plot(wavelengths_numeric, mean_vals, 
                        color='red', linewidth=2, label='Mean')
                ax.legend()
            else:
                # For derivatives, just plot the mean line without error bars
                ax.plot(wavelengths_numeric, mean_vals, 
                        color='red', linewidth=2, label='Mean')
                ax.legend()
            
            # Add horizontal line at y=0 for derivative figures
            if 'Derivative' in processing_level:
                ax.axhline(y=0, color='black', linestyle='--', alpha=0.7, linewidth=1, label='y=0')
                # Update legend to include the y=0 line
                handles, labels = ax.get_legend_handles_labels()
                ax.legend(handles, labels)
            
            ax.set_xlabel('Wavelength (nm)')
            ax.set_ylabel('Intensity')
            ax.set_title(f'Spectral Profile: {file_name}\nProcessing Level: {processing_level}', fontsize=14)
            ax.grid(True, alpha=0.3)
            
            # Set x-axis ticks
            xtick_positions = wavelengths_numeric[::15]
            ax.set_xticks(xtick_positions)
            ax.tick_params(axis='x', rotation=45)
            
            # Force save with explicit overwrite
            fig.savefig(figure_path, dpi=300, bbox_inches='tight')
            plt.close(fig)
            
            # Verify the file was actually created/updated
            if figure_path.exists():
                print(f"✓ Saved figure: {figure_path}")
            else:
                print(f"❌ Failed to save figure: {figure_path}")
            
        except Exception as e:
            print(f"⚠️ Warning: Could not create figure for {file_name}: {e}")
            import traceback
            traceback.print_exc()

    def collect_csv_files(self, parent_folder):
        """Collect all CSV files from extraction directory"""
        parent_path = Path(parent_folder)
        
        if not parent_path.exists():
            print(f"Warning: Directory not found: {parent_folder}")
            return []
        
        csv_files = []
        for pattern in ['**/*.csv', '**/*.CSV']:
            csv_files.extend(list(parent_path.glob(pattern)))
        
        unique_files = list(set(str(f.resolve()) for f in csv_files))
        csv_files = [Path(f) for f in unique_files]
        
        print(f"Found {len(csv_files)} CSV files")
        return csv_files

    def process_derivatives_batch(self):
        """Process derivative analysis with selective starting point - NO STEP 6"""
        print("\n" + "="*60)
        print("STEP 3: SMOOTHING, NORMALIZATION & DERIVATIVE PROCESSING") 
        print("="*60)
        
        spectral_start_step = self.config.get('spectral_start_step', 1)
        
        # Handle step 1: Raw Data Processing → runs through all levels (1→2→3→4→5)
        if spectral_start_step == 1:
            print("🔄 Complete processing: Raw → Smoothed → Normalized → 1st Der → 2nd Der")
            
            # Start from extracted CSV files
            csv_files = self.collect_csv_files(self.BASE_DIRS['extracted'])
            
            if not csv_files:
                print(f"⚠️ No extracted CSV files found for processing!")
                return False

            print(f"Found {len(csv_files)} extracted CSV files")
            
            try:
                processed_count = 0
                
                # Initialize data containers
                main_data_df = []
                main_data_df2 = []
                main_data_df3 = []
                main_data_df4 = []

                # Step 1: Raw Data Processing
                print("\n📊 Processing raw data...")
                main_data_df, compiled_raw_mean = self.process_raw_data(csv_files)
                if not main_data_df:
                    print("⚠️ No data processed successfully!")
                    return False
                print(f"✅ Processed {len(main_data_df)} raw datasets")

                # Step 2: Smoothing
                print("\n📊 Processing smoothed data...")
                for i, df in enumerate(main_data_df):
                    if i < len(csv_files):
                        original_file = csv_files[i]
                        file_stem = original_file.stem if original_file.stem else original_file.name.replace('.csv', '')
                        file_name = file_stem.replace('_reduced', '_raw')  # Change from _reduced to _raw
                        file_name = self.clean_file_name(file_name)
                    else:
                        file_name = f'unknown_raw_{i}'
                    
                    genus_species = self.parse_filename_for_directory(file_name.replace('_raw', ''))
                    genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                    genus_species_dir.mkdir(parents=True, exist_ok=True)
                    
                    result = self.process_dataframe_smoothed(df, file_name, genus_species_dir)
                    if result is not None:
                        main_data_df2.append(result)

                print(f"✅ Processed {len(main_data_df2)} smoothed datasets")

                # Step 3: Normalization
                print("\n📊 Processing normalized data...")
                for i, df in enumerate(main_data_df2):
                    if i < len(csv_files):
                        original_file = csv_files[i]
                        file_stem = original_file.stem if original_file.stem else original_file.name.replace('.csv', '')
                        file_name = file_stem.replace('_reduced', '_smoothed')  # Change from _reduced to _smoothed
                        file_name = self.clean_file_name(file_name)
                    else:
                        file_name = f'unknown_smoothed_{i}'
                    
                    genus_species = self.parse_filename_for_directory(file_name.replace('_smoothed', ''))
                    genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                    genus_species_dir.mkdir(parents=True, exist_ok=True)
                    
                    result = self.process_dataframe_normalized(df, file_name, genus_species_dir)
                    if result is not None:
                        main_data_df3.append(result)
                
                print(f"✅ Processed {len(main_data_df3)} normalized datasets")

                # Step 4: First Derivative
                print("\n📊 Processing first derivative data...")
                for i, df in enumerate(main_data_df3):
                    if i < len(csv_files):
                        original_file = csv_files[i]
                        file_stem = original_file.stem if original_file.stem else original_file.name.replace('.csv', '')
                        file_name = file_stem.replace('_reduced', '_normalized')  # Change from _reduced to _normalized
                        file_name = self.clean_file_name(file_name)
                    else:
                        file_name = f'unknown_normalized_{i}'
                    
                    genus_species = self.parse_filename_for_directory(file_name.replace('_normalized', ''))
                    genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                    genus_species_dir.mkdir(parents=True, exist_ok=True)
                    
                    result = self.process_dataframe_der1(df, file_name, genus_species_dir)
                    if result is not None:
                        main_data_df4.append(result)
                
                print(f"✅ Processed {len(main_data_df4)} first derivative datasets")

                # Step 5: Second Derivative
                print("\n📊 Processing second derivative data...")
                for i, df in enumerate(main_data_df4):
                    if i < len(csv_files):
                        original_file = csv_files[i]
                        file_stem = original_file.stem if original_file.stem else original_file.name.replace('.csv', '')
                        file_name = file_stem.replace('_reduced', '_der1')  # Change from _reduced to _der1
                        file_name = self.clean_file_name(file_name)
                    else:
                        file_name = f'unknown_der1_{i}'
                    
                    genus_species = self.parse_filename_for_directory(file_name.replace('_der1', ''))
                    genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                    genus_species_dir.mkdir(parents=True, exist_ok=True)
                    
                    result = self.process_dataframe_der2(df, file_name, genus_species_dir)
                    if result is not None:
                        processed_count += 1

                print("✅ Processed second derivative datasets")
                print(f"🎉 Complete processing finished! Processed {processed_count} files through all levels.")
                return True
                
            except Exception as e:
                print(f"❌ Error in complete processing: {e}")
                import traceback
                traceback.print_exc()
                return False
        
        # Handle step 2: Smoothing → runs through remaining levels (2→3→4→5)
        elif spectral_start_step == 2:
            print("🔄 Processing from Smoothing: Smoothed → Normalized → 1st Der → 2nd Der")
            csv_files = list(self.BASE_DIRS['processed'].rglob("*_raw.csv"))
            
            if not csv_files:
                print(f"⚠️ No raw processed files found for smoothing!")
                return False

            print(f"Found {len(csv_files)} raw processed files")
            
            try:
                # Process smoothing and continue through all remaining levels
                main_data_df2 = []
                main_data_df3 = []
                main_data_df4 = []
                processed_count = 0
                
                # Step 2: Smoothing
                print("\n📊 Processing smoothed data...")
                for csv_file in csv_files:
                    df = pd.read_csv(csv_file)
                    file_name = csv_file.stem  # Keep "_raw" tag
                    genus_species = self.parse_filename_for_directory(file_name.replace('_raw', ''))
                    genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                    genus_species_dir.mkdir(parents=True, exist_ok=True)
                    
                    result = self.process_dataframe_smoothed(df, file_name, genus_species_dir)
                    if result is not None:
                        main_data_df2.append(result)
                        # Store file info for next steps
                        setattr(result, '_file_info', {'name': file_name, 'dir': genus_species_dir})

                print(f"✅ Processed {len(main_data_df2)} smoothed datasets")

                # Step 3: Normalization
                print("\n📊 Processing normalized data...")
                for df in main_data_df2:
                    file_info = getattr(df, '_file_info', None)
                    if file_info:
                        smoothed_name = file_info['name'].replace('_raw', '_smoothed')
                        result = self.process_dataframe_normalized(df, smoothed_name, file_info['dir'])
                        if result is not None:
                            main_data_df3.append(result)
                            setattr(result, '_file_info', {'name': smoothed_name, 'dir': file_info['dir']})
                
                print(f"✅ Processed {len(main_data_df3)} normalized datasets")

                # Step 4: First Derivative
                print("\n📊 Processing first derivative data...")
                for df in main_data_df3:
                    file_info = getattr(df, '_file_info', None)
                    if file_info:
                        normalized_name = file_info['name'].replace('_smoothed', '_normalized')
                        result = self.process_dataframe_der1(df, normalized_name, file_info['dir'])
                        if result is not None:
                            main_data_df4.append(result)
                            setattr(result, '_file_info', {'name': normalized_name, 'dir': file_info['dir']})
                
                print(f"✅ Processed {len(main_data_df4)} first derivative datasets")

                # Step 5: Second Derivative
                print("\n📊 Processing second derivative data...")
                for df in main_data_df4:
                    file_info = getattr(df, '_file_info', None)
                    if file_info:
                        der1_name = file_info['name'].replace('_normalized', '_der1')
                        result = self.process_dataframe_der2(df, der1_name, file_info['dir'])
                        if result is not None:
                            processed_count += 1

                print(f"🎉 Processing from step 2 finished! Processed {processed_count} files through remaining levels.")
                return processed_count > 0
                
            except Exception as e:
                print(f"❌ Error in processing from step 2: {e}")
                return False
        
        # Handle step 3: Normalization → runs through remaining levels (3→4→5)
        elif spectral_start_step == 3:
            print("🔄 Processing from Normalization: Normalized → 1st Der → 2nd Der")
            csv_files = list(self.BASE_DIRS['processed'].rglob("*_smoothed.csv"))
            
            if not csv_files:
                print(f"⚠️ No smoothed files found for normalization!")
                return False

            print(f"Found {len(csv_files)} smoothed files")
            
            try:
                main_data_df3 = []
                main_data_df4 = []
                processed_count = 0
                
                # Step 3: Normalization
                print("\n📊 Processing normalized data...")
                for csv_file in csv_files:
                    df = pd.read_csv(csv_file)
                    file_name = csv_file.stem  # Keep "_smoothed" tag
                    genus_species = self.parse_filename_for_directory(file_name.replace('_smoothed', ''))
                    genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                    genus_species_dir.mkdir(parents=True, exist_ok=True)
                    
                    result = self.process_dataframe_normalized(df, file_name, genus_species_dir)
                    if result is not None:
                        main_data_df3.append(result)
                        setattr(result, '_file_info', {'name': file_name, 'dir': genus_species_dir})

                print(f"✅ Processed {len(main_data_df3)} normalized datasets")

                # Step 4: First Derivative
                print("\n📊 Processing first derivative data...")
                for df in main_data_df3:
                    file_info = getattr(df, '_file_info', None)
                    if file_info:
                        normalized_name = file_info['name'].replace('_smoothed', '_normalized')
                        result = self.process_dataframe_der1(df, normalized_name, file_info['dir'])
                        if result is not None:
                            main_data_df4.append(result)
                            setattr(result, '_file_info', {'name': normalized_name, 'dir': file_info['dir']})
                
                print(f"✅ Processed {len(main_data_df4)} first derivative datasets")

                # Step 5: Second Derivative
                print("\n📊 Processing second derivative data...")
                for df in main_data_df4:
                    file_info = getattr(df, '_file_info', None)
                    if file_info:
                        der1_name = file_info['name'].replace('_normalized', '_der1')
                        result = self.process_dataframe_der2(df, der1_name, file_info['dir'])
                        if result is not None:
                            processed_count += 1

                print(f"🎉 Processing from step 3 finished! Processed {processed_count} files through remaining levels.")
                return processed_count > 0
                
            except Exception as e:
                print(f"❌ Error in processing from step 3: {e}")
                return False
        
        # Handle step 4: 1st Derivative → runs through remaining levels (4→5)
        elif spectral_start_step == 4:
            print("🔄 Processing from 1st Derivative: 1st Der → 2nd Der")
            csv_files = list(self.BASE_DIRS['processed'].rglob("*_normalized.csv"))
            
            if not csv_files:
                print(f"⚠️ No normalized files found for 1st derivative!")
                return False

            print(f"Found {len(csv_files)} normalized files")
            
            try:
                main_data_df4 = []
                processed_count = 0
                
                # Step 4: First Derivative
                print("\n📊 Processing first derivative data...")
                for csv_file in csv_files:
                    df = pd.read_csv(csv_file)
                    file_name = csv_file.stem  # Keep "_normalized" tag
                    genus_species = self.parse_filename_for_directory(file_name.replace('_normalized', ''))
                    genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                    genus_species_dir.mkdir(parents=True, exist_ok=True)
                    
                    result = self.process_dataframe_der1(df, file_name, genus_species_dir)
                    if result is not None:
                        main_data_df4.append(result)
                        setattr(result, '_file_info', {'name': file_name, 'dir': genus_species_dir})

                print(f"✅ Processed {len(main_data_df4)} first derivative datasets")

                # Step 5: Second Derivative
                print("\n📊 Processing second derivative data...")
                for df in main_data_df4:
                    file_info = getattr(df, '_file_info', None)
                    if file_info:
                        der1_name = file_info['name'].replace('_normalized', '_der1')
                        result = self.process_dataframe_der2(df, der1_name, file_info['dir'])
                        if result is not None:
                            processed_count += 1

                print(f"🎉 Processing from step 4 finished! Processed {processed_count} files through remaining levels.")
                return processed_count > 0
                
            except Exception as e:
                print(f"❌ Error in processing from step 4: {e}")
                return False
        
        # Handle step 5: 2nd Derivative only
        elif spectral_start_step == 5:
            print("🔄 Processing 2nd Derivative only")
            csv_files = list(self.BASE_DIRS['processed'].rglob("*_der1.csv"))
            
            if not csv_files:
                print(f"⚠️ No 1st derivative files found for 2nd derivative!")
                return False

            print(f"Found {len(csv_files)} 1st derivative files")
            
            try:
                processed_count = 0
                
                # Step 5: Second Derivative only
                print("\n📊 Processing second derivative data...")
                for csv_file in csv_files:
                    df = pd.read_csv(csv_file)
                    file_name = csv_file.stem  # Keep "_der1" tag
                    genus_species = self.parse_filename_for_directory(file_name.replace('_der1', ''))
                    genus_species_dir = self.BASE_DIRS['processed'] / genus_species
                    genus_species_dir.mkdir(parents=True, exist_ok=True)
                    
                    result = self.process_dataframe_der2(df, file_name, genus_species_dir)
                    if result is not None:
                        processed_count += 1

                print(f"✅ Processed {processed_count} 2nd derivative datasets")
                return processed_count > 0
                
            except Exception as e:
                print(f"❌ Error in 2nd derivative processing: {e}")
                return False
        
        else:
            print(f"⚠️ Step {spectral_start_step} processing not implemented")
            return False

    def combine_summaries(self):
        """Combine summary files by analysis type - SAVE AS CSV FILES"""
        print("\n" + "="*60)
        print("STEP 4: SUMMARY GENERATION")
        print("="*60)
        
        # Find all summary files in genus-species folders
        summary_files = []
        for file in self.BASE_DIRS['processed'].rglob("*_summary.xlsx"):
            summary_files.append(file)
        
        print(f"Found {len(summary_files)} summary files")
        
        if len(summary_files) == 0:
            print("No summary files found!")
            return False
        
        # Dictionary to store data by analysis type and statistic
        analysis_types = ['raw', 'smoothed', 'normalized', 'der1', 'der2']
        statistics = ['Mean', 'Std', 'Min', 'Max']  # All possible statistics
        
        # Initialize data structure for each analysis type and statistic
        combined_data = {}
        for analysis_type in analysis_types:
            combined_data[analysis_type] = {}
            for stat in statistics:
                combined_data[analysis_type][stat] = []
        
        # Read all files and organize by analysis type and statistic
        for summary_file in summary_files:
            try:
                # Extract analysis type from filename
                file_name = summary_file.stem.lower()
                analysis_type = None
                
                # Determine analysis type from filename
                if '_raw_summary' in file_name:
                    analysis_type = 'raw'
                elif '_smoothed_summary' in file_name:
                    analysis_type = 'smoothed'
                elif '_normalized_summary' in file_name:
                    analysis_type = 'normalized'
                elif '_der1_summary' in file_name:
                    analysis_type = 'der1'
                elif '_der2_summary' in file_name:
                    analysis_type = 'der2'
                
                if analysis_type and analysis_type in combined_data:
                    # Read all available sheets from the Excel file
                    try:
                        excel_file = pd.ExcelFile(summary_file)
                        available_sheets = excel_file.sheet_names
                        
                        for stat in statistics:
                            if stat in available_sheets:
                                df = pd.read_excel(summary_file, sheet_name=stat)
                                
                                # Add source information
                                df['Source_File'] = summary_file.stem.replace('_summary', '')
                                df['Source_Folder'] = summary_file.parent.name
                                
                                combined_data[analysis_type][stat].append(df)
                                
                        print(f"Added {analysis_type} data from: {summary_file.name} ({len(available_sheets)} sheets)")
                        
                    except Exception as e:
                        print(f"Error reading {summary_file}: {e}")
                        
            except Exception as e:
                print(f"Error processing {summary_file}: {e}")
        
        # Create separate output files for each analysis type and statistic
        self.BASE_DIRS['summaries'].mkdir(parents=True, exist_ok=True)
        
        created_files = 0
        for analysis_type in analysis_types:
            for stat in statistics:
                if combined_data[analysis_type][stat]:  # Check if this combination has data
                    # Combine all dataframes for this analysis type and statistic
                    combined_df = pd.concat(combined_data[analysis_type][stat], ignore_index=True)
                    
                    # Reorder columns to put metadata first
                    metadata_cols = ['Processing_Level', 'Genus', 'Species', 'Strain_ID', 
                                        'Class', 'Habitat', 'Date', 'Replicate', 'Concentration']
                    
                    # Get wavelength columns (everything else except metadata)
                    wavelength_cols = [col for col in combined_df.columns 
                                    if col not in metadata_cols and col.endswith('nm')]
                    
                    # Reorder dataframe - only include columns that actually exist
                    final_column_order = []
                    for col in metadata_cols:
                        if col in combined_df.columns:
                            final_column_order.append(col)
                    final_column_order.extend(sorted(wavelength_cols))
                    
                    combined_df = combined_df[final_column_order]
                    
                    # Create output filename - SAVE AS CSV
                    output_path = self.BASE_DIRS['summaries'] / f"Combined_{analysis_type.capitalize()}_{stat}_Summary.csv"
                    
                    # Save to CSV instead of Excel
                    combined_df.to_csv(output_path, index=False)
                    
                    print(f"✓ {analysis_type.capitalize()} {stat} summary saved: {output_path}")
                    print(f"   - Contains {len(combined_df)} rows from {len(combined_data[analysis_type][stat])} files")
                    print(f"   - Wavelength columns: {len(wavelength_cols)}")
                    created_files += 1
        
        if created_files > 0:
            print(f"✓ All analysis-specific summaries created successfully! ({created_files} CSV files)")
            return True
        else:
            print("❌ No summary files were created - check data structure")
            return False

    def run_pipeline(self):
        """Execute the camera-specific pipeline from the manually selected starting point"""
        
        if not self.camera_type:
            self.select_camera()
        
        print("\n" + "="*80)
        print(f"CAMERA-SPECIFIC HYPERSPEC PIPELINE - {self.camera_type.upper()}")
        print("="*80)
        
        # Configure menu and run
        if self.interactive_menu_by_stage():
            # Execute pipeline with camera-specific logic
            print(f"\n🚀 Starting pipeline execution from Step {self.start_step}...")
            
            success = True
            
            # Step 1: Spatial/Spectral Reduction (ACTUALLY IMPLEMENT IT)
            if self.start_step <= 1:
                print("\n" + "="*60)
                print("STEP 1: SPATIAL/SPECTRAL REDUCTION")
                print("="*60)
                
                input_dir = self.config.get('input_dir')
                if not input_dir:
                    print("❌ No input directory specified!")
                    return False
                
                print(f"Processing hyperspectral files from: {input_dir}")
                
                # Look for .hdr files (including .bil.hdr files)
                hdr_files = list(Path(input_dir).rglob("*.hdr"))
                
                if len(hdr_files) == 0:
                    print(f"❌ No .hdr files found in: {input_dir}")
                    return False
                
                print(f"Found {len(hdr_files)} .hdr files to process")
                
                # ACTUALLY PROCESS EACH .hdr FILE
                processed_count = 0
                for hdr_file in hdr_files:
                    try:
                        print(f"\n🔄 Processing: {hdr_file.name}")
                        
                        # Load using the .hdr file (spectral library will find the .bil automatically)
                        img = spectral.open_image(str(hdr_file))
                        data = img.load()
                        metadata = img.metadata
                        
                        print(f"   Loaded: {data.shape} - {data.dtype}")
                        
                        # Create output path in reduced directory WITH GENUS-SPECIES STRUCTURE
                        # Remove .bil.hdr or .hdr from the filename
                        output_name = hdr_file.stem
                        if output_name.endswith('.bil'):  # For .bil.hdr files
                            output_name = output_name[:-4]  # Remove .bil part
                        
                        # Parse genus/species for directory structure BEFORE adding _reduced
                        genus_species = self.parse_filename_for_directory(output_name)
                        genus_species_dir = self.BASE_DIRS['reduced'] / genus_species
                        genus_species_dir.mkdir(parents=True, exist_ok=True)
                        
                        # Add _reduced suffix AFTER parsing genus_species
                        output_name = output_name + "_reduced"
                        
                        # Create full output path with genus-species directory structure
                        output_path = str(genus_species_dir / output_name)
                        
                        # Apply spatial reduction using your configuration
                        success = self.spatial_reduction(data, metadata, output_path)
                        
                        if success:
                            processed_count += 1
                            print(f"   ✅ Reduced: {genus_species}/{output_name}")
                        else:
                            print(f"   ❌ Failed: {output_name}")
                            
                    except Exception as e:
                        print(f"   ❌ Error processing {hdr_file.name}: {e}")
                        import traceback
                        traceback.print_exc()
                        continue
                                
                print(f"\n✅ Step 1 completed: {processed_count}/{len(hdr_files)} files processed")
                
                if processed_count == 0:
                    print("❌ No files were successfully processed!")
                    return False
                    
            # Step 2: Pixel Extraction (ACTUALLY IMPLEMENT IT)
            if self.start_step <= 2 and success:
                print("\n" + "="*60)
                print("STEP 2: PIXEL EXTRACTION")
                print("="*60)
                
                # Find reduced .bil files (either from Step 1 or existing)
                if self.start_step <= 1:
                    # Use files we just created in Step 1
                    reduced_files = list(self.BASE_DIRS['reduced'].rglob("*.bil"))
                else:
                    # Look for existing reduced files
                    input_dir = self.config.get('input_dir')
                    if input_dir:
                        reduced_files = list(Path(input_dir).rglob("*.bil"))
                    else:
                        reduced_files = list(self.BASE_DIRS['reduced'].rglob("*.bil"))
                
                if len(reduced_files) == 0:
                    print("❌ No reduced .bil files found for extraction!")
                    return False
                
                print(f"Found {len(reduced_files)} reduced files to extract")
                
                # ACTUALLY EXTRACT PIXELS FROM EACH .bil FILE
                extracted_count = 0
                for bil_file in reduced_files:
                    try:
                        print(f"\n🔄 Extracting: {bil_file.name}")
                        
                        # Extract spectral matrix
                        result = self.extract_spectral_matrix(bil_file)
                        
                        if result and 'spectral_matrix' in result:
                            # Create output path in extracted directory
                            base_name = bil_file.stem  # This is "Sample_reduced"
                            output_name = base_name    # Keep it as "Sample_reduced"
                            
                            # Parse genus/species for directory structure
                            genus_species = self.parse_filename_for_directory(base_name.replace('_reduced', ''))
                            output_dir = self.BASE_DIRS['extracted'] / genus_species
                            output_dir.mkdir(parents=True, exist_ok=True)

                            output_path = output_dir / f"{output_name}.csv"  # Creates "Sample_reduced.csv"
                            
                            # Save as CSV
                            saved_file = self.save_spectral_data(result, output_path, format='csv')
                            
                            if saved_file:
                                extracted_count += 1
                                print(f"   ✅ Extracted: {saved_file}")
                            else:
                                print(f"   ❌ Failed to save: {output_name}")
                        else:
                            print(f"   ❌ Failed to extract: {bil_file.name}")
                            
                    except Exception as e:
                        print(f"   ❌ Error extracting {bil_file.name}: {e}")
                        continue
                
                print(f"\n✅ Step 2 completed: {extracted_count}/{len(reduced_files)} files extracted")
                
                if extracted_count == 0:
                    print("❌ No files were successfully extracted!")
                    return False
            
            # Step 3: Spectral Processing (use the NEWLY extracted CSV files)
            if self.start_step <= 3 and success:
                success = self.process_derivatives_batch()
                if success:
                    print("\n✅ Step 3 completed successfully!")
                else:
                    print("\n❌ Step 3 failed!")
                    return False
            
            # Step 4: Summary Generation
            if self.start_step <= 4 and success:
                summary_success = self.combine_summaries()
                if summary_success:
                    print("\n✅ Step 4 completed successfully!")
                    return True
                else:
                    print("\n❌ Step 4 failed!")
                    return False
            
            return success
        else:
            print("❌ Configuration cancelled")
            return False

def main():
    print("🔬 Camera-Specific HyperSpec Processing Pipeline v2.0")
    
    pipeline = HyperSpecPipeline()
    
    # Auto-configure for performance
    pipeline.config.update({
        'force_reprocess': False,
        'use_parallel': True,
        'max_workers': 'auto',
        'csv_chunksize': 15000,
        'skip_figures': False
    })
    
    success = pipeline.run_pipeline()
    if success:
        print("\n✅ Pipeline completed successfully!")
    else:
        print("\n❌ Pipeline failed!")

if __name__ == "__main__":
    main()