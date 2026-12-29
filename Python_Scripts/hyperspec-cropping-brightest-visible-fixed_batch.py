
#!/usr/bin/env python3
"""
Reliable Hyperspectral Cropping - Fixed for Spectranon compatibility
"""

import numpy as np
import spectral
import os
import argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sys

def create_rgb_preview(data: np.ndarray, wavelengths: list = None):
    """Create RGB preview from hyperspectral data"""
    if wavelengths is None or len(wavelengths) == 0:
        # Use estimated band positions
        num_bands = data.shape[2]
        r_band = int(num_bands * 0.75)  # Near red
        g_band = int(num_bands * 0.45)  # Near green  
        b_band = int(num_bands * 0.15)  # Near blue
    else:
        # Find closest wavelengths to RGB
        wavelengths = np.array([float(w) for w in wavelengths])
        r_band = np.argmin(np.abs(wavelengths - 650))  # Red
        g_band = np.argmin(np.abs(wavelengths - 550))  # Green
        b_band = np.argmin(np.abs(wavelengths - 450))  # Blue
    
    # Extract RGB bands
    rgb = np.zeros((data.shape[0], data.shape[1], 3))
    rgb[:, :, 0] = np.squeeze(data[:, :, r_band])  # Red
    rgb[:, :, 1] = np.squeeze(data[:, :, g_band])  # Green
    rgb[:, :, 2] = np.squeeze(data[:, :, b_band])  # Blue
    
    # Normalize each band
    for i in range(3):
        band = rgb[:, :, i]
        if np.max(band) > np.min(band):
            p1, p99 = np.percentile(band[band > 0], [1, 99])
            band_clipped = np.clip(band, p1, p99)
            rgb[:, :, i] = (band_clipped - p1) / (p99 - p1)
    
    return rgb

