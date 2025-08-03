"""
Prepare data for Power BI Dashboard
This script creates optimized datasets for the African Governance Power BI dashboard.
"""

import pandas as pd
import numpy as np
from pathlib import Path

# Set up directories
data_dir = Path("data")
processed_dir = data_dir / "processed"
powerbi_dir = Path("powerbi")
powerbi_dir.mkdir(exist_ok=True)

print("Preparing data for Power BI dashboard...")

# Load the master dataset
df = pd.read_csv(processed_dir / 'african_governance_master.csv')

print(f"Loaded master dataset: {df.shape}")

# 1. Create main fact table for Power BI
print("\n1. Creating main fact table...")

# Select key columns for the fact table
fact_columns = [
    'country_code', 'country_name', 'year', 'region',
    'democracy_composite', 'governance_composite', 'hdi_value',
    'v2x_polyarchy', 'v2x_libdem', 'v2x_civlib', 'v2x_rule', 'v2x_corr',
    'Voice_and_Accountability', 'Political_Stability', 'Government_Effectiveness',
    'Regulatory_Quality', 'Rule_of_Law', 'Control_of_Corruption',
    'life_expectancy', 'education_index', 'gni_per_capita',
    'democracy_category', 'development_category'
]

# Create fact table
fact_table = df[fact_columns].copy()

# Add calculated fields for Power BI
fact_table['year_month'] = pd.to_datetime(fact_table['year'].astype(str) + '-01-01')
fact_table['democracy_score_normalized'] = (fact_table['democracy_composite'] * 100).round(1)
fact_table['governance_score_normalized'] = ((fact_table['governance_composite'] + 2.5) / 5 * 100).round(1)
fact_table['hdi_score_normalized'] = (fact_table['hdi_value'] * 100).round(1)

# Add performance indicators
fact_table['democracy_level'] = pd.cut(
    fact_table['democracy_composite'], 
    bins=[0, 0.3, 0.5, 0.7, 1.0], 
    labels=['Low', 'Moderate', 'High', 'Very High']
)

fact_table['governance_level'] = pd.cut(
    fact_table['governance_composite'], 
    bins=[-2.5, -1, 0, 1, 2.5], 
    labels=['Poor', 'Weak', 'Moderate', 'Strong']
)

fact_table['development_level'] = pd.cut(
    fact_table['hdi_value'], 
    bins=[0, 0.55, 0.7, 0.8, 1.0], 
    labels=['Low', 'Medium', 'High', 'Very High']
)

# Save fact table
fact_table.to_csv(powerbi_dir / 'governance_fact_table.csv', index=False)
print(f"Fact table saved: {fact_table.shape}")

# 2. Create dimension tables
print("\n2. Creating dimension tables...")

# Countries dimension
countries_dim = df[['country_code', 'country_name', 'region']].drop_duplicates().reset_index(drop=True)
countries_dim['country_id'] = range(1, len(countries_dim) + 1)

# Add additional country information
countries_dim['region_code'] = countries_dim['region'].map({
    'North Africa': 'NA',
    'West Africa': 'WA', 
    'Central Africa': 'CA',
    'East Africa': 'EA',
    'Southern Africa': 'SA'
})

countries_dim.to_csv(powerbi_dir / 'countries_dimension.csv', index=False)
print(f"Countries dimension: {countries_dim.shape}")

