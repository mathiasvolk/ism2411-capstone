"""
ISM2411 Capstone: Ticket Sales Dataset Analysis
Author: Mathias Volk
Date:   12/02/2026

Business Questions:
  1. What is the average revenue per ticket compare across event types, 
  and how does revenue share and ticket volume share shape each category's performance?

  2. How does booking time before event vary across seat sections, 
  and do premium sections book further in advance than standard seating?
  
  3. Which months in 2025 recorded the highest average time of booking before the event,
  and is this in any way correlated with sporting event off seasons?

  4. Is there a difference between average ticket price across sales channels, and if so, is there a reason for it? 

AI Disclosure: 

Google Gemini AI Was used for minor debugging & syntax help, 
as well as grammar checks on the business questions & final written analysis.
I used Gemini specifically to help me with the plots, as I did not know how to have 
2 bars on one axis. 

"""

#Setup - Required Packages
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

print("-- 1. LOAD ----------")
print()

#Pre-Clean Data Report

DATA_FILE = "data/capstone_ticket_sales.csv"  # Filename
df = pd.read_csv(DATA_FILE)
pd.set_option("display.float_format", "{:,.2f}".format)

print("Raw Shape:", df.shape)
print("\nFirst 5 Rows:\n", df.head())
print("\nInfo:")
df.info()
print("\nMissing Values:", df.isnull().sum())
print("\nNumeric Summary:", df.describe())
print("\nExact duplicates:", df.duplicated().sum())
print(sorted(df["Event Type"].dropna().str.split().str.join(" ").str.lower().unique()))

for col in df.select_dtypes(include=["object", "str"]).columns:
    print(f"\nValue Counts for {col}:")
    print(df[col].value_counts(dropna=False))

'''
DATA QUALITY OBSERVATIONS

Column Names need to be Standardized
Duplicates need to be removed
Purchase date needs to be converted into a datetime64 format & cleaned into a uniform format
Ticket sales with placeholder values (9,999) and impossible valued (0) need to be omitted
Ticket price formatting needs to be corrected
Event typing typos need to be corrected
'''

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
df["revenue"] = (df["ticket_price"] * df["tickets"]).round(2)
df["month"] = df["purchase_date"].dt.month

print("Added Revenue and Month Columns to Cleaned CSV\n")

print("-- 4. DESCRIPTIVE SUMMARY ----------")
print()

print("Descriptive Stats (Clean):\n")
print(df[["tickets", "ticket_price", "revenue", "days_before_event"]].describe())

# Q1 baseline: revenue, volume, and average price by event type
event_summary = (
    df.groupby("event_type", dropna=False)
    .agg(
        orders=("tickets", "size"),
        tickets_sold=("tickets", "sum"),
        avg_ticket_price=("ticket_price", "mean"),
        revenue=("revenue", "sum"),
    )
    .sort_values(by="revenue", ascending=False)
)
print("\nSummary by event type:")
print(event_summary)

# Q2 baseline: booking lead time and ticket price by seat section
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

