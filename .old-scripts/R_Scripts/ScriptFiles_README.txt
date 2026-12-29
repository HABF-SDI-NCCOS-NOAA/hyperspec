This README file is for analyzing the hyperspec datasets using the provided script files. All data is analyzed in R (version) using
the RStudio IDE (version). The following packages must be installed:

- dpylr
- tidyr
- tidyverse
- openxlsx
- xlsx
- zoo
- data.table
- DescTools
- multimode
- pracma
- ggformula
- tm

All script files are numbered in numerical order as to which script files you'll need to run before you can advance to the next
sequential script file. A brief explanation of each script file is provided below:


**01_hyperspec_ROI_analysis.R**

- This script file is what is used first to convert the text files containing each ROI into an xlsx file for each cyanobacteria
  species. Each user must define the path where the ROI text files are located as well as the path where the new xlsx files are saved.
  Otherwise, the user does not need to change any of the code and is written to be automated. Use shift+control+enter to run this
  script. This script file contains annotations to understand how the script is run.

**02_hyperspec_generate_data.R**

- This file contains a script to transform the ROI data (in xlsx form produced from the last script), provide raw means, generate
  smoothed data, calculate the normalized data (normalized from the max value between 700nm-730nm), and the first/second derivatives. 
  Each user must define the path where the ROI xlsx files are located as well as the path where the new xlsx files are saved. New 
  folders are automatically generated to contain the newly calculated xlsx files. Otherwise, the user does not need to change any of 
  the code and is written to be automated. Use shift+control+enter to run this script. This script file contains annotations to 
  understand how the script is run.

**03_hyperspec_find_peaks.R**

- This file contains a script that determines peaks and their respective sections within the spectra for all species. This script file
  is split into five sections and must be run section by section (rather than autonomously), as file paths will change within each
  section.

- The most important thing to note is for section 3, determining peaks for each genus/species has variables that are different for each. Here
  is the reference for those values for both positive/negative peaks:

	- Anabaena (for all species):
		- Positive: minpeakdistance=6, npeaks=7
		- Negative: minpeakdistance=7, npeaks=8

	- Anathece (for all species):
		- Positive: minpeakdistance=6, npeaks=9
		- Negative: minpeakdistance=6, npeaks=10

	- Aphanizomenon:
		- Positive: minpeakdistance=7, npeaks=9
		- Negative: minpeakdistance=5, npeaks=10

	- Microcystis (for all species):
		- Positive: minpeakdistance=7, npeaks=8
		- Negative: minpeakdistance=8, npeaks=7

	- Oscillatoria:
		- Positive: minpeakdistance=8, npeaks=8
		- Negative: minpeakdistance=7, npeaks=10

	- Pseudoanabaena (for all species):
		- Positive: minpeakdistance=8, npeaks=8
		- Negative: minpeakdistance=6, npeaks=10

	- Synechocystis:
		- Positive: minpeakdistance=8, npeaks=8
		- Negative: minpeakdistance=6, npeaks=10