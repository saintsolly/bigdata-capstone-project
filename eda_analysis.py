#!/usr/bin/env python
# coding: utf-8

# # African Governance Exploratory Data Analysis
# 
# This notebook conducts comprehensive exploratory data analysis on African governance, democracy, and development indicators.
# 
# ## Objectives:
# 1. Understand data distributions and patterns
# 2. Analyze relationships between democracy, governance, and development
# 3. Identify regional variations and trends over time
# 4. Discover insights for policy recommendations
# 5. Prepare data understanding for machine learning models

# In[ ]:


# Import required libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Set up plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)

# Set up data directories
data_dir = Path('data')
processed_dir = data_dir / 'processed'

print("EDA setup complete!")


# ## 1. Load and Overview Data

# In[ ]:


# Load the master dataset
df = pd.read_csv(processed_dir / 'african_governance_master.csv')

print(f"Dataset shape: {df.shape}")
print(f"Time period: {df['year'].min()} - {df['year'].max()}")
print(f"Number of countries: {df['country_name'].nunique()}")
print(f"Regions: {df['region'].unique()}")

# Display basic info
print("\nDataset Info:")
print(df.info())

# Display first few rows
print("\nFirst 5 rows:")
df.head()


# ## 2. Descriptive Statistics

# In[ ]:


# Key indicators for analysis
key_indicators = [
    'democracy_composite', 'governance_composite', 'hdi_value',
    'v2x_polyarchy', 'v2x_libdem', 'v2x_civlib', 'v2x_rule', 'v2x_corr',
    'life_expectancy', 'education_index', 'gni_per_capita'
]

# Descriptive statistics
print("Descriptive Statistics for Key Indicators:")
desc_stats = df[key_indicators].describe()
print(desc_stats)

# Missing values analysis
print("\nMissing Values:")
missing_data = df[key_indicators].isnull().sum()
missing_pct = (missing_data / len(df)) * 100
missing_df = pd.DataFrame({
    'Missing Count': missing_data,
    'Missing Percentage': missing_pct
})
print(missing_df[missing_df['Missing Count'] > 0])


# ## 3. Distribution Analysis

# In[ ]:


# Create distribution plots for key indicators
fig, axes = plt.subplots(2, 2, figsize=(15, 12))
fig.suptitle('Distribution of Key Governance Indicators', fontsize=16, fontweight='bold')

# Democracy Composite
axes[0, 0].hist(df['democracy_composite'].dropna(), bins=30, alpha=0.7, color='skyblue', edgecolor='black')
axes[0, 0].set_title('Democracy Composite Score Distribution')
axes[0, 0].set_xlabel('Democracy Score (0-1)')
axes[0, 0].set_ylabel('Frequency')
axes[0, 0].axvline(df['democracy_composite'].mean(), color='red', linestyle='--', label=f'Mean: {df["democracy_composite"].mean():.3f}')
axes[0, 0].legend()

# Governance Composite
axes[0, 1].hist(df['governance_composite'].dropna(), bins=30, alpha=0.7, color='lightgreen', edgecolor='black')
axes[0, 1].set_title('Governance Composite Score Distribution')
axes[0, 1].set_xlabel('Governance Score (-2.5 to 2.5)')
axes[0, 1].set_ylabel('Frequency')
axes[0, 1].axvline(df['governance_composite'].mean(), color='red', linestyle='--', label=f'Mean: {df["governance_composite"].mean():.3f}')
axes[0, 1].legend()

# HDI
axes[1, 0].hist(df['hdi_value'].dropna(), bins=30, alpha=0.7, color='orange', edgecolor='black')
axes[1, 0].set_title('Human Development Index Distribution')
axes[1, 0].set_xlabel('HDI (0-1)')
axes[1, 0].set_ylabel('Frequency')
axes[1, 0].axvline(df['hdi_value'].mean(), color='red', linestyle='--', label=f'Mean: {df["hdi_value"].mean():.3f}')
axes[1, 0].legend()

# GNI per capita (log scale)
axes[1, 1].hist(np.log(df['gni_per_capita'].dropna()), bins=30, alpha=0.7, color='purple', edgecolor='black')
axes[1, 1].set_title('Log GNI per Capita Distribution')
axes[1, 1].set_xlabel('Log GNI per Capita')
axes[1, 1].set_ylabel('Frequency')
axes[1, 1].axvline(np.log(df['gni_per_capita']).mean(), color='red', linestyle='--', label=f'Mean: {np.log(df["gni_per_capita"]).mean():.3f}')
axes[1, 1].legend()

plt.tight_layout()
plt.show()


# ## 4. Regional Analysis

# In[ ]:


# Regional comparison of key indicators
regional_stats = df.groupby('region')[['democracy_composite', 'governance_composite', 'hdi_value']].agg({
    'democracy_composite': ['mean', 'std', 'count'],
    'governance_composite': ['mean', 'std', 'count'],
    'hdi_value': ['mean', 'std', 'count']
}).round(3)

