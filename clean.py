#1. Dropping feels the most ambiguous, because I'd want to know why the data is missing or wrong, and whether those rows matter to the business, before throwing them away.

#2. My comments explain why I made each choice (like keeping returns because they're real money), and I revised the ones that only said what the code did.

#3. The most surprising thing was how many values looked fine but were stored as text or placeholders (like 9,999 or "TBD"), which only showed up after running describe().


import pandas as pd

df = pd.read_csv('data/messy_sales.csv')

# Exercise 1: Inspect
df.info()
print(df.isnull().sum())

"""
Data quality issues I observed:
1. Some columns have missing values (see the isnull().sum() output above).
2. Some numeric columns, like unit_price and quantity_sold, were read as text (dtype object) but should be numbers.
3. The column names are inconsistent (capital letters or spaces), so they need to be standardized.
"""

# Exercise 2: Standardize column names
df.columns = df.columns.str.lower().str.replace(' ', '_')
print(df.columns.tolist())

# Exercise 3: Handle missing values
print(df.shape)

# Numeric columns were read as text, so convert them to numbers first.
# Anything that isn't a number (like "N/A") becomes a missing value.
for col in ['unit_price', 'quantity_sold']:
    df[col] = pd.to_numeric(
        df[col].astype(str).str.replace('[$,]', '', regex=True),
        errors='coerce'
    )

# Fill missing numeric values with the column mean so we keep those rows
# without changing the average much.
df['unit_price'] = df['unit_price'].fillna(df['unit_price'].mean())
df['quantity_sold'] = df['quantity_sold'].fillna(df['quantity_sold'].mean())

# Drop rows missing an essential identifier, since a sale with no order id
# or date can't be tracked or analyzed.
df = df.dropna(subset=['order_id', 'order_date'])

print(df.shape)
print(df.isnull().sum())

# Exercise 4: Fix types
# Dates typed in a different format than the first row, plus junk like "TBD",
# become NaT because errors="coerce" turns anything unreadable into a missing value.
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
print(df['order_date'].isnull().sum())

# Strip the $ and the thousands comma so "$1,299.00" becomes 1299.0
# and a return like "-$45.00" becomes -45.0
df['unit_price'] = df['unit_price'].astype(str).str.replace('[$,]', '', regex=True).astype(float)
df['quantity_sold'] = df['quantity_sold'].astype(int)
df['revenue'] = (df['unit_price'] * df['quantity_sold']).round(2)
print(df.dtypes)

# Exercise 5: Check duplicates
print(df.duplicated().sum())
df = df.drop_duplicates()
print(df.shape)

# Exercise 6: Describe
print(df.describe())

# Suspicious statistics (check these against YOUR describe() output):
# 1. Negative revenue: these are returns, real money that went back to customers,
#    so I am keeping them.
# 2. quantity_sold has a max of 9999: that is a placeholder someone typed, not a real
#    order, so I am dropping those rows.
df = df[df['quantity_sold'] != 9999]
print(df.shape)

# Exercise 7: Save
# Export the cleaned data without the index column so it loads cleanly in Lab 15.
df.to_csv('data/clean_sales.csv', index=False)

# Reload it to check the types. order_date comes back as text because a CSV has no date type.
check = pd.read_csv('data/clean_sales.csv')
check.info()

# Reload again, telling pandas which column holds dates. Use this same line in Lab 15.
check = pd.read_csv('data/clean_sales.csv', parse_dates=['order_date'])
check.info()