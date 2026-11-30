"""
ISM2411 Capstone — Ticket Sales Dataset Analysis
Author: Mathias Volk
Date:   29/11/2026

Business Questions:
  1. [Your question 1]
  2. [Your question 2]
  3. [Your question 3]
  4. [Question]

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

"""print("Raw Shape:", df.shape)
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

print(sorted(df["Event Type"].dropna().str.split().str.join(" ").str.lower().unique()))"""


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
#Remove all ticket prices of less than 0.
#Reason: Analysis focuses on positive sales demand and revenue trends rather than refund behavior. 
df = df[df["tickets"] != 9999]
df = df[(df["tickets"] > 0) & (df["ticket_price"] > 0)]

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
        "Family  Show": "Family Show"
    })
)

print("-- 3. DERIVED COLUMNS ----------")
print()

# Reason: Compute total order revenue and calendar month/quarter for trend and segment analysis.
df["revenue"] = df["ticket_price"] * df["tickets"]
df["month"] = df["purchase_date"].dt.month
df["quarter"] = df["purchase_date"].dt.quarter
df["booking_window"] = pd.cut(
    df["days_before_event"],
    bins=[-float("inf"), 7, 30, 90, float("inf")],
    labels=["Last-Minute (0-7d)", "Short-Term (8-30d)", "Advance (31-90d)", "Early (90+d)"],
)


print("-- 4. DESCRIPTIVE SUMMARY ----------")
print()

print("Descriptive Stats (Clean):\n")
print(df[["tickets", "ticket_price", "revenue", "days_before_event"]].describe())

monthly_summary = (
    df.groupby("month")
    .agg(
        entries=("tickets", "size"),          # number of individual rows/entries
        tickets_sold=("tickets", "sum"),     # total individual tickets sold
        revenue=("revenue", "sum"),
    )
    .sort_index()
)
print("\nEntries and tickets sold by month:")
print(monthly_summary)

print("\nRevenue and tickets sold by event type:")
event_summary = (
    df.groupby("event_type")
    .agg(
        revenue=("revenue", "sum"),
        tickets_sold=("tickets", "sum"),
        orders=("tickets", "size"),
    )
    .sort_values(by="revenue", ascending=False)
)
print(event_summary)

print("\nRevenue and tickets by sales channel:")
print(
    df.groupby("sales_channel", dropna=False)[["revenue", "tickets"]]
    .sum()
    .sort_values(by="revenue", ascending=False)
)

df["estimated_event_date"] = df["purchase_date"] + pd.to_timedelta(
    df["days_before_event"], unit="D"
)

print("\nTickets and revenue by event_type:")
print(
    df.groupby("event_type")[["tickets", "revenue"]]
    .agg(["count", "sum", "mean"])
)

# Reason: Save a temporary cleaned CSV to inspect output and verify saved dtypes.
df.to_csv("data/clean_sales.csv", index=False)


