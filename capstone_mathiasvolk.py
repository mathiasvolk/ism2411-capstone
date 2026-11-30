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

print(sorted(df["Event Type"].dropna().str.split().str.join(" ").str.lower().unique()))

"""
--- Pre Clean Observations ---

5. Missing 36 Purchase Date, 103 Sales Channel, 110 Days Before event - none are major. 
6. Max ticket sale of 9,999 needs to be removed - this is a placeholder. Also look at ticket sales of 0. 
13. Value counts for ticket price should be looked at. look at - signs (possible refund.)
"""
print("-- 2. CLEAN ----------")
print()

#Standardize Column Names
#Reason: Fixes formatting, allows for proper processing. 
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

#Remove Duplicates
#Reason: Prevents data from being skewed. 
df = df.drop_duplicates()

#Make Purchase Date into datetime64 
#Reason: Allows for proper processing of purchase dates 
#(as in, by making it into a datetime we can properly use the numbers in future visualizations.) 

#Fix values in other formats for the sake of uniformity and proper processing.
#Reason: Allows us to count dates that could not be converted, standardize all others.

df["purchase_date"] = pd.to_datetime(df["purchase_date"], format="mixed", errors = "coerce")
print("Invalid dates:", df["purchase_date"].isna().sum())

#Corrects Ticket Price formatting issues, removing commas and dollar signs. Then converts to float. 
# Reason: Strip currency symbols and commas, then convert ticket prices to numeric floats cleanly.

df["ticket_price"] = pd.to_numeric(
    df["ticket_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip(),
    errors="coerce",
)
#Remove Ticket Sales of 9,999 and 0.
#Reason: Ticket sales of 9,999 are placeholders, 0 is not possible.
df = df[df["tickets"] != 9999]
df = df[df["tickets"] != 0]

#Standardize Event Typing
#Reason: Standardize event_type spacing and misspellings (such as "Concrt") into consistent categories.

df["event_type"] = (
    df["event_type"]
    .astype("string")
    .str.strip()
    .str.title()
    .replace({
        "Concrt" : "Concert",
        "Conc" : "Concert", 
    })
)


# Reason: Save a temporary cleaned CSV to inspect output and verify saved dtypes.
df.to_csv("data/clean_ticket_sales.csv", index=False)

df_check = pd.read_csv("data/clean_ticket_sales.csv")
print(df_check.info())

df_check_dates = pd.read_csv("data/clean_ticket_sales.csv", parse_dates=["purchase_date"])
print(df_check_dates.info())

