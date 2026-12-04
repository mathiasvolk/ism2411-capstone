**Name:** Mathias Volk

**Semester:** Fall 2026

**Instructor:** Dr. Markum Reed

## YouTube Presentation

**Link:** 

[![Capstone video](https://img.youtube.com/vi/lWPElppSmsE/0.jpg)](https://www.youtube.com/watch?v=lWPElppSmsE)

## About This Repo

This project analyses a dataset related to ticket sales data at an arena that hosts hockey, basketball, concerts, comedy, and family shows. It contains information about ticket prices, event types, seat sections, sales channels, and more. 

The purpose of this project is to clean the Dataset, explore the information using python, and answer business questions in relation to it. 

## Project Structure

-`data/` - Original & cleaned data files in csv format.

-`charts/` - Charts created during the analysis, pertaining to the business questions. 

-`capstone_mathiasvolk.py` - Python code used to load, clean, and analyze the dataset.

-`report.pdf` - Final written report. 

## Required Packages

- pandas
- matplotlib
- seaborn

## How to Run

1. Download or clone this repository
2. Make sure the dataset is inside the `data` folder.
Install the required packages:
   ```bash
   pip install pandas matplotlib seaborn
   ```
4. Run the script:
   ```bash
   python3 capstone_mathiasvolk.py
   ``` 

## Business Questions

1. What is the average revenue per ticket compare across event types, and how does revenue share and ticket volume share shape each category's performance?

2. How does booking time before event vary across seat sections, and do premium sections book further in advance than standard seating?
  
3. Which months in 2025 recorded the highest average time of booking before the event, and is this in any way correlated with sporting event off seasons?

4. Is there a difference between average ticket price across sales channels, and if so, is there a reason for it?

## Findings

1) Concerts drove 48.34% of Revenue Share vs. 36.46% of Volume Share ($111.20 per ticket), out earning their volume share by 11.88 percentage points. Family shows had the lowest revenue per ticket ($41.30), with 6.54% revenue share against 13.27% volume share.

2) Suites had the lowest Median Days Before Event (DBE) at 7.00, followed by Club at 8.50. While these differences are modest compared to the remaining sections, which had a Median DBE of 9.00, this difference shows that premium buyers tend to book closer to the event, while standard sections show comparable median lead times.

3) June had the highest median lead time at 11.00 days (Mean 17.65), followed by March at 10.50 days (mean 17.20), while January, April, May, August, and December tied at 8.00 median days. The 3-day (about 37%) gap from 8.00 to 11.00 days from May to June is an example of an increase aligning partly with sporting event (30% of ticket share) playoff / off-season windows alongside shifts across the 70% remaining ticket share.

4) Resellers had the highest ticket prices ($116.11 mean, $90.72 median), followed by uncategorized (NaN) sales ($97.37 mean, $79.77 median), while Box Office ($85.94 mean, $68.26 median) and Website ($87.83 mean, $68.26 median) were lowest. The Reseller median sits about 32.9% above the $68.26 and $68.44 Box Office/Website Median, reflecting resale markups and possible unmapped/secondary activity in NaN Rows.

## AI Disclosure 

Google Gemini AI Was used for minor debugging & syntax help, as well as grammar checks on the business questions & final written analysis. 

