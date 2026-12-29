#!/usr/bin/env python3
"""
Spectral Matrix Extractor - Extract every valid pixel with full spectral information
"""

import numpy as np
import spectral
import os
import argparse
import glob
import pandas as pd
from pathlib import Path
import time
import h5py
from scipy.io import savemat
import pickle

def extract_spectral_matrix(input_file, include_coordinates=True, include_metadata=True):
    """
    Extract all valid (non-NaN) pixels with full spectral information
    
    Returns:
    - spectral_matrix: (n_pixels, n_bands) array of spectral values
    - coordinates: (n_pixels, 2) array of [row, col] coordinates (if include_coordinates=True)
    - metadata: dict with wavelengths, sample info, etc. (if include_metadata=True)
    """
    
    print(f"Loading: {input_file}")
    
    # Load hyperspectral image
    img = spectral.open_image(input_file)
    data = img.load()
    
    print(f"Image shape: {data.shape}")
    print(f"Data type: {data.dtype}")
    print(f"Data range: {np.nanmin(data):.4f} to {np.nanmax(data):.4f}")
    
    # Find valid pixels (not NaN)
    # Check first band for NaN mask (assuming all bands have same mask)
    valid_mask = ~np.isnan(data[:, :, 0])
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
    if include_coordinates:
        coordinates = np.column_stack([rows, cols])
        result['coordinates'] = coordinates
        print(f"Coordinates shape: {coordinates.shape}")
    
    # Include metadata if requested
    if include_metadata:
        metadata = {
            'original_shape': data.shape,
            'valid_pixel_count': valid_pixel_count,
            'total_pixel_count': data.shape[0] * data.shape[1],
            'input_file': str(input_file)
        }
        
        # Add wavelengths if available
        if 'wavelength' in img.metadata:
            wavelengths = [float(w) for w in img.metadata['wavelength']]
            metadata['wavelengths'] = wavelengths
            metadata['wavelength_range'] = [min(wavelengths), max(wavelengths)]
            print(f"Wavelengths: {len(wavelengths)} bands ({min(wavelengths):.1f}-{max(wavelengths):.1f} nm)")
        
        # Add other relevant metadata
        for key in ['samples', 'lines', 'bands', 'data type', 'interleave']:
            if key in img.metadata:
                metadata[key] = img.metadata[key]
        
        result['metadata'] = metadata
    
    return result

def save_spectral_data(data_dict, output_path, format='npz'):
    """Save spectral data in various formats"""
    
    output_path = Path(output_path)
    base_name = output_path.stem
    
    if format == 'npz':
        # NumPy compressed format (recommended for Python)
        output_file = output_path.with_suffix('.npz')
        np.savez_compressed(output_file, **data_dict)
        print(f"✓ Saved to NPZ: {output_file}")
        
    elif format == 'hdf5' or format == 'h5':
        # HDF5 format (good for large datasets, cross-platform)
        output_file = output_path.with_suffix('.h5')
        with h5py.File(output_file, 'w') as f:
            for key, value in data_dict.items():
                if isinstance(value, dict):
                    # Handle nested metadata
                    grp = f.create_group(key)
                    for k, v in value.items():
                        if isinstance(v, (list, tuple)):
                            v = np.array(v)
                        if isinstance(v, str):
                            grp.attrs[k] = v
                        else:
                            grp.create_dataset(k, data=v)
                else:
                    f.create_dataset(key, data=value, compression='gzip')
        print(f"✓ Saved to HDF5: {output_file}")
        
    elif format == 'mat':
        # MATLAB format
        output_file = output_path.with_suffix('.mat')
        # Flatten nested dictionaries for MATLAB compatibility
        flat_dict = {}
        for key, value in data_dict.items():
            if isinstance(value, dict):
                for k, v in value.items():
                    flat_dict[f"{key}_{k}"] = v
            else:
                flat_dict[key] = value
        savemat(output_file, flat_dict)
        print(f"✓ Saved to MAT: {output_file}")
        
    elif format == 'csv':
        # CSV format (spectral matrix only, with optional wavelength headers)
        output_file = output_path.with_suffix('.csv')
        spectral_df = pd.DataFrame(data_dict['spectral_matrix'])
        
        # Add wavelength column names if available
        if 'metadata' in data_dict and 'wavelengths' in data_dict['metadata']:
            wavelengths = data_dict['metadata']['wavelengths']
            spectral_df.columns = [f"band_{i}_{w:.1f}nm" for i, w in enumerate(wavelengths)]
        else:
            spectral_df.columns = [f"band_{i}" for i in range(spectral_df.shape[1])]
        
        # Add coordinates if available
        if 'coordinates' in data_dict:
            coords_df = pd.DataFrame(data_dict['coordinates'], columns=['row', 'col'])
            final_df = pd.concat([coords_df, spectral_df], axis=1)
        else:
            final_df = spectral_df
        
        final_df.to_csv(output_file, index=False, mode = 'w')
        print(f"✓ Saved to CSV: {output_file}")
        
        # Save metadata separately
        if 'metadata' in data_dict:
            meta_file = output_path.with_name(base_name + '_metadata.txt')
            with open(meta_file, 'w') as f:
                for key, value in data_dict['metadata'].items():
                    f.write(f"{key}: {value}\n")
            print(f"✓ Saved metadata: {meta_file}")
    
    elif format == 'pickle':
        # Python pickle format (preserves all data types)
        output_file = output_path.with_suffix('.pkl')
        with open(output_file, 'wb') as f:
            pickle.dump(data_dict, f)
        print(f"✓ Saved to Pickle: {output_file}")
    
    else:
        raise ValueError(f"Unsupported format: {format}")
    
    return output_file

