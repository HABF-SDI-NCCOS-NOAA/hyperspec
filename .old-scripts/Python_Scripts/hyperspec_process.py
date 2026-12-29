#!/opt/anaconda3/envs/saps3/bin/python3.12

import os
import sys
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
from tqdm import tqdm

import Sapslib.Hyperspectral_File

# avoid error if no X server running
plt.switch_backend('agg')

"""
:Description: Process hyperspectral image file(s) of algae samples to classify
    and extract algae/bloom pixels.

    Input: gdal supported raster file(s) of "raw" hyperspectal images.

    Output: Output filenames are prefix with the input filename excluding the
        extension. For each input file:

        - <infilebasename>.csv: CSV file containing all classified bloom pixels
            columns for each wavelength
            row for each pixel
        - <infilebasename>_RGB.png: RGB image
        - <infilebasename>_masked_RGB.png: masked RGB png image showing
            only bloom pixels
        - <infilebasename>_sum.csv: CSV file of summary statistics from all bloom pixels
            columns for each wavelength
            row for each statistic
        - <infilebasename>_sum.png: spectral plot of summary bloom statistics
            showing mean and median with shaded area highlighing 2*sdev
        - histogram
            r560
            ss560

:Author: Andrew Meredith

:Date: 2023-04-27

"""


def get_files(f, flist=False):
    """ """
    if flist:
        flist_pth = Path(f)
        if not flist_pth.exists():  # Fixed: Added missing parentheses
            sys.exit(f'Filelist file "{f}" not found...exiting.')

        with open(flist_pth, 'r') as fh:
            # Read paths from file
            raw_paths = [fn.strip() for fn in fh.readlines() if not fn.startswith('#')]
            
            # Handle Linux-style paths on Windows
            fn_pths = []
            for path in raw_paths:
                if os.name == 'nt' and path.startswith('/l/'):
                    # Convert Linux path to Windows path
                    # Replace /l/ with an appropriate Windows drive or UNC path
                    windows_path = path.replace('/l/', 'L:/')  # Adjust this to your actual mapping
                    fn_pths.append(Path(windows_path))
                else:
                    fn_pths.append(Path(path))
    else:
        fns_pat_pth = Path(f)
        fn_pths = [fn_pth for fn_pth in fns_pat_pth.parent.glob(fns_pat_pth.name)]

    return fn_pths