print("Regional Statistics:")
print(regional_stats)

# Create regional comparison boxplots
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Regional Comparison of Key Indicators', fontsize=16, fontweight='bold')

# Democracy by region
sns.boxplot(data=df, x='region', y='democracy_composite', ax=axes[0])
axes[0].set_title('Democracy Composite by Region')
axes[0].set_xlabel('Region')
axes[0].set_ylabel('Democracy Score')
axes[0].tick_params(axis='x', rotation=45)

# Governance by region
sns.boxplot(data=df, x='region', y='governance_composite', ax=axes[1])
axes[1].set_title('Governance Composite by Region')
axes[1].set_xlabel('Region')
axes[1].set_ylabel('Governance Score')
axes[1].tick_params(axis='x', rotation=45)

# HDI by region
sns.boxplot(data=df, x='region', y='hdi_value', ax=axes[2])
axes[2].set_title('HDI by Region')
axes[2].set_xlabel('Region')
axes[2].set_ylabel('HDI')
axes[2].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.show()


# ## 5. Time Series Analysis

# In[ ]:


# Time trends analysis
yearly_trends = df.groupby('year')[['democracy_composite', 'governance_composite', 'hdi_value']].mean()

# Plot time trends
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Time Trends in African Governance (2000-2023)', fontsize=16, fontweight='bold')

# Democracy trend
axes[0].plot(yearly_trends.index, yearly_trends['democracy_composite'], marker='o', linewidth=2, color='blue')
axes[0].set_title('Average Democracy Score Over Time')
axes[0].set_xlabel('Year')
axes[0].set_ylabel('Democracy Score')
axes[0].grid(True, alpha=0.3)

# Governance trend
axes[1].plot(yearly_trends.index, yearly_trends['governance_composite'], marker='o', linewidth=2, color='green')
axes[1].set_title('Average Governance Score Over Time')
axes[1].set_xlabel('Year')
axes[1].set_ylabel('Governance Score')
axes[1].grid(True, alpha=0.3)

# HDI trend
axes[2].plot(yearly_trends.index, yearly_trends['hdi_value'], marker='o', linewidth=2, color='orange')
axes[2].set_title('Average HDI Over Time')
axes[2].set_xlabel('Year')
axes[2].set_ylabel('HDI')
axes[2].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# Regional time trends
regional_trends = df.groupby(['year', 'region'])['democracy_composite'].mean().unstack()

plt.figure(figsize=(12, 8))
for region in regional_trends.columns:
    plt.plot(regional_trends.index, regional_trends[region], marker='o', label=region, linewidth=2)

plt.title('Democracy Trends by Region (2000-2023)', fontsize=14, fontweight='bold')
plt.xlabel('Year')
plt.ylabel('Average Democracy Score')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()


# ## 6. Correlation Analysis

# In[ ]:


# Correlation matrix for key indicators
correlation_vars = [
    'democracy_composite', 'governance_composite', 'hdi_value',
    'v2x_polyarchy', 'v2x_libdem', 'v2x_civlib', 'v2x_rule',
    'life_expectancy', 'education_index', 'gni_per_capita'
]

corr_matrix = df[correlation_vars].corr()

# Create correlation heatmap
plt.figure(figsize=(12, 10))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdYlBu_r', center=0,
            square=True, linewidths=0.5, cbar_kws={"shrink": .8})