# Q3 baseline: monthly orders, tickets sold, revenue, and lead time
monthly_summary = (
    df.groupby("month", dropna=False)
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

# Q4 baseline: ticket price and volume by sales channel
print("\nTicket price and volume by sales channel:")
print(
    df.groupby("sales_channel", dropna=False)
    .agg(
        orders=("ticket_price", "size"),
        tickets_sold=("tickets", "sum"),
        avg_ticket_price=("ticket_price", "mean"),
        median_ticket_price=("ticket_price", "median"),
    )
    .sort_values(by="avg_ticket_price", ascending=False)
)

print("\n--- 5. BUSINESS QUESTION 1 ----------")
print()

print(
    "What is the average revenue per ticket compare across event types, "
    "and how does revenue share and ticket volume share shape each category's performance? \n"
    )

#Data Analysis:
#Create a summary leading to the calculation of the revenue per ticket per event type.

q1_summary = (
    df.groupby("event_type", dropna=False)
    .agg(
        orders=("tickets", "size"),
        tickets_sold=("tickets", "sum"),
        avg_ticket_price=("ticket_price", "mean"),
        median_ticket_price=("ticket_price", "median"),
        total_revenue=("revenue", "sum"),
    )
    .sort_values(by="avg_ticket_price", ascending=False)
)

total_rev_all = q1_summary["total_revenue"].sum()
total_tickets_all = q1_summary["tickets_sold"].sum()

#Add derived columns to the summary that explain the revenue and volume share for Q1.
#Revenue & Volume share are great points of comparison for the second half of Q1. 

q1_summary["revenue_share_pct"] = (q1_summary["total_revenue"] / total_rev_all * 100).round(2)
q1_summary["volume_share_pct"] = (q1_summary["tickets_sold"] / total_tickets_all * 100).round(2)
q1_summary["revenue_per_ticket"] = (q1_summary["total_revenue"] / q1_summary["tickets_sold"]).round(2)

print("Data Analysis for Q1")
print(q1_summary)

#Chart Plot: Revenue Share % v. Volume Share %

q1_plot = q1_summary[["volume_share_pct", "revenue_share_pct"]].sort_values("revenue_share_pct")
y = range(len(q1_plot))
h = 0.35

fig, ax = plt.subplots(figsize=(8, 4))
volshare_q1 = ax.barh([i - h / 2 for i in y], q1_plot["volume_share_pct"], h, label="Volume Share (%)", color = "#C41E3A")
revshare_q1 = ax.barh([i + h / 2 for i in y], q1_plot["revenue_share_pct"], h, label="Revenue Share (%)", color = "#64B7F6")

ax.bar_label(volshare_q1, fmt="%.2f%%", padding=3, fontsize=8)
ax.bar_label(revshare_q1, fmt="%.2f%%", padding=3, fontsize=8)
ax.set_xlim(0, ax.get_xlim()[1] * 1.12)

ax.set_yticks(y, q1_plot.index)
ax.set_xlabel("Share (%)")
ax.set_title("Revenue Share vs. Volume Share")
ax.legend()

plt.tight_layout()
os.makedirs("charts", exist_ok=True)
plt.savefig("charts/q1_revenue_vs_volume_share.png", dpi=150, bbox_inches="tight")
plt.close()

'''
INTERPRETATION:

Concerts drove 48.34% of revenue share vs. 36.46% of volume share ($111.20 per ticket),
out-earning volume share by 11.88%. Family Shows had the lowest
revenue per ticket ($41.30), with 6.54% revenue share against 13.27% volume share
(roughly half its volume weight).

'''

print("\n--- 6. BUSINESS QUESTION 2 ----------")
print()

print(
    "How does booking time before event vary across seat sections, "
    "and do premium sections book further in advance than standard seating? \n"
    "NOTE: DBE = Days Before Event"
    )

#Data Analysis:
#Calculate average & median days before event.

q2_summary = (
    df.groupby("seat_section", dropna=False)
    .agg(
        orders=("days_before_event", "size"),
        tickets_sold=("tickets", "sum"),
        avg_dbe=("days_before_event", "mean"),
        median_dbe=("days_before_event", "median"),
        median_ticket_price=("ticket_price", "median"),
    )
    .sort_values("tickets_sold", ascending=False)
)

cols_q2_outliers = [c for c in ["seat_section", "days_before_event"] if c in df.columns]

q2_outliers = (
    df.sort_values("days_before_event", ascending=False)
    .drop_duplicates("seat_section", keep="first")
    .sort_values("days_before_event", ascending=False)[cols_q2_outliers]
)

print("Data Analysis for Q2")
print(q2_summary)
print("\nLargest Outlier Per Seat Section")
print(q2_outliers.to_string(index=False))

#Chart Plot: Seat Section vs. DBE

q2_plot = q2_summary.sort_values("median_dbe", ascending=False)
x = range(len(q2_plot))
w = 0.35

fig, ax = plt.subplots(figsize=(8, 4))
meand_q2 = ax.bar([i + w / 2 for i in x], q2_plot["avg_dbe"], w, label="Mean (Avg) Days", color = "#C41E3A")
mediand_q2 = ax.bar([i - w / 2 for i in x], q2_plot["median_dbe"], w, label="Median Days", color = "#64B7F6")

ax.bar_label(meand_q2, fmt="%.2f%%", padding=3, fontsize=8)
ax.bar_label(mediand_q2, fmt="%.2f%%", padding=3, fontsize=8)
ax.set_ylim(0, ax.get_ylim()[1] * 1.12)

ax.set_xticks(x, q2_plot.index)
ax.set_xlabel("Seat Section")
ax.set_ylabel("Days Before Event")
ax.set_title("Booking Time in advance by Seat Section")
ax.legend()

plt.tight_layout()
plt.savefig("charts/q2_time_in_advance_by_section.png", dpi=150, bbox_inches="tight")
plt.close()

'''
INTERPRETATION:

Suites had the lowest median time before event at 7.00 days before the event, followed by
Club at 8.50 days, while remaining sections sat at a 9.00-day median, indicating
bookings for premium seats occurred on a slightly shorter timeline than standard sections.

'''


print("\n--- 7. BUSINESS QUESTION 3 ----------")
print()

print(
    "Which months in 2025 recorded the highest average time of booking before the event, "
    "and is this in any way correlated with sporting event off seasons? \n"
)

#Data Analysis:
#Display comparison of Month vs DBE

q3_summary = (
    df.groupby("month", dropna=False)
    .agg(
        orders=("tickets", "size"),
        tickets_sold=("tickets", "sum"),
        revenue=("revenue", "sum"),
        avg_dbe=("days_before_event", "mean"),
        median_dbe=("days_before_event", "median"),
    )
    .sort_values("month", ascending=True)
)

print("Monthly Ticket Volume and Booking Time in Advance (2025):")
print(q3_summary)

#Chart Plot: Month vs. Mean & Median DBE

q3_plot = q3_summary[q3_summary.index.notna()].sort_index()
months = list(range(len(q3_plot)))
month_labels = [int(m) for m in q3_plot.index]

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(months, q3_plot["avg_dbe"], marker="o", label="Mean (Avg) DBE", color = "#C41E3A")
ax.plot(months, q3_plot["median_dbe"], marker="o", label="Median DBE", color = "#64B7F6")


ax.set_xticks(months, month_labels)
ax.set_xlabel("Month")
ax.set_ylabel("Days Before Event")
ax.set_title("Booking Time in Advance by Month")
ax.legend()

plt.tight_layout()
plt.savefig("charts/q3_time_in_advance_by_month.png", dpi=150, bbox_inches="tight")
plt.close()

'''
INTERPRETATION:

June had the highest median lead time at 11.00 days (mean 17.65), followed by
March at 10.50 days (mean 17.20), while January, April, May, August, and December
tied at 8.00 median days. The 3.00 day (about 37%) gap from 8.00 to 11.00 days
aligns partly with sporting event (30% of ticket share) playoff/off-season windows alongside 
shifts across the 70% remaining ticket share.

'''

print("\n--- 8. BUSINESS QUESTION 4 ----------")
print()

print(
    "Is there a difference between average ticket price across sales channels, "
    "and if so, is there a reason for it? \n"
)

q4_summary = (
    df.groupby("sales_channel", dropna=False)
    .agg(
        orders=("ticket_price", "size"),
        tickets_sold=("tickets", "sum"),
        avg_ticket_price=("ticket_price", "mean"),
        median_ticket_price=("ticket_price", "median"),
        total_revenue=("revenue", "sum"),
    )
    .sort_values("avg_ticket_price", ascending=False)
)

print("Average and Median Ticket Price by Sales Channel:")
print(q4_summary)

q4_plot = q4_summary.sort_values("avg_ticket_price", ascending=False)
x = range(len(q4_plot))
w = 0.35

fig, ax = plt.subplots(figsize=(8, 4))
meanp_q4 = ax.bar([i - w / 2 for i in x], q4_plot["avg_ticket_price"], w, label="Mean Price ($)", color = "#C41E3A")
medianp_q4 = ax.bar([i + w / 2 for i in x], q4_plot["median_ticket_price"], w, label="Median Price ($)", color = "#64B7F6")

ax.bar_label(meanp_q4, fmt="%.2f%%", padding=3, fontsize=8)
ax.bar_label(medianp_q4, fmt="%.2f%%", padding=3, fontsize=8)
ax.set_ylim(0, ax.get_ylim()[1] * 1.12)

ax.set_xticks(x, q4_plot.index.astype(str))
ax.set_xlabel("Sales Channel")
ax.set_ylabel("Ticket Price ($)")
ax.set_title("Average vs. Median Ticket Price by Sales Channel")
ax.legend()

plt.tight_layout()
plt.savefig("charts/q4_price_by_sales_channel.png", dpi=150, bbox_inches="tight")
plt.close()

'''
INTERPRETATION:

Resellers had the highest ticket prices ($116.11 mean, $90.72 median), followed by
uncategorized (NaN) sales ($97.37 mean, $79.77 median), while Box Office ($85.94
mean, $68.26 median) and Website ($87.83 mean, $68.26 median) were lowest. The
Reseller median sits about 32.9% above the $68.26 and $68.44 Box Office/Website median,
reflecting resale markups and possible unmapped/secondary activity in NaN rows.

'''

print("\n--- 9. SAVE CLEAN DATA ----------")

df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")

