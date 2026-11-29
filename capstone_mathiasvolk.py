"""
ISM2411 Capstone — Ticket Sales Dataset Analysis
Author: Mathias Volk
Date:   29/11/2026

Business Questions:
  1. [Your question 1]
  2. [Your question 2]
  3. [Your question 3]

AI Disclosure: [What, if anything, you used AI for]
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


print("-- 1. LOAD ----------")
print()

DATA_FILE = "data/capstone_ticket_sales.csv" #Filename
df = pd.read_csv(DATA_FILE)
pd.set_option("display.float_format", "{:,.2f}".format)

print("Raw Shape:", df.shape)
print("\nFirst 5 Rows:")
print(df.head())

print("\nInfo:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

print("\nNumeric Summary:")
print(df.describe())

for col in df.select_dtypes(include="object").columns:
    print(f"\nValue Counts for {col}:")
    print(df[col].value_counts(dropna=False))

print("Exact duplicates:", df.duplicated().sum())

sorted(df["Event Type"].dropna().str.split().str.join(" ").str.lower().unique())

"""
--- Pre Clean Observations ---

1. Row Shape (5000, 9) is correct
2. First 5 rows look correct

3. Purchase date is listed as str, needs to be datetime64
4. Ticket price is listed as str, needs to be float64
5. Missing 36 Purchase Date, 103 Sales Channel, 110 Days Before event - none are major. 

6. Max ticket sale of 9,999 needs to be removed - this is a placeholder. Also look at ticket sales of 0. 
7. Everything else looks to be about right. 

8. Date formats need to be standardized.
9. Event type formatting need to be standardized. Also look for typos. 

10. Seat Section counts look fine. 
11. Sales channel counts look fine. 
12. Value counts for Fan Type look correct. 
13. Value counts for ticket price should be looked at. Remove $ sign, look at - signs (possible refund.)
14. 40 exact duplicates, should be removed. 


"""

