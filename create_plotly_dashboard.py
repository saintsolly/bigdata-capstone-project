"""
African Governance Plotly Dashboard
Alternative to Power BI for interactive visualizations
Author: EZEUGO UGONU SOLOMON (25862)
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo
from pathlib import Path

# Set up directories
data_dir = Path("data")
processed_dir = data_dir / "processed"
reports_dir = Path("reports")
reports_dir.mkdir(exist_ok=True)

print("Creating African Governance Plotly Dashboard...")
print("Author: EZEUGO UGONU SOLOMON (25862)")
print("=" * 60)

# Load the master dataset
df = pd.read_csv(processed_dir / 'african_governance_master.csv')

print(f"Loaded dataset: {df.shape}")
print(f"Countries: {df['country_name'].nunique()}")
print(f"Years: {df['year'].min()} - {df['year'].max()}")

# Create color schemes
region_colors = {
    'North Africa': '#1f77b4',
    'West Africa': '#ff7f0e', 
    'Central Africa': '#2ca02c',
    'East Africa': '#d62728',
    'Southern Africa': '#9467bd'
}

# 1. Executive Summary Dashboard
print("\n1. Creating Executive Summary Dashboard...")

# KPI metrics
latest_year = df['year'].max()
latest_data = df[df['year'] == latest_year]

avg_democracy = df['democracy_composite'].mean()
avg_governance = df['governance_composite'].mean()
avg_hdi = df['hdi_value'].mean()
total_countries = df['country_name'].nunique()

# Create subplot figure
fig_summary = make_subplots(
    rows=3, cols=2,
    subplot_titles=('Key Performance Indicators', 'Democracy Trends Over Time',
                   'Regional Democracy Comparison', 'Democracy vs Development',
                   'Governance Indicators Distribution', 'Top 10 Performers 2023'),
    specs=[[{"type": "indicator"}, {"type": "scatter"}],
           [{"type": "bar"}, {"type": "scatter"}],
           [{"type": "histogram"}, {"type": "bar"}]],
    vertical_spacing=0.12,
    horizontal_spacing=0.1
)

# KPI Indicators
fig_summary.add_trace(
    go.Indicator(
        mode="gauge+number+delta",
        value=avg_democracy * 100,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Average Democracy Score"},
        delta={'reference': 50},
        gauge={'axis': {'range': [None, 100]},
               'bar': {'color': "darkblue"},
               'steps': [{'range': [0, 50], 'color': "lightgray"},
                        {'range': [50, 100], 'color': "gray"}],
               'threshold': {'line': {'color': "red", 'width': 4},
                           'thickness': 0.75, 'value': 70}}
    ),
    row=1, col=1
)

# Time trends
yearly_trends = df.groupby('year')[['democracy_composite', 'governance_composite', 'hdi_value']].mean()

fig_summary.add_trace(
    go.Scatter(x=yearly_trends.index, y=yearly_trends['democracy_composite'],
              mode='lines+markers', name='Democracy', line=dict(color='blue')),
    row=1, col=2
)

fig_summary.add_trace(
    go.Scatter(x=yearly_trends.index, y=yearly_trends['governance_composite'],
              mode='lines+markers', name='Governance', line=dict(color='green')),
    row=1, col=2
)

# Regional comparison
regional_avg = df.groupby('region')['democracy_composite'].mean().sort_values(ascending=True)

fig_summary.add_trace(
    go.Bar(x=regional_avg.values, y=regional_avg.index, orientation='h',
           marker_color=[region_colors[region] for region in regional_avg.index],
           name='Regional Democracy'),
    row=2, col=1
)

# Democracy vs Development scatter
fig_summary.add_trace(
    go.Scatter(x=df['democracy_composite'], y=df['hdi_value'],
              mode='markers',
              marker=dict(color=[region_colors[region] for region in df['region']],
                         size=8, opacity=0.6),
              text=df['country_name'],
              name='Countries'),
    row=2, col=2
)

# Governance distribution
fig_summary.add_trace(
    go.Histogram(x=df['governance_composite'], nbinsx=20,
                marker_color='lightgreen', opacity=0.7,
                name='Governance Distribution'),
    row=3, col=1
)

# Top performers
top_10 = latest_data.nlargest(10, 'democracy_composite')

fig_summary.add_trace(
    go.Bar(x=top_10['democracy_composite'], y=top_10['country_name'],
           orientation='h', marker_color='gold',
           name='Top 10 Countries'),
    row=3, col=2
)

# Update layout
fig_summary.update_layout(
    height=1200,
    title_text="African Governance Dashboard - Executive Summary<br><sub>Author: EZEUGO UGONU SOLOMON (25862)</sub>",
    title_x=0.5,
    showlegend=False,
    font=dict(size=10)
)

# Save the dashboard
pyo.plot(fig_summary, filename=str(reports_dir / 'executive_summary_dashboard.html'), auto_open=False)
print("✓ Executive Summary Dashboard saved")

# 2. Regional Analysis Dashboard
print("\n2. Creating Regional Analysis Dashboard...")

fig_regional = make_subplots(
    rows=2, cols=2,
    subplot_titles=('Regional Performance Matrix', 'Democracy Trends by Region',
                   'Governance Indicators by Region', 'Development Categories'),
    specs=[[{"type": "scatter"}, {"type": "scatter"}],
           [{"type": "bar"}, {"type": "pie"}]]
)

# Regional performance matrix
regional_summary = df.groupby('region').agg({
    'democracy_composite': 'mean',
    'hdi_value': 'mean',
    'governance_composite': 'mean'
}).reset_index()

fig_regional.add_trace(
    go.Scatter(x=regional_summary['democracy_composite'],
              y=regional_summary['hdi_value'],
              mode='markers+text',
              marker=dict(size=[20]*len(regional_summary),
                         color=[region_colors[region] for region in regional_summary['region']]),
              text=regional_summary['region'],
              textposition="middle center",
              name='Regions'),
    row=1, col=1
)

# Regional trends over time
for region in df['region'].unique():
    region_data = df[df['region'] == region].groupby('year')['democracy_composite'].mean()
    fig_regional.add_trace(
        go.Scatter(x=region_data.index, y=region_data.values,
                  mode='lines+markers', name=region,
                  line=dict(color=region_colors[region])),
        row=1, col=2
    )

# Governance indicators by region
governance_cols = ['Voice_and_Accountability', 'Political_Stability', 'Government_Effectiveness',
                  'Regulatory_Quality', 'Rule_of_Law', 'Control_of_Corruption']

regional_gov = df.groupby('region')[governance_cols].mean()

for i, indicator in enumerate(governance_cols):
    fig_regional.add_trace(
        go.Bar(x=regional_gov.index, y=regional_gov[indicator],
              name=indicator, offsetgroup=i),
        row=2, col=1
    )

# Development categories
dev_categories = df['development_category'].value_counts()

fig_regional.add_trace(
    go.Pie(labels=dev_categories.index, values=dev_categories.values,
           name="Development Categories"),
    row=2, col=2
)

fig_regional.update_layout(
    height=800,
    title_text="African Governance - Regional Analysis<br><sub>Author: EZEUGO UGONU SOLOMON (25862)</sub>",
    title_x=0.5
)

pyo.plot(fig_regional, filename=str(reports_dir / 'regional_analysis_dashboard.html'), auto_open=False)
print("✓ Regional Analysis Dashboard saved")

# 3. Country Performance Dashboard
print("\n3. Creating Country Performance Dashboard...")

# Top and bottom performers
top_5 = latest_data.nlargest(5, 'democracy_composite')
bottom_5 = latest_data.nsmallest(5, 'democracy_composite')

fig_country = make_subplots(
    rows=2, cols=2,
    subplot_titles=('Top 5 Democracies 2023', 'Bottom 5 Democracies 2023',
                   'Country Progress (2000-2023)', 'Governance Profile Comparison'),
    specs=[[{"type": "bar"}, {"type": "bar"}],
           [{"type": "scatter"}, {"type": "scatterpolar"}]]
)

# Top performers
fig_country.add_trace(
    go.Bar(x=top_5['country_name'], y=top_5['democracy_composite'],
           marker_color='green', name='Top Performers'),
    row=1, col=1
)

# Bottom performers
fig_country.add_trace(
    go.Bar(x=bottom_5['country_name'], y=bottom_5['democracy_composite'],
           marker_color='red', name='Bottom Performers'),
    row=1, col=2
)

# Country progress
progress_data = df.groupby('country_name').agg({
    'democracy_composite': ['first', 'last']
}).round(3)
progress_data.columns = ['democracy_2000', 'democracy_2023']
progress_data['change'] = progress_data['democracy_2023'] - progress_data['democracy_2000']
progress_data = progress_data.reset_index()

# Select countries with significant changes
significant_changes = progress_data[abs(progress_data['change']) > 0.1].head(10)

fig_country.add_trace(
    go.Scatter(x=significant_changes['democracy_2000'],
              y=significant_changes['democracy_2023'],
              mode='markers+text',
              text=significant_changes['country_name'],
              textposition="top center",
              marker=dict(size=10, color='blue'),
              name='Country Progress'),
    row=2, col=1
)

# Add diagonal line for reference
fig_country.add_trace(
    go.Scatter(x=[0, 1], y=[0, 1], mode='lines',
              line=dict(dash='dash', color='gray'),
              name='No Change Line'),
    row=2, col=1
)

# Governance profile for top country
top_country = top_5.iloc[0]
governance_profile = [
    top_country['Voice_and_Accountability'],
    top_country['Political_Stability'],
    top_country['Government_Effectiveness'],
    top_country['Regulatory_Quality'],
    top_country['Rule_of_Law'],
    top_country['Control_of_Corruption']
]

fig_country.add_trace(
    go.Scatterpolar(
        r=governance_profile,
        theta=['Voice & Accountability', 'Political Stability', 'Gov Effectiveness',
               'Regulatory Quality', 'Rule of Law', 'Corruption Control'],
        fill='toself',
        name=f"{top_country['country_name']} Profile"
    ),
    row=2, col=2
)

fig_country.update_layout(
    height=800,
    title_text="African Governance - Country Performance Analysis<br><sub>Author: EZEUGO UGONU SOLOMON (25862)</sub>",
    title_x=0.5
)

pyo.plot(fig_country, filename=str(reports_dir / 'country_performance_dashboard.html'), auto_open=False)
print("✓ Country Performance Dashboard saved")

# 4. Create Interactive Map
print("\n4. Creating Interactive Map...")

# Prepare data for map
map_data = latest_data.copy()
map_data['hover_text'] = (
    map_data['country_name'] + '<br>' +
    'Democracy Score: ' + (map_data['democracy_composite'] * 100).round(1).astype(str) + '%<br>' +
    'Governance Score: ' + map_data['governance_composite'].round(2).astype(str) + '<br>' +
    'HDI: ' + (map_data['hdi_value'] * 100).round(1).astype(str) + '%<br>' +
    'Region: ' + map_data['region']
)

fig_map = px.choropleth(
    map_data,
    locations='country_code',
    color='democracy_composite',
    hover_name='country_name',
    hover_data={'democracy_composite': ':.3f', 'governance_composite': ':.3f', 'hdi_value': ':.3f'},
    color_continuous_scale='RdYlBu',
    title='African Democracy Levels 2023<br><sub>Author: EZEUGO UGONU SOLOMON (25862)</sub>',
    labels={'democracy_composite': 'Democracy Score'}
)

fig_map.update_geos(
    scope='africa',
    showframe=False,
    showcoastlines=True,
    projection_type='natural earth'
)

fig_map.update_layout(
    title_x=0.5,
    height=600,
    font=dict(size=12)
)

pyo.plot(fig_map, filename=str(reports_dir / 'africa_democracy_map.html'), auto_open=False)
print("✓ Interactive Map saved")

# 5. Create Correlation Heatmap
print("\n5. Creating Correlation Analysis...")

correlation_vars = [
    'democracy_composite', 'governance_composite', 'hdi_value',
    'Voice_and_Accountability', 'Political_Stability', 'Government_Effectiveness',
    'Regulatory_Quality', 'Rule_of_Law', 'Control_of_Corruption',
    'life_expectancy', 'education_index'
]

corr_matrix = df[correlation_vars].corr()

fig_corr = px.imshow(
    corr_matrix,
    text_auto=True,
    aspect="auto",
    color_continuous_scale='RdBu',
    title='Governance Indicators Correlation Matrix<br><sub>Author: EZEUGO UGONU SOLOMON (25862)</sub>'
)

fig_corr.update_layout(
    title_x=0.5,
    height=700,
    font=dict(size=10)
)

pyo.plot(fig_corr, filename=str(reports_dir / 'correlation_heatmap.html'), auto_open=False)
print("✓ Correlation Heatmap saved")

print(f"\n" + "=" * 60)
print("PLOTLY DASHBOARD CREATION COMPLETED!")
print(f"Author: EZEUGO UGONU SOLOMON (25862)")
print(f"Files created in: {reports_dir}")
print("\nDashboard files:")
for file in reports_dir.glob("*.html"):
    print(f"  ✓ {file.name}")
print("=" * 60)
