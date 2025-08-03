"""
African Governance Data Processing Script
"""

import pandas as pd
import numpy as np
from pathlib import Path

# Set up directories
data_dir = Path("data")
raw_dir = data_dir / "raw"
processed_dir = data_dir / "processed"

# Ensure processed directory exists
processed_dir.mkdir(exist_ok=True)

print("Loading and processing African governance data...")

# Load datasets
vdem_df = pd.read_csv(raw_dir / 'vdem_africa.csv')
wb_df = pd.read_csv(raw_dir / 'world_bank_governance.csv')
hdi_df = pd.read_csv(raw_dir / 'hdi_africa.csv')

print(f"Loaded datasets:")
print(f"  V-Dem: {vdem_df.shape}")
print(f"  World Bank: {wb_df.shape}")
print(f"  HDI: {hdi_df.shape}")

# Country and region mapping
country_mapping = {
    'DZA': 'Algeria', 'AGO': 'Angola', 'BEN': 'Benin', 'BWA': 'Botswana',
    'BFA': 'Burkina Faso', 'BDI': 'Burundi', 'CMR': 'Cameroon', 'CPV': 'Cape Verde',
    'CAF': 'Central African Republic', 'TCD': 'Chad', 'COM': 'Comoros', 'COG': 'Congo',
    'COD': 'Democratic Republic of Congo', 'CIV': 'Ivory Coast', 'DJI': 'Djibouti',
    'EGY': 'Egypt', 'GNQ': 'Equatorial Guinea', 'ERI': 'Eritrea', 'ETH': 'Ethiopia',
    'GAB': 'Gabon', 'GMB': 'Gambia', 'GHA': 'Ghana', 'GIN': 'Guinea',
    'GNB': 'Guinea-Bissau', 'KEN': 'Kenya', 'LSO': 'Lesotho', 'LBR': 'Liberia',
    'LBY': 'Libya', 'MDG': 'Madagascar', 'MWI': 'Malawi', 'MLI': 'Mali',
    'MRT': 'Mauritania', 'MUS': 'Mauritius', 'MAR': 'Morocco', 'MOZ': 'Mozambique',
    'NAM': 'Namibia', 'NER': 'Niger', 'NGA': 'Nigeria', 'RWA': 'Rwanda',
    'STP': 'Sao Tome and Principe', 'SEN': 'Senegal', 'SYC': 'Seychelles',
    'SLE': 'Sierra Leone', 'SOM': 'Somalia', 'ZAF': 'South Africa',
    'SSD': 'South Sudan', 'SDN': 'Sudan', 'SWZ': 'Eswatini', 'TZA': 'Tanzania',
    'TGO': 'Togo', 'TUN': 'Tunisia', 'UGA': 'Uganda', 'ZMB': 'Zambia', 'ZWE': 'Zimbabwe'
}

region_mapping = {
    'North Africa': ['DZA', 'EGY', 'LBY', 'MAR', 'SDN', 'TUN'],
    'West Africa': ['BEN', 'BFA', 'CPV', 'CIV', 'GMB', 'GHA', 'GIN', 'GNB', 'LBR', 'MLI', 'MRT', 'NER', 'NGA', 'SEN', 'SLE', 'TGO'],
    'Central Africa': ['AGO', 'CMR', 'CAF', 'TCD', 'COG', 'COD', 'GNQ', 'GAB', 'STP'],
    'East Africa': ['BDI', 'COM', 'DJI', 'ERI', 'ETH', 'KEN', 'MDG', 'MWI', 'MUS', 'MOZ', 'RWA', 'SYC', 'SOM', 'SSD', 'TZA', 'UGA', 'ZMB', 'ZWE'],
    'Southern Africa': ['BWA', 'LSO', 'NAM', 'ZAF', 'SWZ']
}

def get_region(country_code):
    for region, countries in region_mapping.items():
        if country_code in countries:
            return region
    return 'Other'

# Process V-Dem data
print("\nProcessing V-Dem data...")
vdem_df['country_code'] = vdem_df['country_text_id'].str.upper()
vdem_df['region'] = vdem_df['country_code'].apply(get_region)

# Clip democracy indicators to valid range
democracy_cols = ['v2x_polyarchy', 'v2x_libdem', 'v2x_partipdem', 'v2x_delibdem', 
                  'v2x_egaldem', 'v2x_civlib', 'v2x_freexp', 'v2x_frassoc', 'v2x_rule']
for col in democracy_cols:
    vdem_df[col] = vdem_df[col].clip(0, 1)