plt.title('Correlation Matrix of Governance and Development Indicators', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.show()

# Print strongest correlations
print("Strongest Positive Correlations:")
corr_pairs = []
for i in range(len(corr_matrix.columns)):
    for j in range(i+1, len(corr_matrix.columns)):
        corr_pairs.append((corr_matrix.columns[i], corr_matrix.columns[j], corr_matrix.iloc[i, j]))

corr_pairs.sort(key=lambda x: abs(x[2]), reverse=True)
for var1, var2, corr in corr_pairs[:10]:
    print(f"{var1} - {var2}: {corr:.3f}")


# ## 7. Democracy vs Development Analysis

# In[ ]:


# Scatter plot: Democracy vs HDI
plt.figure(figsize=(12, 8))
colors = {'North Africa': 'red', 'West Africa': 'blue', 'Central Africa': 'green', 
          'East Africa': 'orange', 'Southern Africa': 'purple'}

for region in df['region'].unique():
    region_data = df[df['region'] == region]
    plt.scatter(region_data['democracy_composite'], region_data['hdi_value'], 
               c=colors.get(region, 'gray'), label=region, alpha=0.6, s=50)

# Add trend line
z = np.polyfit(df['democracy_composite'].dropna(), df['hdi_value'].dropna(), 1)
p = np.poly1d(z)
plt.plot(df['democracy_composite'].dropna().sort_values(), 
         p(df['democracy_composite'].dropna().sort_values()), "r--", alpha=0.8, linewidth=2)

plt.xlabel('Democracy Composite Score')
plt.ylabel('Human Development Index')
plt.title('Democracy vs Human Development by Region', fontsize=14, fontweight='bold')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()

# Calculate correlation
democracy_hdi_corr = df['democracy_composite'].corr(df['hdi_value'])
print(f"Correlation between Democracy and HDI: {democracy_hdi_corr:.3f}")


# ## 8. Country Performance Analysis

# In[ ]:


# Top and bottom performers analysis
latest_year = df['year'].max()
latest_data = df[df['year'] == latest_year].copy()

# Top 10 democracies
top_democracies = latest_data.nlargest(10, 'democracy_composite')[['country_name', 'democracy_composite', 'region']]
print("Top 10 Democracies in Africa (2023):")
print(top_democracies)

print("\n" + "="*50 + "\n")

# Bottom 10 democracies
bottom_democracies = latest_data.nsmallest(10, 'democracy_composite')[['country_name', 'democracy_composite', 'region']]
print("Bottom 10 Democracies in Africa (2023):")
print(bottom_democracies)

# Visualize top and bottom performers
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

# Top performers
ax1.barh(range(len(top_democracies)), top_democracies['democracy_composite'], color='green', alpha=0.7)
ax1.set_yticks(range(len(top_democracies)))
ax1.set_yticklabels(top_democracies['country_name'])
ax1.set_xlabel('Democracy Score')
ax1.set_title('Top 10 African Democracies (2023)')
ax1.grid(True, alpha=0.3)

# Bottom performers
ax2.barh(range(len(bottom_democracies)), bottom_democracies['democracy_composite'], color='red', alpha=0.7)
ax2.set_yticks(range(len(bottom_democracies)))
ax2.set_yticklabels(bottom_democracies['country_name'])
ax2.set_xlabel('Democracy Score')
ax2.set_title('Bottom 10 African Democracies (2023)')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()


# ## 9. Key Insights and Findings

# In[ ]:


# Generate key insights
print("=" * 60)
print("KEY INSIGHTS FROM AFRICAN GOVERNANCE ANALYSIS")
print("=" * 60)

# 1. Overall trends
democracy_trend = yearly_trends['democracy_composite'].iloc[-1] - yearly_trends['democracy_composite'].iloc[0]
governance_trend = yearly_trends['governance_composite'].iloc[-1] - yearly_trends['governance_composite'].iloc[0]
hdi_trend = yearly_trends['hdi_value'].iloc[-1] - yearly_trends['hdi_value'].iloc[0]

print(f"\n1. OVERALL TRENDS (2000-2023):")
print(f"   • Democracy: {'↑' if democracy_trend > 0 else '↓'} {democracy_trend:+.3f} change")
print(f"   • Governance: {'↑' if governance_trend > 0 else '↓'} {governance_trend:+.3f} change")
print(f"   • Human Development: {'↑' if hdi_trend > 0 else '↓'} {hdi_trend:+.3f} change")

# 2. Regional performance
regional_avg = df.groupby('region')[['democracy_composite', 'governance_composite', 'hdi_value']].mean()
best_democracy_region = regional_avg['democracy_composite'].idxmax()
best_governance_region = regional_avg['governance_composite'].idxmax()
best_hdi_region = regional_avg['hdi_value'].idxmax()

print(f"\n2. REGIONAL LEADERS:")
print(f"   • Best Democracy: {best_democracy_region} ({regional_avg.loc[best_democracy_region, 'democracy_composite']:.3f})")
print(f"   • Best Governance: {best_governance_region} ({regional_avg.loc[best_governance_region, 'governance_composite']:.3f})")
print(f"   • Best Development: {best_hdi_region} ({regional_avg.loc[best_hdi_region, 'hdi_value']:.3f})")

# 3. Correlations
dem_gov_corr = df['democracy_composite'].corr(df['governance_composite'])
dem_hdi_corr = df['democracy_composite'].corr(df['hdi_value'])
gov_hdi_corr = df['governance_composite'].corr(df['hdi_value'])

print(f"\n3. KEY RELATIONSHIPS:")
print(f"   • Democracy ↔ Governance: {dem_gov_corr:.3f} (Strong positive)")
print(f"   • Democracy ↔ Development: {dem_hdi_corr:.3f} (Moderate positive)")
print(f"   • Governance ↔ Development: {gov_hdi_corr:.3f} (Moderate positive)")

# 4. Distribution insights
democracy_categories = df['democracy_category'].value_counts()
development_categories = df['development_category'].value_counts()

print(f"\n4. CURRENT STATE:")
print(f"   • Most common democracy level: {democracy_categories.index[0]} ({democracy_categories.iloc[0]} observations)")
print(f"   • Most common development level: {development_categories.index[0]} ({development_categories.iloc[0]} observations)")

print(f"\n5. POLICY IMPLICATIONS:")
print(f"   • Strong democracy-governance link suggests institutional reforms are crucial")
print(f"   • Democracy-development correlation indicates democratic governance supports human development")
print(f"   • Regional variations suggest context-specific approaches are needed")
print(f"   • {best_democracy_region} could serve as a model for other regions")

print("\n" + "="*60)