# Years dimension
years_dim = pd.DataFrame({
    'year': range(2000, 2024),
    'year_id': range(1, 25)
})
years_dim['decade'] = (years_dim['year'] // 10) * 10
years_dim['period'] = years_dim['year'].apply(lambda x: 
    '2000-2005' if x <= 2005 else
    '2006-2010' if x <= 2010 else
    '2011-2015' if x <= 2015 else
    '2016-2020' if x <= 2020 else
    '2021-2023'
)

years_dim.to_csv(powerbi_dir / 'years_dimension.csv', index=False)
print(f"Years dimension: {years_dim.shape}")

# Regions dimension
regions_dim = pd.DataFrame({
    'region': ['North Africa', 'West Africa', 'Central Africa', 'East Africa', 'Southern Africa'],
    'region_code': ['NA', 'WA', 'CA', 'EA', 'SA'],
    'region_id': range(1, 6)
})

# Add regional characteristics
regions_dim['description'] = [
    'Mediterranean and Saharan countries',
    'Atlantic coastal and Sahel countries', 
    'Equatorial and Congo Basin countries',
    'Indian Ocean and Great Lakes countries',
    'Southern cone countries'
]

regions_dim.to_csv(powerbi_dir / 'regions_dimension.csv', index=False)
print(f"Regions dimension: {regions_dim.shape}")

# 3. Create aggregated tables for performance
print("\n3. Creating aggregated performance tables...")

# Regional performance summary
regional_summary = df.groupby(['region', 'year']).agg({
    'democracy_composite': ['mean', 'std', 'count'],
    'governance_composite': ['mean', 'std', 'count'],
    'hdi_value': ['mean', 'std', 'count']
}).round(4)

# Flatten column names
regional_summary.columns = ['_'.join(col).strip() for col in regional_summary.columns]
regional_summary = regional_summary.reset_index()

regional_summary.to_csv(powerbi_dir / 'regional_performance.csv', index=False)
print(f"Regional performance: {regional_summary.shape}")

# Country rankings
latest_year = df['year'].max()
country_rankings = df[df['year'] == latest_year].copy()

# Add rankings
country_rankings['democracy_rank'] = country_rankings['democracy_composite'].rank(ascending=False)
country_rankings['governance_rank'] = country_rankings['governance_composite'].rank(ascending=False)
country_rankings['hdi_rank'] = country_rankings['hdi_value'].rank(ascending=False)

# Calculate percentiles
country_rankings['democracy_percentile'] = country_rankings['democracy_composite'].rank(pct=True) * 100
country_rankings['governance_percentile'] = country_rankings['governance_composite'].rank(pct=True) * 100
country_rankings['hdi_percentile'] = country_rankings['hdi_value'].rank(pct=True) * 100

ranking_columns = [
    'country_code', 'country_name', 'region',
    'democracy_composite', 'democracy_rank', 'democracy_percentile',
    'governance_composite', 'governance_rank', 'governance_percentile', 
    'hdi_value', 'hdi_rank', 'hdi_percentile'
]

country_rankings[ranking_columns].to_csv(powerbi_dir / 'country_rankings_2023.csv', index=False)
print(f"Country rankings: {country_rankings.shape}")

# 4. Create time series data
print("\n4. Creating time series data...")

# Calculate year-over-year changes
time_series = df.sort_values(['country_code', 'year']).copy()

for indicator in ['democracy_composite', 'governance_composite', 'hdi_value']:
    time_series[f'{indicator}_change'] = time_series.groupby('country_code')[indicator].pct_change() * 100
    time_series[f'{indicator}_trend'] = time_series.groupby('country_code')[indicator].apply(
        lambda x: 'Improving' if x.iloc[-1] > x.iloc[0] else 'Declining'
    )

time_series_columns = [
    'country_code', 'country_name', 'year', 'region',
    'democracy_composite', 'democracy_composite_change',
    'governance_composite', 'governance_composite_change',
    'hdi_value', 'hdi_value_change'
]

time_series[time_series_columns].to_csv(powerbi_dir / 'time_series_data.csv', index=False)
print(f"Time series data: {time_series.shape}")

# 5. Create correlation matrix for heatmap
print("\n5. Creating correlation data...")

correlation_vars = [
    'democracy_composite', 'governance_composite', 'hdi_value',
    'Voice_and_Accountability', 'Political_Stability', 'Government_Effectiveness',
    'Regulatory_Quality', 'Rule_of_Law', 'Control_of_Corruption',
    'life_expectancy', 'education_index', 'gni_per_capita'
]

corr_matrix = df[correlation_vars].corr()

# Convert correlation matrix to long format for Power BI
corr_long = []
for i, var1 in enumerate(corr_matrix.columns):
    for j, var2 in enumerate(corr_matrix.columns):
        corr_long.append({
            'variable_1': var1,
            'variable_2': var2,
            'correlation': corr_matrix.iloc[i, j],
            'abs_correlation': abs(corr_matrix.iloc[i, j])
        })

corr_df = pd.DataFrame(corr_long)
corr_df.to_csv(powerbi_dir / 'correlation_matrix.csv', index=False)
print(f"Correlation matrix: {corr_df.shape}")

# 6. Create summary statistics
print("\n6. Creating summary statistics...")

summary_stats = df[correlation_vars].describe().T
summary_stats['variable'] = summary_stats.index
summary_stats = summary_stats.reset_index(drop=True)

summary_stats.to_csv(powerbi_dir / 'summary_statistics.csv', index=False)
print(f"Summary statistics: {summary_stats.shape}")

# 7. Create data dictionary for Power BI
print("\n7. Creating data dictionary...")

data_dictionary = {
    'Column': [
        'country_code', 'country_name', 'year', 'region',
        'democracy_composite', 'governance_composite', 'hdi_value',
        'democracy_category', 'development_category',
        'v2x_polyarchy', 'v2x_libdem', 'v2x_civlib', 'v2x_rule',
        'Voice_and_Accountability', 'Political_Stability', 'Government_Effectiveness',
        'Regulatory_Quality', 'Rule_of_Law', 'Control_of_Corruption',
        'life_expectancy', 'education_index', 'gni_per_capita'
    ],
    'Description': [
        'ISO 3-letter country code',
        'Country name',
        'Year of observation (2000-2023)',
        'African region classification',
        'Composite democracy score (0-1, higher = more democratic)',
        'Composite governance score (-2.5 to 2.5, higher = better governance)',
        'Human Development Index (0-1, higher = better development)',
        'Democracy level category (Autocracy, Low, Moderate, High Democracy)',
        'Development level category (Low, Medium, High, Very High Development)',
        'Electoral democracy index (V-Dem)',
        'Liberal democracy index (V-Dem)',
        'Civil liberties index (V-Dem)',
        'Rule of law index (V-Dem)',
        'Voice and accountability (World Bank)',
        'Political stability and absence of violence (World Bank)',
        'Government effectiveness (World Bank)',
        'Regulatory quality (World Bank)',
        'Rule of law (World Bank)',
        'Control of corruption (World Bank)',
        'Life expectancy at birth (years)',
        'Education index (0-1)',
        'Gross national income per capita (USD)'
    ],
    'Source': [
        'ISO', 'Various', 'Time dimension', 'Custom classification',
        'V-Dem composite', 'World Bank composite', 'UNDP',
        'Derived from democracy_composite', 'Derived from hdi_value',
        'V-Dem', 'V-Dem', 'V-Dem', 'V-Dem',
        'World Bank WGI', 'World Bank WGI', 'World Bank WGI',
        'World Bank WGI', 'World Bank WGI', 'World Bank WGI',
        'UNDP HDR', 'UNDP HDR', 'World Bank'
    ]
}

dict_df = pd.DataFrame(data_dictionary)
dict_df.to_csv(powerbi_dir / 'powerbi_data_dictionary.csv', index=False)
print(f"Data dictionary: {dict_df.shape}")

print(f"\n" + "="*50)
print("Power BI data preparation completed!")
print(f"Files created in: {powerbi_dir}")
print("\nFiles created:")
for file in powerbi_dir.glob("*.csv"):
    print(f"  - {file.name}")
print("="*50)