def generate_input_preview(data: np.ndarray, metadata: dict, output_path: str):
    """
    Generate and save RGB preview image of the input hyperspectral data
    
    Args:
        data: Input hyperspectral data cube
        metadata: Metadata dictionary containing wavelength info
        output_path: Base path for saving the output image
    """
    print("Generating input preview image...")
    
    # Get wavelengths from metadata
    wavelengths = metadata.get('wavelength', [])
    
    # Generate RGB representation
    rgb_preview = create_rgb_preview(data, wavelengths)
    
    # Create figure
    plt.figure(figsize=(10, 8))
    plt.imshow(rgb_preview)
    plt.title("Input Hyperspectral Data (RGB Preview)")
    plt.axis('off')
    
    # Add information text
    rows, cols, bands = data.shape
    info_text = f"Shape: {rows} × {cols} × {bands}\n"
    
    # Add wavelength range if available
    if wavelengths and len(wavelengths) > 0:
        try:
            wave_floats = [float(w) for w in wavelengths]
            info_text += f"Wavelength range: {min(wave_floats):.1f} - {max(wave_floats):.1f}nm\n"
        except:
            pass
    
    # Add data range
    info_text += f"Data range: {np.nanmin(data):.4f} to {np.nanmax(data):.4f}"
    
    # Display info text with a background box
    plt.figtext(0.01, 0.01, info_text, fontsize=10, 
                bbox=dict(facecolor='white', alpha=0.7, boxstyle="round,pad=0.5"))
    
    # Save the image
    preview_path = output_path + '_input_preview.png'
    plt.savefig(preview_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved input preview: {preview_path}")
    return preview_path

def visualize_boundary_detection(data: np.ndarray, sample_mask: np.ndarray, 
                                boundary_points: list, center_x: int, center_y: int,
                                wavelengths: list, output_path: str, grayscale: np.ndarray = None, 
                                basic_mask: np.ndarray = None, brightness_low: float = None, brightness_high: float = None):
    """Create visualization of the boundary detection process with transparency"""
    print("Creating boundary detection visualization...")
    
    fig, axes = plt.subplots(1, 4, figsize=(20, 5))
    fig.patch.set_facecolor('lightgray')  # Gray background for figure
    
    # Panel 1: Original image with detected boundaries
    original_rgb = create_rgb_preview(data, wavelengths)
    axes[0].imshow(original_rgb)
    axes[0].plot(center_x, center_y, 'r+', markersize=15, markeredgewidth=3)
    
    # Plot boundary points on original image
    if boundary_points:
        for i in range(0, len(boundary_points), 10):
            y, x = boundary_points[i]
            axes[0].plot(x, y, 'ro', markersize=3, markeredgecolor='white', markeredgewidth=1)
    
    axes[0].set_title("Original + Detected Boundaries")
    axes[0].axis('off')
    axes[0].set_facecolor('lightgray')
    
    # Panel 2: Sample mask (all detected pixels)
    axes[1].imshow(sample_mask, cmap='gray')
    axes[1].set_title("Final Sample Mask\n(White = Selected)")
    axes[1].axis('off')
    axes[1].set_facecolor('lightgray')
    
    # Panel 3: Final result with transparency effect
    masked_rgb = create_rgb_preview(data, wavelengths)
    
    # Create RGBA image to show transparency
    rgba_result = np.zeros((masked_rgb.shape[0], masked_rgb.shape[1], 4))
    rgba_result[:, :, :3] = masked_rgb  # RGB channels
    rgba_result[:, :, 3] = sample_mask.astype(float)  # Alpha channel (transparency)
    
    # Show on gray background to highlight transparency
    axes[2].set_facecolor('gray')
    axes[2].imshow(rgba_result)
    axes[2].set_title("Final Result\n(Gray = Transparent)")
    axes[2].axis('off')
    
    # Panel 4: Just the brightness window pixels highlighted
    bright_viz = original_rgb.copy()
    
    # Create a mask overlay showing brightness window
    if grayscale is not None and basic_mask is not None and brightness_low is not None and brightness_high is not None:
        # Dim everything first
        bright_viz = bright_viz * 0.3
        
        # Highlight the brightness window pixels at full brightness
        window_mask = (grayscale >= brightness_low) & (grayscale <= brightness_high) & basic_mask
        bright_viz[window_mask] = original_rgb[window_mask]
        
        # Add colored indicators for filtered areas
        try:
            from scipy import ndimage
            
            # Show ultra-bright areas (reflections) in red
            ultra_bright = (grayscale > brightness_high) & basic_mask
            if np.any(ultra_bright):
                bright_viz[ultra_bright, 0] = 1.0  # Red for reflections
                bright_viz[ultra_bright, 1] = 0.3
                bright_viz[ultra_bright, 2] = 0.3
            
            # Show dim areas (shadows) in blue
            dim_areas = (grayscale < brightness_low) & basic_mask
            if np.any(dim_areas):
                bright_viz[dim_areas, 0] = 0.3
                bright_viz[dim_areas, 1] = 0.3
                bright_viz[dim_areas, 2] = 1.0  # Blue for shadows
                
        except:
            pass  # Skip coloring if scipy not available
    
    axes[3].imshow(bright_viz)
    axes[3].set_title("Brightness Window\n(Red=Reflection, Blue=Shadow)")
    axes[3].axis('off')
    axes[3].set_facecolor('lightgray')
    
    plt.tight_layout()
    viz_path = output_path + '_boundary_detection.png'
    plt.savefig(viz_path, dpi=150, bbox_inches='tight', facecolor='lightgray')
    plt.close()
    print(f"✓ Saved boundary visualization: {viz_path}")
    
    # Create enhanced cropped version with boundaries
    crop_viz_path = output_path + '_cropped_preview.png'
    
    # Get bounding box
    sample_coords = np.where(sample_mask)
    min_y = np.min(sample_coords[0])
    max_y = np.max(sample_coords[0])
    min_x = np.min(sample_coords[1])
    max_x = np.max(sample_coords[1])
    
    # Create cropped visualization with boundaries
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    fig.patch.set_facecolor('lightgray')
    
    # Original cropped area with boundaries
    original_crop = original_rgb[min_y:max_y+1, min_x:max_x+1, :]
    ax1.imshow(original_crop)
    
    # Add boundary points to cropped view
    if boundary_points:
        for i in range(0, len(boundary_points), 10):
            y, x = boundary_points[i]
            # Adjust coordinates to cropped view
            crop_y = y - min_y
            crop_x = x - min_x
            if 0 <= crop_y < original_crop.shape[0] and 0 <= crop_x < original_crop.shape[1]:
                ax1.plot(crop_x, crop_y, 'ro', markersize=3, markeredgecolor='white', markeredgewidth=1)
    
    ax1.set_title("Cropped Area + Boundaries")
    ax1.axis('off')
    ax1.set_facecolor('lightgray')
    
    # Masked cropped area with transparency
    cropped_mask = sample_mask[min_y:max_y+1, min_x:max_x+1]
    cropped_rgba = np.zeros((original_crop.shape[0], original_crop.shape[1], 4))
    cropped_rgba[:, :, :3] = original_crop
    cropped_rgba[:, :, 3] = cropped_mask.astype(float)
    
    ax2.set_facecolor('gray')
    ax2.imshow(cropped_rgba)
    ax2.set_title("Final Result (Gray = Transparent)")
    ax2.axis('off')
    
    plt.tight_layout()
    plt.savefig(crop_viz_path, dpi=150, bbox_inches='tight', facecolor='lightgray')
    plt.close()
    print(f"✓ Saved cropped preview: {crop_viz_path}")

def reliable_spatial_crop(data: np.ndarray, metadata: dict, output_path: str, threshold: float = 0.2, 
                         show_boundaries: bool = False, brightest_percent: float = 50.0, 
                         remove_brightest: float = 5.0, spectral_filter: bool = False, 
                         create_input_preview: bool = True):
    """Use proven spectral library functions - focus on middle brightness range to avoid shadows/reflections"""
    print(f"Reliable spatial crop (threshold: {threshold}, keep middle {brightest_percent}% after removing top {remove_brightest}%)")
    if spectral_filter:
        print("SPECTRAL FILTERING: Will keep only 400-750nm bands")
    print(f"Input shape: {data.shape}")
    
    # Generate input preview image if requested
    if create_input_preview:
        try:
            preview_path = generate_input_preview(data, metadata, output_path)
            print(f"Input preview generated: {preview_path}")
        except Exception as e:
            print(f"⚠️ Warning: Could not generate input preview: {e}")
            print("Continuing with processing...")
    
    # Apply spectral filtering first if requested (FROM -VISIBLE FILE)
    if spectral_filter:
        print("DEBUG: Starting spectral filtering...")
        wavelengths = metadata.get('wavelength', [])
        if wavelengths:
            wavelengths = np.array([float(w) for w in wavelengths])
            visible_mask = (wavelengths >= 400) & (wavelengths <= 750)
            visible_bands = np.where(visible_mask)[0]
            
            if len(visible_bands) > 0:
                # Filter data to visible range
                data = data[:, :, visible_bands]
                
                # Update wavelengths in metadata
                filtered_wavelengths = wavelengths[visible_mask]
                metadata = metadata.copy()
                metadata['wavelength'] = [str(w) for w in filtered_wavelengths]
                metadata['bands'] = len(visible_bands)
                
                print(f"Spectral filtering applied:")
                print(f"  Original bands: {len(wavelengths)} ({wavelengths[0]:.1f}-{wavelengths[-1]:.1f}nm)")
                print(f"  Filtered bands: {len(visible_bands)} ({filtered_wavelengths[0]:.1f}-{filtered_wavelengths[-1]:.1f}nm)")
                print(f"  New shape: {data.shape}")
                print(f"  Spectral reduction: {100*(1-len(visible_bands)/len(wavelengths)):.1f}%")
            else:
                print("⚠️ No bands found in 400-750nm range!")
                spectral_filter = False
        else:
            print("⚠️ No wavelength info available for spectral filtering!")
            spectral_filter = False
    
    print("DEBUG: About to extract data shape...")
    rows, cols, bands = data.shape
    print(f"DEBUG: Data shape extracted: {rows} x {cols} x {bands}")
    center_y, center_x = rows // 2, cols // 2
    
    # Check for data validity
    if np.all(np.isnan(data)):
        print("⚠️ ERROR: All data values are NaN - cannot process this file")
        return False
    
    # Check if data contains mostly NaN values
    valid_pixels = np.sum(~np.isnan(data))
    total_pixels = data.size
    valid_percentage = (valid_pixels / total_pixels) * 100
    
    print(f"Data validity check: {valid_pixels:,}/{total_pixels:,} valid pixels ({valid_percentage:.1f}%)")
    
    if valid_percentage < 5:  # Less than 5% valid data
        print(f"⚠️ ERROR: Too few valid pixels ({valid_percentage:.1f}%) - cannot reliably process this file")
        return False
    
    # Create grayscale image (mean across all bands, ignoring NaN values)
    print("DEBUG: Creating grayscale image...")
    grayscale = np.nanmean(data, axis=2)
    print(f"DEBUG: Grayscale shape: {grayscale.shape}, range: {np.nanmin(grayscale):.4f} to {np.nanmax(grayscale):.4f}")
    
    # Find sample area using threshold (to distinguish from background/cup)
    # Use ~np.isnan() to handle NaN values properly
    print("DEBUG: Creating basic mask...")
    basic_mask = (~np.isnan(grayscale)) & (grayscale > threshold)
    print(f"DEBUG: Basic mask created, {np.sum(basic_mask)} pixels above threshold")
    
    # Among the sample pixels, create brightness window with improved light bar detection
    sample_pixels = grayscale[basic_mask]
    if len(sample_pixels) > 0:
        # IMPROVED: Use statistical outlier detection for extreme values
        median_brightness = np.median(sample_pixels)
        std_brightness = np.std(sample_pixels)
        
        # Remove ultra-bright pixels (light bars) - more aggressive detection
        # Try 2.5 std devs instead of 3 to catch more light bar pixels
        extreme_bright_threshold = median_brightness + 2.5 * std_brightness
        
        # Remove very dim pixels (shadows) - use percentile
        low_percentile = 100 - brightest_percent - remove_brightest  # e.g., 25th percentile
        brightness_low = np.percentile(sample_pixels, low_percentile)
        
        print(f"Brightness filtering:")
        print(f"  Median: {median_brightness:.4f}, Std: {std_brightness:.4f}")
        print(f"  Removing bottom {low_percentile}% (shadows): < {brightness_low:.4f}")
        print(f"  Removing extreme outliers (light bars): > {extreme_bright_threshold:.4f}")
        
        # Combined mask: above basic threshold, above brightness_low, NOT extreme bright
        final_mask = basic_mask & (grayscale >= brightness_low) & (grayscale <= extreme_bright_threshold)
        
        brightness_high = extreme_bright_threshold  # For visualization
        
        print(f"Basic sample pixels: {np.sum(basic_mask)}")
        print(f"Middle pixels (filtered): {np.sum(final_mask)}")
        print(f"Reduction from brightness filtering: {100*(1-np.sum(final_mask)/np.sum(basic_mask)):.1f}%")
    else:
        print("⚠️ No pixels above threshold found!")
        final_mask = basic_mask
        brightness_low = threshold
        brightness_high = np.nanmax(grayscale) if not np.all(np.isnan(grayscale)) else threshold
    
    # Use the brightness-filtered mask for boundary detection
    thresholded_spectrum = grayscale.copy()
    thresholded_spectrum[~final_mask] = 0
    
    print("Finding sample boundaries on middle-brightness pixels...")
    
    # 360-degree boundary detection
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
    
    # Create final sample mask using brightness window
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
            # Use the brightness window criteria
            if pixel_distance <= boundary_dist * 0.95 and final_mask[row, col]:
                sample_mask[row, col] = True
    
    # Get bounding box
    sample_coords = np.where(sample_mask)
    min_y = np.min(sample_coords[0])
    max_y = np.max(sample_coords[0])
    min_x = np.min(sample_coords[1])
    max_x = np.max(sample_coords[1])
    
    print(f"Sample area: rows {min_y}-{max_y}, cols {min_x}-{max_x}")
    print(f"Valid sample pixels: {np.sum(sample_mask)}")
    
    # Create boundary visualization if requested
    if show_boundaries:
        wavelengths = metadata.get('wavelength', [])
        visualize_boundary_detection(data, sample_mask, boundary_points, 
                                   center_x, center_y, wavelengths, output_path,
                                   grayscale, basic_mask, brightness_low, brightness_high)
    
    # Simple rectangular crop
    cropped_data = data[min_y:max_y+1, min_x:max_x+1, :]
    cropped_mask = sample_mask[min_y:max_y+1, min_x:max_x+1]
    
    # Apply the mask to the cropped data
    final_cropped = cropped_data.copy().astype(np.float32)
    final_cropped[~cropped_mask, :] = np.nan  # Background becomes transparent
    
    print(f"Cropped shape: {final_cropped.shape}")
    print(f"Sample pixels with data: {np.sum(cropped_mask)}")
    print(f"Background pixels made transparent: {np.sum(~cropped_mask)}")
    
    # Calculate data reduction (FROM -VISIBLE FILE)
    original_pixels = rows * cols * bands  # Use original dimensions
    final_pixels = final_cropped.shape[0] * final_cropped.shape[1] * final_cropped.shape[2]
    valid_data_pixels = np.sum(cropped_mask) * final_cropped.shape[2]  # Only pixels with actual data
    
    spatial_reduction = (1 - (final_cropped.shape[0] * final_cropped.shape[1]) / (rows * cols)) * 100
    total_reduction = (1 - valid_data_pixels / original_pixels) * 100
    file_size_reduction = (1 - final_pixels / original_pixels) * 100
    
    print(f"\n" + "="*50)
    print("DATA REDUCTION SUMMARY:")
    print(f"Original size: {rows} × {cols} × {bands} = {original_pixels:,} values")
    print(f"Final size: {final_cropped.shape[0]} × {final_cropped.shape[1]} × {final_cropped.shape[2]} = {final_pixels:,} values")
    print(f"Valid data: {np.sum(cropped_mask):,} pixels × {final_cropped.shape[2]} bands = {valid_data_pixels:,} values")
    print(f"Spatial reduction: {spatial_reduction:.1f}%")
    print(f"File size reduction: {file_size_reduction:.1f}%") 
    print(f"Actual data reduction: {total_reduction:.1f}% (accounting for transparency)")
    
    if spectral_filter:
        spectral_reduction = (1 - final_cropped.shape[2] / bands) * 100
        print(f"Spectral reduction: {spectral_reduction:.1f}%")
        print(f"COMBINED REDUCTION: {total_reduction:.1f}% (spatial + spectral + brightness)")
    
    print("="*50)
    
    # Debug: Check if mask is being applied correctly
    valid_data_pixels_check = np.sum(~np.isnan(final_cropped[:, :, 0]))
    print(f"DEBUG: Valid data pixels in final result: {valid_data_pixels_check}")
    print(f"DEBUG: Should match sample pixels: {np.sum(cropped_mask)}")
    
    # EXACT SAVING LOGIC FROM -FIXED FILE (THAT WORKS!)
    try:
        # Force BIL format explicitly
        output_hdr = output_path + '.hdr'
        
        print(f"Final dimensions before save: {final_cropped.shape}")

        # Create new metadata with updated dimensions
        new_metadata = metadata.copy()
        new_metadata['lines'] = final_cropped.shape[0]
        new_metadata['samples'] = final_cropped.shape[1]
        new_metadata['bands'] = final_cropped.shape[2]
        new_metadata['interleave'] = 'bil'

        # Force data type to be consistent
        final_cropped = final_cropped.astype(np.float32)
    
        # Print metadata values for debugging
        print(f"Metadata dimensions: {new_metadata['lines']} x {new_metadata['samples']} x {new_metadata['bands']}")
        
        # Save using spectral library
        spectral.envi.save_image(output_hdr, final_cropped, 
                               metadata=new_metadata, 
                               force=True, 
                               ext='')
        
        # Check what files were created
        created_files = []
        for ext in ['', '.bil', '.bip', '.bsq']:
            test_file = output_path + ext
            if os.path.exists(test_file):
                size_mb = os.path.getsize(test_file) / (1024 * 1024)
                created_files.append((test_file, size_mb))
                print(f"✓ Created: {test_file} ({size_mb:.1f} MB)")
        
        if os.path.exists(output_hdr):
            print(f"✓ Created: {output_hdr}")
        
        # Rename to .bil if needed
        bil_target = output_path + '.bil'
        if not os.path.exists(bil_target) and created_files:
            # Find the data file and rename it to .bil
            data_file = created_files[0][0]  # First data file found
            if data_file != bil_target:
                os.rename(data_file, bil_target)
                print(f"✓ Renamed to: {bil_target}")
            
            # Rename header to .bil.hdr
            hdr_target = output_path + '.bil.hdr'
            if os.path.exists(output_hdr) and output_hdr != hdr_target:
                os.rename(output_hdr, hdr_target)
                print(f"✓ Renamed to: {hdr_target}")
        
        # Verify by reading back
        try:
            if os.path.exists(output_path + '.bil.hdr'):
                test_path = output_path + '.bil.hdr'
            else:
                test_path = output_hdr
                
            test_img = spectral.open_image(test_path)
            test_data = test_img.load()
            
            if test_data.shape == final_cropped.shape:
                print("✓ Verification successful!")
                print(f"✓ Output shape: {test_data.shape}")
                
                # Check for NaN values
                nan_count = np.sum(np.isnan(test_data))
                total_pixels = test_data.size
                print(f"✓ Transparent pixels: {nan_count}/{total_pixels} ({100*nan_count/total_pixels:.1f}%)")
                return True
            else:
                print(f"⚠️ Shape mismatch: {test_data.shape} vs {final_cropped.shape}")
                return False
                
        except Exception as e:
            print(f"⚠️ Verification failed: {e}")
            return False
            
    except Exception as e:
        print(f"Error saving with spectral library: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Reliable spatial cropping using spectral library - Fixed for Spectranon compatibility')
    parser.add_argument('--input', required=True, help='Input HDR file or directory containing HDR files')
    parser.add_argument('--output-dir', required=True, help='Output directory for processed files')
    parser.add_argument('--threshold', type=float, default=0.2, help='Threshold for sample detection')
    parser.add_argument('--show-boundaries', action='store_true', help='Create boundary detection visualization')
    parser.add_argument('--spectral-filter', action='store_true', help='Apply spectral filtering to keep only 400-750nm bands')
    parser.add_argument('--brightest-percent', type=float, default=70.0, help='Keep middle X%% of pixels by brightness (default: 70)')
    parser.add_argument('--remove-brightest', type=float, default=5.0, help='Remove top X%% brightest pixels (reflections) (default: 5)')
    parser.add_argument('--file-pattern', default='*.hdr', help='File pattern to match in batch mode (default: *.hdr)')
    parser.add_argument('--skip-existing', action='store_true', help='Skip files that have already been processed')
    parser.add_argument('--no-input-preview', action='store_true', help='Skip generating preview images of input files')

    args = parser.parse_args()
    
    # Make sure output directory exists
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Check if input is a directory or a single file
    if os.path.isdir(args.input):
        # Batch processing mode
        import glob
        
        # Find all HDR files in the directory matching the pattern
        file_pattern = os.path.join(args.input, args.file_pattern)
        input_files = sorted(glob.glob(file_pattern))
        
        if not input_files:
            print(f"⚠️ No files matching pattern '{args.file_pattern}' found in {args.input}")
            sys.exit(1)
        
        print(f"Found {len(input_files)} files to process in {args.input}")
        
        # Process each file
        successful = 0
        failed = 0
        skipped = 0
        
        for i, input_file in enumerate(input_files):
            # Get base filename for output - fix the naming pattern
            base_name = os.path.basename(input_file)
            # Remove file extension properly (could be .hdr, .bil.hdr, etc.)
            if '.' in base_name:
                base_name = base_name.split('.')[0]  # Get only the name part before any extension
            
            # Create proper output naming with _cropped suffix
            output_base = os.path.join(args.output_dir, f"{base_name}_cropped")
            output_bil = output_base + '.bil'
            output_hdr = output_base + '.bil.hdr'
            
            # Check if output already exists
            if args.skip_existing and (os.path.exists(output_bil) or os.path.exists(output_hdr)):
                print(f"\n[{i+1}/{len(input_files)}] Skipping {base_name} - output already exists")
                skipped += 1
                continue
            
            print(f"\n[{i+1}/{len(input_files)}] Processing {base_name}")
            print("="*50)
            
            try:
                # Load data
                print(f"Loading: {input_file}")
                img = spectral.open_image(input_file)
                data = img.load()
                
                print(f"Input: {data.shape}")
                print(f"Range: {np.min(data):.4f} to {np.max(data):.4f}")
                
                # Crop using reliable method
                success = reliable_spatial_crop(data, img.metadata, output_base, 
                                              args.threshold, args.show_boundaries, 
                                              args.brightest_percent, args.remove_brightest, 
                                              args.spectral_filter,
                                              not args.no_input_preview)
                
                if success:
                    print("\n" + "="*30)
                    print(f"✓ SPATIAL CROP COMPLETED SUCCESSFULLY: {base_name}")
                    if args.spectral_filter:
                        print("✓ Spectral filtering applied (400-750nm)")
                    print("✓ Spectranon-compatible .bil/.bil.hdr files created")
                    print("="*30)
                    successful += 1
                else:
                    print(f"✗ Cropping failed for {base_name}")
                    failed += 1
            
            except Exception as e:
                print(f"✗ Error processing {input_file}: {e}")
                failed += 1
        
        # Print batch summary
        print("\n" + "="*50)
        print(f"BATCH PROCESSING COMPLETE")
        print(f"Total files: {len(input_files)}")
        print(f"✓ Successfully processed: {successful}")
        print(f"✗ Failed: {failed}")
        if skipped > 0:
            print(f"⏭️ Skipped (already processed): {skipped}")
        print("="*50)
        
    else:
        # Single file mode - keep backward compatibility
        input_file = args.input
        # Extract base name for output
        base_name = os.path.basename(input_file)
        if base_name.lower().endswith('.hdr'):
            base_name = base_name[:-4]  # Remove .hdr extension
        
        output_base = os.path.join(args.output_dir, f"{base_name}_cropped")
        
        # Load data
        print(f"Loading: {input_file}")
        img = spectral.open_image(input_file)
        data = img.load()
        
        print(f"Input: {data.shape}")
        print(f"Range: {np.min(data):.4f} to {np.max(data):.4f}")
        
        # Crop using reliable method
        success = reliable_spatial_crop(data, img.metadata, output_base, 
                                      args.threshold, args.show_boundaries, 
                                      args.brightest_percent, args.remove_brightest, 
                                      args.spectral_filter,
                                      not args.no_input_preview)
        
        if success:
            print("\n" + "="*50)
            print("✓ SPATIAL CROP COMPLETED SUCCESSFULLY")
            if args.spectral_filter:
                print("✓ Spectral filtering applied (400-750nm)")
            print("✓ Spectranon-compatible .bil/.bil.hdr files created")
            print("="*50)
        else:
            print("✗ Cropping failed")

if __name__ == "__main__":
    main()