vdem_df['v2x_corr'] = vdem_df['v2x_corr'].clip(0, 1)

# Process World Bank data
print("Processing World Bank data...")
wb_df['region'] = wb_df['country_code'].apply(get_region)

# Pivot World Bank data
wb_pivot = wb_df.pivot_table(
    index=['country_code', 'country_name', 'year', 'region'],
    columns='indicator_name',
    values='value',
    aggfunc='mean'
).reset_index()
wb_pivot.columns.name = None

# Process HDI data
print("Processing HDI data...")
hdi_df['region'] = hdi_df['country_code'].apply(get_region)
hdi_df['hdi_value'] = hdi_df['hdi_value'].clip(0, 1)
hdi_df['education_index'] = hdi_df['education_index'].clip(0, 1)
hdi_df['life_expectancy'] = hdi_df['life_expectancy'].clip(30, 90)
hdi_df['gni_per_capita'] = hdi_df['gni_per_capita'].clip(100, 50000)

# Create master dataset
print("Creating master dataset...")
master_df = vdem_df.copy()

# Merge with World Bank data
master_df = master_df.merge(
    wb_pivot,
    on=['country_code', 'year'],
    how='left',
    suffixes=('', '_wb')
)

# Merge with HDI data
hdi_subset = hdi_df[['country_code', 'year', 'hdi_value', 'life_expectancy', 'education_index', 'gni_per_capita']]
master_df = master_df.merge(
    hdi_subset,
    on=['country_code', 'year'],
    how='left'
)

# Feature engineering
print("Creating composite indicators...")

# Democracy composite score
democracy_indicators = ['v2x_polyarchy', 'v2x_libdem', 'v2x_civlib', 'v2x_rule']
master_df['democracy_composite'] = master_df[democracy_indicators].mean(axis=1)

# Governance composite score
governance_indicators = ['Voice_and_Accountability', 'Political_Stability', 'Government_Effectiveness', 
                        'Regulatory_Quality', 'Rule_of_Law', 'Control_of_Corruption']
master_df['governance_composite'] = master_df[governance_indicators].mean(axis=1)

# Democracy categories
def categorize_democracy(score):
    if pd.isna(score):
        return 'Unknown'
    elif score >= 0.7:
        return 'High Democracy'
    elif score >= 0.5:
        return 'Moderate Democracy'
    elif score >= 0.3:
        return 'Low Democracy'
    else:
        return 'Autocracy'

master_df['democracy_category'] = master_df['democracy_composite'].apply(categorize_democracy)

# Development categories
def categorize_development(hdi):
    if pd.isna(hdi):
        return 'Unknown'
    elif hdi >= 0.8:
        return 'Very High Development'
    elif hdi >= 0.7:
        return 'High Development'
    elif hdi >= 0.55:
        return 'Medium Development'
    else:
        return 'Low Development'

master_df['development_category'] = master_df['hdi_value'].apply(categorize_development)

# Save processed data
print("Saving processed datasets...")

# Save master dataset
master_df.to_csv(processed_dir / 'african_governance_master.csv', index=False)

# Save individual processed datasets
vdem_df.to_csv(processed_dir / 'vdem_processed.csv', index=False)
wb_pivot.to_csv(processed_dir / 'worldbank_processed.csv', index=False)
hdi_df.to_csv(processed_dir / 'hdi_processed.csv', index=False)

# Create data dictionary
data_dict = {
    'country_code': 'ISO 3-letter country code',
    'country_name': 'Country name',
    'year': 'Year of observation',
    'region': 'African region classification',
    'democracy_composite': 'Composite democracy score (0-1, higher = more democratic)',
    'governance_composite': 'Composite governance score (-2.5 to 2.5, higher = better governance)',
    'hdi_value': 'Human Development Index (0-1, higher = better development)',
    'democracy_category': 'Democracy level category',
    'development_category': 'Development level category'
}

dict_df = pd.DataFrame(list(data_dict.items()), columns=['Variable', 'Description'])
dict_df.to_csv(processed_dir / 'data_dictionary.csv', index=False)

print(f"\nProcessing completed!")
print(f"Master dataset shape: {master_df.shape}")
print(f"Files saved in: {processed_dir}")
print(f"Democracy categories: {master_df['democracy_category'].value_counts().to_dict()}")
print(f"Development categories: {master_df['development_category'].value_counts().to_dict()}")

# Summary statistics
print(f"\nSummary statistics:")
key_cols = ['democracy_composite', 'governance_composite', 'hdi_value']
print(master_df[key_cols].describe())
