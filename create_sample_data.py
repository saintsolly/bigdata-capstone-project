"""
Simple script to create sample African governance datasets for the capstone project.
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

# Set random seed for reproducibility
np.random.seed(42)

# Create data directories
data_dir = Path("data")
raw_dir = data_dir / "raw"
processed_dir = data_dir / "processed"
external_dir = data_dir / "external"

for directory in [raw_dir, processed_dir, external_dir]:
    directory.mkdir(parents=True, exist_ok=True)
    print(f"Created directory: {directory}")

# African countries with their codes and names
african_countries = {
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

years = list(range(2000, 2024))

print(f"Creating datasets for {len(african_countries)} countries over {len(years)} years...")

# 1. Create V-Dem Democracy Dataset
print("Creating V-Dem democracy dataset...")
vdem_data = []

for country_code, country_name in african_countries.items():
    for year in years:
        # Create realistic democracy scores with some variation
        base_democracy = np.random.uniform(0.2, 0.8)
        
        # Add some temporal consistency (countries don't change dramatically year to year)
        if year > 2000:
            prev_score = base_democracy
            base_democracy = prev_score + np.random.normal(0, 0.05)
            base_democracy = np.clip(base_democracy, 0, 1)
        
        vdem_data.append({
            'country_text_id': country_code.lower(),
            'country_name': country_name,
            'year': year,
            'v2x_polyarchy': base_democracy + np.random.normal(0, 0.02),  # Electoral democracy
            'v2x_libdem': base_democracy * 0.9 + np.random.normal(0, 0.02),  # Liberal democracy
            'v2x_partipdem': base_democracy * 0.85 + np.random.normal(0, 0.02),  # Participatory democracy
            'v2x_delibdem': base_democracy * 0.8 + np.random.normal(0, 0.02),  # Deliberative democracy
            'v2x_egaldem': base_democracy * 0.75 + np.random.normal(0, 0.02),  # Egalitarian democracy
            'v2x_civlib': base_democracy + np.random.normal(0, 0.03),  # Civil liberties
            'v2x_freexp': base_democracy + np.random.normal(0, 0.03),  # Freedom of expression
            'v2x_frassoc': base_democracy + np.random.normal(0, 0.03),  # Freedom of association
            'v2x_corr': 1 - base_democracy + np.random.normal(0, 0.03),  # Corruption (inverted)
            'v2x_rule': base_democracy + np.random.normal(0, 0.02),  # Rule of law
        })

# Clip all values to valid ranges
for record in vdem_data:
    for key in record:
        if key not in ['country_text_id', 'country_name', 'year']:
            record[key] = np.clip(record[key], 0, 1)

vdem_df = pd.DataFrame(vdem_data)
vdem_df.to_csv(raw_dir / "vdem_africa.csv", index=False)
print(f"V-Dem dataset saved: {len(vdem_df)} records")

# 2. Create World Bank Governance Indicators
print("Creating World Bank governance dataset...")
wb_data = []

governance_indicators = {
    'VA.EST': 'Voice_and_Accountability',
    'PV.EST': 'Political_Stability',
    'GE.EST': 'Government_Effectiveness',
    'RQ.EST': 'Regulatory_Quality',
    'RL.EST': 'Rule_of_Law',
    'CC.EST': 'Control_of_Corruption'
}

for country_code, country_name in african_countries.items():
    for year in years:
        for indicator_code, indicator_name in governance_indicators.items():
            # World Bank indicators typically range from -2.5 to 2.5
            value = np.random.normal(0, 0.8)
            value = np.clip(value, -2.5, 2.5)
            
            wb_data.append({
                'country_code': country_code,
                'country_name': country_name,
                'year': year,
                'indicator_code': indicator_code,
                'indicator_name': indicator_name,
                'value': value
            })

wb_df = pd.DataFrame(wb_data)
wb_df.to_csv(raw_dir / "world_bank_governance.csv", index=False)
print(f"World Bank dataset saved: {len(wb_df)} records")

# 3. Create Human Development Index Dataset
print("Creating HDI dataset...")
hdi_data = []

for country_code, country_name in african_countries.items():
    for year in years:
        # HDI typically ranges from 0.3 to 0.9 for African countries
        base_hdi = np.random.uniform(0.35, 0.75)
        
        hdi_data.append({
            'country_code': country_code,
            'country_name': country_name,
            'year': year,
            'hdi_value': base_hdi,
            'life_expectancy': np.random.uniform(50, 75),
            'education_index': np.random.uniform(0.3, 0.8),
            'gni_per_capita': np.random.uniform(800, 12000)
        })

hdi_df = pd.DataFrame(hdi_data)
hdi_df.to_csv(raw_dir / "hdi_africa.csv", index=False)
print(f"HDI dataset saved: {len(hdi_df)} records")

print("\n" + "="*50)
print("Sample data creation completed successfully!")
print(f"Files created in: {raw_dir}")
print("Files:")
for file in raw_dir.glob("*.csv"):
    print(f"  - {file.name}")
print("="*50)
