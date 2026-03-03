import pandas as pd
import numpy as np
import random

np.random.seed(42)

# -----------------------------------
# CONFIG
# -----------------------------------

countries = ["Singapore","China","India","Japan",
             "Indonesia","Thailand","Australia"]

flavor_families = ["Vanilla","Citrus","Tropical",
                   "Botanical","Dairy","Savory","Spicy"]

application_segments = [
    "Beverages","Dairy","Health Care",
    "Savoury","Snacks","Sweet Goods",
    "Tobacco","Various"
]

dates = pd.date_range("2021-01-01","2025-12-01",freq="MS")
n_flavors = 200

# -----------------------------------
# GROWTH RATES (Family driven)
# -----------------------------------

growth_rates = {
    "Botanical":0.12,"Tropical":0.10,"Citrus":0.06,
    "Vanilla":0.03,"Dairy":0.02,"Savory":0.04,"Spicy":0.05
}

country_multiplier = {
    "China":1.5,"India":1.3,"Singapore":0.6,
    "Japan":1.0,"Indonesia":1.2,"Thailand":0.9,"Australia":0.8
}

# -----------------------------------
# SEGMENT ECONOMICS
# -----------------------------------

segment_price = {
    "Beverages":5000,
    "Dairy":4800,
    "Health Care":7500,
    "Savoury":5200,
    "Snacks":5300,
    "Sweet Goods":5500,
    "Tobacco":6000,
    "Various":4500
}

segment_margin_factor = {
    "Beverages":0.70,
    "Dairy":0.68,
    "Health Care":0.55,
    "Savoury":0.72,
    "Snacks":0.71,
    "Sweet Goods":0.67,
    "Tobacco":0.73,
    "Various":0.75
}

# -----------------------------------
# FAMILY → SEGMENT DISTRIBUTION
# -----------------------------------

family_segment_weights = {
    "Citrus":{"Beverages":0.5,"Dairy":0.1,"Snacks":0.1,"Sweet Goods":0.15,"Health Care":0.05,"Various":0.1},
    "Vanilla":{"Beverages":0.2,"Dairy":0.25,"Snacks":0.15,"Sweet Goods":0.35,"Various":0.05},
    "Botanical":{"Beverages":0.4,"Health Care":0.2,"Snacks":0.1,"Sweet Goods":0.1,"Various":0.2},
    "Savory":{"Savoury":0.6,"Snacks":0.2,"Various":0.2},
    "Spicy":{"Savoury":0.5,"Snacks":0.3,"Various":0.2},
    "Tropical":{"Beverages":0.5,"Snacks":0.2,"Sweet Goods":0.2,"Various":0.1},
    "Dairy":{"Dairy":0.5,"Sweet Goods":0.3,"Snacks":0.1,"Various":0.1}
}

# -----------------------------------
# GENERATE DATA
# -----------------------------------

rows = []

for i in range(n_flavors):

    flavor_code = f"FLV_{i+1:03d}"
    family = random.choice(flavor_families)
    base_volume = np.random.randint(80,400)

    segment_weights = family_segment_weights[family]

    for country in countries:
        for date in dates:

            year_index = date.year - 2021
            seasonal = 1

            if date.month in [3,4,5,6]:
                seasonal = 1.2
            elif date.month in [10,11,12]:
                seasonal = 1.3
            elif date.month in [1,2]:
                seasonal = 0.9

            total_volume = base_volume * country_multiplier[country]
            total_volume *= (1 + growth_rates[family])**year_index
            total_volume *= seasonal
            total_volume *= np.random.normal(1,0.05)

            for segment, weight in segment_weights.items():

                volume = total_volume * weight

                price = segment_price[segment]
                revenue = volume * price

                margin_factor = segment_margin_factor[segment]
                cogs = revenue * margin_factor * np.random.uniform(0.95,1.05)

                samples = np.random.randint(20,120)
                wins = int(samples * np.random.uniform(0.25,0.6))

                rows.append([
                    date,country,flavor_code,family,segment,
                    volume,revenue,cogs,samples,wins
                ])

df = pd.DataFrame(rows,columns=[
    "Date","Country","Flavor_Code","Flavor_Family",
    "Application_Segment",
    "Volume_MT","Revenue_USD","COGS_USD",
    "Sample_Requests","Wins"
])

# -----------------------------------
# ANOMALIES
# -----------------------------------

# Volume anomalies (5%)
vol_idx = np.random.choice(df.index,int(0.05*len(df)),replace=False)
df.loc[vol_idx,"Volume_MT"] *= np.random.choice([0.6,1.6],size=len(vol_idx))

# Margin anomalies (3%)
margin_idx = np.random.choice(df.index,int(0.03*len(df)),replace=False)
df.loc[margin_idx,"COGS_USD"] *= 1.25

# Conversion anomalies (3%)
conv_idx = np.random.choice(df.index,int(0.03*len(df)),replace=False)
df.loc[conv_idx,"Wins"] = (df.loc[conv_idx,"Sample_Requests"]*0.1).astype(int)

# Derived metrics
df["Gross_Margin_%"] = (df["Revenue_USD"] - df["COGS_USD"]) / df["Revenue_USD"]
df["Win_Rate_%"] = df["Wins"] / df["Sample_Requests"]

df.to_csv("flavor_dataset_v2.csv",index=False)

print("Advanced CSV generated: flavor_dataset_v2.csv")