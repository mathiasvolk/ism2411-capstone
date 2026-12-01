"""
ISM2411 Capstone — Ticket Sales Dataset Analysis
Author: Mathias Volk
Date:   29/11/2026

Business Questions:
  1. How do average ticket prices compare across event types, 
  and do higher-priced event types generate more total revenue, or rely more on ticket volume?

  2. How does booking time before event vary across seat sections, 
  and do premium sections book further in advance than standard seating?
  
  3. Which events sell the highest ticket volume, and how is this distributed across individual order size?

  4. Which months in 2025 recorded the highest total tickets sold at the lowest average days before the event, 
  and is this in any way correlated with the basketball and hockey off-season?

AI Disclosure: 

Google Gemini AI Was used for minor debugging & syntax help, 
as well as grammar checks on the business questions & final written analysis.

"""

#Setup - Required Packages
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


print("-- 1. LOAD ----------")
print()

#Pre-Clean Data Report - Highlights issues that need to be adressed.

DATA_FILE = "data/capstone_ticket_sales.csv"  # Filename
df = pd.read_csv(DATA_FILE)
pd.set_option("display.float_format", "{:,.2f}".format)

print("Raw Shape:", df.shape)
print("\nFirst 5 Rows:\n", df.head())
print("\nInfo:",())
df.info()
print("\nMissing Values:", df.isnull().sum())
print("\nNumeric Summary:", df.describe())
print("\nExact duplicates:", df.duplicated().sum())
print(sorted(df["Event Type"].dropna().str.split().str.join(" ").str.lower().unique()))

for col in df.select_dtypes(include=["object", "str"]).columns:
    print(f"\nValue Counts for {col}:")
    print(df[col].value_counts(dropna=False))


print("-- 2. CLEAN ----------")
print()

#Standardize Column Names
#Reason: Fixes formatting, allows for proper processing. 
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

#Remove Duplicates
#Reason: Prevents data from being skewed. 
df = df.drop_duplicates()

#Convert Purchase Date into datetime64 format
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
#Reason: Analysis focuses on positive sales demand and revenue trends rather than refund behavior. Including refunds would convolute analysis.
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
df["revenue"] = df["ticket_price"] * df["tickets"].round(2)
df["month"] = df["purchase_date"].dt.month

print("Added Revenue and Month Columns to Cleaned CSV\n")

print("-- 4. DESCRIPTIVE SUMMARY ----------")
print()

print("Descriptive Stats (Clean):\n")
print(df[["tickets", "ticket_price", "revenue", "days_before_event"]].describe())

# Q1 & Q3 baseline: revenue, volume, average price, and average order size by event type
event_summary = (
    df.groupby("event_type", dropna=False)
    .agg(
        orders=("tickets", "size"),
        tickets_sold=("tickets", "sum"),
        avg_order_size=("tickets", "mean"),
        avg_ticket_price=("ticket_price", "mean"),
        revenue=("revenue", "sum"),
    )
    .sort_values(by="revenue", ascending=False)
)
print("\nSummary by event type:")
print(event_summary)

# Q2 baseline: booking lead time and ticket price by seat section
# Replace 'seat_section' with your exact column name if different
print("\nLead time and price by seat section:")
print(
    df.groupby("seat_section", dropna=False)
    .agg(
        orders=("tickets", "size"),
        avg_days_before_event=("days_before_event", "mean"),
        median_days_before_event=("days_before_event", "median"),
        avg_ticket_price=("ticket_price", "mean"),
    )
    .sort_values(by="avg_days_before_event", ascending=False)
)

# Q4 baseline: monthly orders, tickets sold, revenue, and average lead time
monthly_summary = (
    df.groupby("month")
    .agg(
        entries=("tickets", "size"),
        tickets_sold=("tickets", "sum"),
        revenue=("revenue", "sum"),
        avg_days_before_event=("days_before_event", "mean"),
    )
    .sort_index()
)
print("\nMonthly summary (volume, revenue, and lead time):")
print(monthly_summary)

# Reason: Save a temporary cleaned CSV to inspect output and verify saved dtypes.
df.to_csv("data/clean_sales_capstone.csv", index=False)