def setup_parser():
    """
    Setup argument parser for script.

    Returns:
        parser object.
    """

    parser = argparse.ArgumentParser(
        description='Process hyperspectral image file(s) of algae samples to classify and extract algae/bloom pixels.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    me_group = parser.add_mutually_exclusive_group(required=True)
    me_group.add_argument(
        '--fn',
        action='store',
        help='Hyperspectral data file. For ENVI files specifiy the data file (i.e. ".bil" not the ".hdr"). The filename may include wildcards (e.g. "*" or "?") to select multiple files.',
    )
    me_group.add_argument(
        '--filelist',
        action='store',
        help='List of hyperspectral data files (including the linux file path). For ENVI files specifiy the data file (i.e. ".bil" not the ".hdr")',
    )
    parser.add_argument(
        '--ss560_thresholds',
        action='store',
        type=float,
        help='Space-separated list of SpectralShape 560 classification threshold(s). The threshold selected for a file is based on the median of the ss560 after applying the minimum ss560 threshold and the ss560_cutoffs.',
        nargs='+',
        default=[0.07, 0.1, 0.12],
    )
    parser.add_argument(
        '--ss560_cutoffs',
        action='store',
        type=float,
        help='Space-separated list that defines ss560 median cutoff values for selecting which ss560_threshold to apply. There should be 1-less items than ss560_thresholds specified. Ignore if only a single ss560_threshold specified.',
        nargs='+',
        default=[0.11, 0.13],
    )
    parser.add_argument(
        '--out_dir',
        action='store',
        help='Name of output directory. (It will be created if it does not exist.)',
        default='/projects/Radiometry/Lab-hyperspec/Hyperspec_Automated',
    )
    # parser.add_argument('--rgb_suffix', action='store', help='Suffix to append to RGB filename.', default='_RGB')
    parser.add_argument(
        '--testing',
        action='store_true',
        help='Testing mode.',
        default=False,
    )
    return parser

def parse_filename_components(filename_stem):
    """
    Parse components from a filename stem like 'ANATHECE_SP_BLCCF164_50%_1'
    Returns a tuple of (genus_species, culture_id, sample_details)
    """
    parts = filename_stem.split('_')
    
    # Handle genus_species (could be GENUS_SP or GENUS_SPECIES)
    if len(parts) >= 2 and parts[1] == 'SP':
        genus_species = f"{parts[0]}_{parts[1]}"
        remaining = parts[2:]
    else:
        genus_species = f"{parts[0]}_{parts[1]}"
        remaining = parts[2:]
    
    # Next part is usually the culture ID (starts with BL, UTC, etc.)
    culture_id = remaining[0] if remaining else "UNKNOWN"
    
    # Everything else becomes the sample details (we won't use this for directories anymore)
    sample_details = "_".join(remaining[1:]) if len(remaining) > 1 else "UNKNOWN"
    
    return genus_species, culture_id, sample_details

def create_hierarchical_dirs(base_dir, filename_stem):
    """
    Create hierarchical directories based on filename components
    Returns the final directory path - now only using genus_species and culture_id
    """
    genus_species, culture_id, _ = parse_filename_components(filename_stem)
    
    # Create directories
    genus_dir = base_dir / genus_species
    genus_dir.mkdir(exist_ok=True)
    
    culture_dir = genus_dir / culture_id
    culture_dir.mkdir(exist_ok=True)
    
    # Return culture_dir instead of creating a third level directory
    return culture_dir

def main():
    # parser
    parser = setup_parser()
    args = parser.parse_args()

    if len(args.ss560_thresholds) > 1 and len(args.ss560_thresholds) - 1 != len(args.ss560_cutoffs):
        sys.exit('You must specify one less ss560_cutoffs value than ss560_thresholds.')

    if args.filelist is None:
        fn_pths = get_files(args.fn)
    else:
        fn_pths = get_files(args.filelist, flist=True)

    print(f'Info: {len(fn_pths)} files to process.')

    if len(fn_pths) == 0:
        return

    save_dir = Path.cwd()
    out_dir_pth = Path(args.out_dir).absolute()
    out_dir_pth.mkdir(parents=True, exist_ok=True)
    
    # Create main subdirectories for different output types
    raw_data_dir = out_dir_pth / "Raw_Data"
    summed_data_dir = out_dir_pth / "Summed_Data"
    image_outputs_dir = out_dir_pth / "Image_Outputs"
    
    raw_data_dir.mkdir(exist_ok=True)
    summed_data_dir.mkdir(exist_ok=True)
    image_outputs_dir.mkdir(exist_ok=True)
    
    os.chdir(out_dir_pth)

    for fn_pth in tqdm(fn_pths, desc="Processing Files", unit="file"):
        if not fn_pth.exists():
            tqdm.write(f'Warning: {fn_pth} not found...skipping.')
            continue

        tqdm.write(f'Info: Processing {fn_pth.name}.')

        hs = Sapslib.Hyperspectral_File.File(
            str(fn_pth),
            testing=args.testing,
        )

        hs.ss560_thresholds = args.ss560_thresholds
        hs.ss560_cutoffs = args.ss560_cutoffs
        hs.load_data()

        # classification method
        method = 'opt6'
        nonbloom_mask = hs.make_nonbloom_mask(method)

        if nonbloom_mask is not None:
            # Create hierarchical directories for this file
            raw_data_subdir = create_hierarchical_dirs(raw_data_dir, hs.fn_pth.stem)
            summed_data_subdir = create_hierarchical_dirs(summed_data_dir, hs.fn_pth.stem)
            image_outputs_subdir = create_hierarchical_dirs(image_outputs_dir, hs.fn_pth.stem)

            # *** SET THE OUTPUT DIRECTORY FOR HISTOGRAMS IN THE HS OBJECT ***
            # This will ensure all outputs from methods in the Hyperspectral_File go to this directory
            hs.output_dir = str(image_outputs_subdir)
            
            rgb_bands = hs.rgb_bands
            rgb = hs.make_rgb(rgb_bands)

            # Scale RGB image first
            rgb_scaled = hs.scale_rgb(rgb)
            
            # Save RGB image in Image_Outputs hierarchical directory
            rgb_fn_pth = image_outputs_subdir / f'{hs.fn_pth.stem}_RGB.tif'
            hs.save_img(
                str(rgb_fn_pth),
                rgb_scaled,
                ['red', 'green', 'blue'],
                f"RGB image from {hs.fn}: red={rgb_bands['red']}, green={rgb_bands['green']}, blue={rgb_bands['blue']}"
            )
            tqdm.write(f'Created RGB image {rgb_fn_pth}')

            # buffer
            if hs.buffer_size > 0:
                nonbloom_mask = hs.buffer_mask(
                    nonbloom_mask,
                    hs.buffer_size,
                )

            # Save masked RGB image with mask applied in Image_Outputs hierarchical directory
            rgb_masked_scaled = hs.scale_rgb(
                rgb,
                mask=nonbloom_mask,
            )
            rgb_fn_pth = image_outputs_subdir / f'{hs.fn_pth.stem}_masked_RGB.tif'
            hs.save_img(
                str(rgb_fn_pth),
                rgb_masked_scaled,
                ['red', 'green', 'blue'],
                f"Masked RGB image from {hs.fn}: red={rgb_bands['red']}, green={rgb_bands['green']}, blue={rgb_bands['blue']}"
            )
            tqdm.write(f'Created masked RGB image {rgb_fn_pth}')
            
            # Extract bloom pixels - passing the nonbloom_mask
            df = hs.extract_bloom_pixels(nonbloom_mask)

            # Save all bloom pixels to CSV in Raw_Data hierarchical directory
            csv_fn_pth = raw_data_subdir / f'{hs.fn_pth.stem}.csv'
            df.to_csv(
                csv_fn_pth,
                index=False,
                float_format='%0.4f',
            )
            tqdm.write(f'Extracted "bloom" pixels saved to {csv_fn_pth}')

            # get summary stats for extracted bloom pixels
            df_sum = hs.bloom_pixel_stats(df)
            csv_fn_pth = summed_data_subdir / f'{hs.fn_pth.stem}_sum.csv'
            df_sum.to_csv(
                csv_fn_pth,
                index=True,
                float_format='%0.4f',
            )
            tqdm.write(f'Summary statistics of "bloom" pixels for requested bands in {csv_fn_pth}')

            plot_fn_pth = image_outputs_subdir / f'{hs.fn_pth.stem}_sum.png'
            df_sum_trans = df_sum.T
            df_sum_trans.index.name = 'wavelength'

            df_sum_trans.plot(
                y=['mean', 'median'],
                rot=90,
                colormap='viridis',
                figsize=(8, 6),
            )

            plt.fill_between(
                df_sum_trans.index,
                df_sum_trans['mean'] - 2 * df_sum_trans['std'],
                df_sum_trans['mean'] + 2 * df_sum_trans['std'],
                color='b',
                alpha=0.2,
            )

            plt.savefig(plot_fn_pth)
            plt.close()
            
            # If histograms get generated elsewhere, you may need to move them
            # after processing completes
            for hist_suffix in ['_r560_hist.png', '_ss560_hist.png']:
                src_file = out_dir_pth / f"{hs.fn_pth.stem}{hist_suffix}"
                if src_file.exists():
                    dst_file = image_outputs_subdir / f"{hs.fn_pth.stem}{hist_suffix}"
                    src_file.replace(dst_file)  # Move the file
                    print(f"Moved {hist_suffix[1:]} to {image_outputs_subdir}")

        else:
            tqdm.write(f'Warning: All pixels masked as non-bloom...skipping {fn_pth}.')

    os.chdir(save_dir)

if __name__ == '__main__':
    main()
