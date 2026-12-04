
import pandas as pd
import glob
import os
import matplotlib.pyplot as plt

# Create output folders
os.makedirs("charts", exist_ok=True)
os.makedirs("reports", exist_ok=True)

# Load datasets
files = glob.glob("data/sales_part*.csv")

dataframes = [pd.read_csv(file) for file in files]
sales = pd.concat(dataframes, ignore_index=True)

# Clean data
sales["Quantity Ordered"] = pd.to_numeric(
    sales["Quantity Ordered"], errors="coerce"
)

sales["Price Each"] = pd.to_numeric(
    sales["Price Each"], errors="coerce"
)

sales["Order Date"] = pd.to_datetime(
    sales["Order Date"],
    format="%m/%d/%y %H:%M",
    errors="coerce"
)

sales = sales.dropna()

sales = sales[
    (sales["Quantity Ordered"] > 0) &
    (sales["Price Each"] >= 0)
]

sales = sales.drop_duplicates(subset=["Order ID"])

# Create new columns
sales["Revenue"] = (
    sales["Quantity Ordered"] * sales["Price Each"]
)

sales["Month"] = sales["Order Date"].dt.month
sales["Month Name"] = sales["Order Date"].dt.strftime("%B")

sales["City"] = (
    sales["Purchase Address"].str.split(",").str[1].str.strip()
)

# Sales calculations
total_revenue = sales["Revenue"].sum()
total_orders = sales["Order ID"].nunique()
total_quantity = sales["Quantity Ordered"].sum()

monthly_sales = (
    sales.groupby(["Month", "Month Name"])["Revenue"]
    .sum().reset_index().sort_values("Month")
)

product_sales = (
    sales.groupby("Product")["Revenue"]
    .sum().reset_index().sort_values("Revenue", ascending=False)
)

city_sales = (
    sales.groupby("City")["Revenue"]
    .sum().reset_index().sort_values("Revenue", ascending=False)
)

# Save cleaned reports
sales.to_csv("reports/cleaned_sales_data.csv", index=False)
monthly_sales.to_csv("reports/monthly_sales.csv", index=False)
product_sales.to_csv("reports/product_sales.csv", index=False)
city_sales.to_csv("reports/city_sales.csv", index=False)

# Monthly sales chart
plt.figure(figsize=(10, 5))
plt.bar(monthly_sales["Month Name"], monthly_sales["Revenue"])
plt.title("Monthly Sales Analysis")
plt.xlabel("Month")
plt.ylabel("Revenue (Rs.)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/monthly_sales.png")
plt.close()

# Product sales chart
plt.figure(figsize=(10, 5))
plt.bar(product_sales["Product"], product_sales["Revenue"])
plt.title("Product Sales Analysis")
plt.xlabel("Product")
plt.ylabel("Revenue (Rs.)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/product_sales.png")
plt.close()

# City sales chart
plt.figure(figsize=(10, 5))
plt.bar(city_sales["City"], city_sales["Revenue"])
plt.title("City Sales Analysis")
plt.xlabel("City")
plt.ylabel("Revenue (Rs.)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/city_sales.png")
plt.close()

# Display results
print("SALES DATA ANALYSIS COMPLETED")
print("-----------------------------")
print(f"Total Revenue: Rs. {total_revenue:,.2f}")
print(f"Total Orders: {total_orders}")
print(f"Total Products Sold: {int(total_quantity)}")
print(f"Best Month: {monthly_sales.loc[monthly_sales['Revenue'].idxmax(), 'Month Name']}")
print(f"Best Product: {product_sales.iloc[0]['Product']}")
print(f"Top City: {city_sales.iloc[0]['City']}")