def batch_extract_spectral_matrices(input_dir, output_dir, format='npz', include_coordinates=True, 
                                   include_metadata=True, recursive=True):
    """Extract spectral matrices from all processed hyperspectral images in a directory"""
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Find all processed hyperspectral files
    search_patterns = ['*.bil.hdr', '*.hdr']
    files = []
    
    input_path = Path(input_dir)
    for pattern in search_patterns:
        if recursive:
            files.extend(input_path.rglob(pattern))
        else:
            files.extend(input_path.glob(pattern))
    
    files = [str(f) for f in files]
    files.sort()
    
    print(f"Found {len(files)} hyperspectral files")
    print(f"Output format: {format}")
    print(f"Include coordinates: {include_coordinates}")
    print(f"Include metadata: {include_metadata}")
    
    successful = 0
    failed = 0
    total_pixels = 0
    
    for i, input_file in enumerate(files, 1):
        try:
            print(f"\n[{i}/{len(files)}] Processing: {Path(input_file).name}")
            
            # Extract spectral matrix
            result = extract_spectral_matrix(input_file, include_coordinates, include_metadata)
            
            # Generate output filename
            input_name = Path(input_file).stem
            if input_name.endswith('.bil'):
                input_name = input_name[:-4]
            
            # Create a unique output path for each input file
            output_path = Path(output_dir) / f"{input_name}_spectral"
            
            # Save in requested format
            output_file = save_spectral_data(result, output_path, format)
            
            pixel_count = result['spectral_matrix'].shape[0]
            total_pixels += pixel_count
            successful += 1
            
            print(f"✓ Success: {pixel_count:,} pixels extracted")
            
        except Exception as e:
            print(f"✗ Error processing {input_file}: {e}")
            failed += 1
    
    # Final summary
    print(f"\n" + "="*60)
    print("BATCH SPECTRAL EXTRACTION COMPLETE")
    print(f"="*60)
    print(f"Files processed: {len(files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Total pixels extracted: {total_pixels:,}")
    print(f"Output directory: {output_dir}")
    print(f"Format: {format}")
    print(f"="*60)

def load_spectral_data(file_path):
    """Convenience function to load saved spectral data"""
    
    file_path = Path(file_path)
    
    if file_path.suffix == '.npz':
        data = np.load(file_path)
        return {key: data[key] for key in data.files}
    
    elif file_path.suffix == '.h5':
        result = {}
        with h5py.File(file_path, 'r') as f:
            for key in f.keys():
                if isinstance(f[key], h5py.Group):
                    # Handle metadata group
                    result[key] = {}
                    for k in f[key].keys():
                        result[key][k] = f[key][k][...]
                    for k in f[key].attrs.keys():
                        result[key][k] = f[key].attrs[k]
                else:
                    result[key] = f[key][...]
        return result
    
    elif file_path.suffix == '.pkl':
        with open(file_path, 'rb') as f:
            return pickle.load(f)
    
    elif file_path.suffix == '.mat':
        from scipy.io import loadmat
        return loadmat(file_path)
    
    else:
        raise ValueError(f"Unsupported file format: {file_path.suffix}")

def main():
    parser = argparse.ArgumentParser(description='Extract spectral matrices from hyperspectral images')
    
    # Mode selection
    subparsers = parser.add_subparsers(dest='mode', help='Processing mode')
    
    # Single file mode
    single_parser = subparsers.add_parser('single', help='Process single file')
    single_parser.add_argument('input_file', help='Input hyperspectral file (.hdr)')
    single_parser.add_argument('output_file', help='Output file path')
    single_parser.add_argument('--format', choices=['npz', 'hdf5', 'h5', 'mat', 'csv', 'pickle'], 
                              default='npz', help='Output format (default: npz)')
    
    # Batch mode
    batch_parser = subparsers.add_parser('batch', help='Process directory of files')
    batch_parser.add_argument('input_dir', help='Input directory containing hyperspectral files')
    batch_parser.add_argument('output_dir', help='Output directory for spectral matrices')
    batch_parser.add_argument('--format', choices=['npz', 'hdf5', 'h5', 'mat', 'csv', 'pickle'], 
                             default='npz', help='Output format (default: npz)')
    batch_parser.add_argument('--no-recursive', action='store_true', help='Don\'t search subdirectories')
    
    # Common options
    for p in [single_parser, batch_parser]:
        p.add_argument('--no-coordinates', action='store_true', help='Don\'t include pixel coordinates')
        p.add_argument('--no-metadata', action='store_true', help='Don\'t include metadata')
    
    args = parser.parse_args()
    
    if not args.mode:
        parser.print_help()
        return
    
    include_coordinates = not args.no_coordinates
    include_metadata = not args.no_metadata
    
    if args.mode == 'single':
        # Process single file
        print(f"Processing single file: {args.input_file}")
        result = extract_spectral_matrix(args.input_file, include_coordinates, include_metadata)
        output_file = save_spectral_data(result, args.output_file, args.format)
        print(f"✓ Complete! Saved to: {output_file}")
        
    elif args.mode == 'batch':
        # Process batch
        recursive = not args.no_recursive
        batch_extract_spectral_matrices(
            args.input_dir, 
            args.output_dir, 
            args.format, 
            include_coordinates, 
            include_metadata, 
            recursive
        )

if __name__ == "__main__":
    main()
