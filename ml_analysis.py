#!/usr/bin/env python
# coding: utf-8

# # African Governance Machine Learning Analysis
# 
# This notebook develops machine learning models to predict democratic stability and analyze governance factors in African countries.
# 
# ## Objectives:
# 1. Predict democracy categories based on governance and development indicators
# 2. Identify key factors that contribute to democratic stability
# 3. Build regression models for democracy scores
# 4. Provide actionable insights for policy makers
# 5. Evaluate model performance and interpretability

# In[ ]:


# Import required libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Machine Learning libraries
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.svm import SVC
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, mean_squared_error, r2_score
from sklearn.feature_selection import SelectKBest, f_classif

# Set up plotting
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# Data directory
data_dir = Path('data')
processed_dir = data_dir / 'processed'

print("Machine Learning setup complete!")


# ## 1. Data Preparation

# In[ ]:


# Load the processed dataset
df = pd.read_csv(processed_dir / 'african_governance_master.csv')

print(f"Dataset shape: {df.shape}")
print(f"Target variable distribution:")
print(df['democracy_category'].value_counts())

# Select features for modeling
feature_columns = [
    # World Bank Governance Indicators
    'Voice_and_Accountability', 'Political_Stability', 'Government_Effectiveness',
    'Regulatory_Quality', 'Rule_of_Law', 'Control_of_Corruption',
    # Development indicators
    'hdi_value', 'life_expectancy', 'education_index', 'gni_per_capita',
    # V-Dem specific indicators (excluding composite democracy score to avoid leakage)
    'v2x_corr'  # Corruption index
]

# Create feature matrix and target variables
X = df[feature_columns].copy()
y_category = df['democracy_category'].copy()
y_score = df['democracy_composite'].copy()

# Handle missing values
print(f"\nMissing values before cleaning:")
print(X.isnull().sum())

# Remove rows with missing target values
valid_indices = ~(y_category.isnull() | y_score.isnull())
X = X[valid_indices]
y_category = y_category[valid_indices]
y_score = y_score[valid_indices]

# Fill missing values in features with median
X = X.fillna(X.median())

print(f"\nFinal dataset shape: {X.shape}")
print(f"Missing values after cleaning: {X.isnull().sum().sum()}")


# ## 2. Feature Engineering and Selection

# In[ ]:


# Create additional features
print("Creating additional features...")

# Economic development level
X['log_gni_per_capita'] = np.log(X['gni_per_capita'] + 1)

# Governance composite (average of WB indicators)
governance_cols = ['Voice_and_Accountability', 'Political_Stability', 'Government_Effectiveness',
                   'Regulatory_Quality', 'Rule_of_Law', 'Control_of_Corruption']
X['governance_avg'] = X[governance_cols].mean(axis=1)

# Development composite
X['development_composite'] = (X['hdi_value'] + X['education_index']) / 2

# Update feature list
feature_columns_extended = feature_columns + ['log_gni_per_capita', 'governance_avg', 'development_composite']
X_extended = X[feature_columns_extended]

print(f"Extended feature set: {X_extended.shape[1]} features")
print(f"Features: {list(X_extended.columns)}")

# Feature selection using statistical tests
selector = SelectKBest(score_func=f_classif, k=10)
X_selected = selector.fit_transform(X_extended, y_category)
selected_features = X_extended.columns[selector.get_support()]

print(f"\nTop 10 selected features:")
feature_scores = pd.DataFrame({
    'Feature': X_extended.columns,
    'Score': selector.scores_,
    'Selected': selector.get_support()
}).sort_values('Score', ascending=False)

print(feature_scores.head(10))


# ## 3. Classification Models for Democracy Categories

# In[ ]:


# Prepare data for classification
X_class = X_extended.copy()
y_class = y_category.copy()

# Encode target labels
le = LabelEncoder()
y_class_encoded = le.fit_transform(y_class)

print(f"Class mapping: {dict(zip(le.classes_, range(len(le.classes_))))}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X_class, y_class_encoded, test_size=0.2, random_state=42, stratify=y_class_encoded
)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"Training set: {X_train.shape}")
print(f"Test set: {X_test.shape}")

# Define models to compare
models = {
    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
    'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
    'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
    'SVM': SVC(random_state=42, probability=True)
}

# Train and evaluate models
model_results = {}

for name, model in models.items():
    print(f"\nTraining {name}...")

    # Use scaled data for SVM and Logistic Regression
    if name in ['SVM', 'Logistic Regression']:
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
    else:
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        cv_scores = cross_val_score(model, X_train, y_train, cv=5)

    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    cv_mean = cv_scores.mean()
    cv_std = cv_scores.std()

    model_results[name] = {
        'model': model,
        'accuracy': accuracy,
        'cv_mean': cv_mean,
        'cv_std': cv_std,
        'predictions': y_pred
    }

    print(f"Test Accuracy: {accuracy:.3f}")
    print(f"CV Score: {cv_mean:.3f} (+/- {cv_std * 2:.3f})")

# Find best model
best_model_name = max(model_results.keys(), key=lambda k: model_results[k]['cv_mean'])
best_model = model_results[best_model_name]['model']

print(f"\nBest model: {best_model_name}")
print(f"Best CV score: {model_results[best_model_name]['cv_mean']:.3f}")


# ## 4. Model Evaluation and Interpretation

# In[ ]:


# Detailed evaluation of best model
best_predictions = model_results[best_model_name]['predictions']

# Classification report
print(f"Classification Report for {best_model_name}:")
print(classification_report(y_test, best_predictions, target_names=le.classes_))

# Confusion matrix
cm = confusion_matrix(y_test, best_predictions)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
            xticklabels=le.classes_, yticklabels=le.classes_)
plt.title(f'Confusion Matrix - {best_model_name}')
plt.ylabel('True Label')
plt.xlabel('Predicted Label')
plt.show()

# Feature importance (for tree-based models)
if hasattr(best_model, 'feature_importances_'):
    feature_importance = pd.DataFrame({
        'feature': X_class.columns,
        'importance': best_model.feature_importances_
    }).sort_values('importance', ascending=False)

    plt.figure(figsize=(10, 8))
    sns.barplot(data=feature_importance.head(10), x='importance', y='feature')
    plt.title(f'Top 10 Feature Importances - {best_model_name}')
    plt.xlabel('Importance')
    plt.tight_layout()
    plt.show()

    print("\nTop 10 Most Important Features:")
    print(feature_importance.head(10))


# ## 5. Regression Models for Democracy Scores

# In[ ]:


# Prepare data for regression
X_reg = X_extended.copy()
y_reg = y_score.copy()

# Split data for regression
X_train_reg, X_test_reg, y_train_reg, y_test_reg = train_test_split(
    X_reg, y_reg, test_size=0.2, random_state=42
)

# Scale features for regression
scaler_reg = StandardScaler()
X_train_reg_scaled = scaler_reg.fit_transform(X_train_reg)
X_test_reg_scaled = scaler_reg.transform(X_test_reg)

# Define regression models
reg_models = {
    'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
    'Linear Regression': LinearRegression()
}

# Train and evaluate regression models
reg_results = {}

for name, model in reg_models.items():
    print(f"\nTraining {name} for regression...")

    # Use scaled data for Linear Regression
    if name == 'Linear Regression':
        model.fit(X_train_reg_scaled, y_train_reg)
        y_pred_reg = model.predict(X_test_reg_scaled)
    else:
        model.fit(X_train_reg, y_train_reg)
        y_pred_reg = model.predict(X_test_reg)

    # Calculate metrics
    mse = mean_squared_error(y_test_reg, y_pred_reg)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test_reg, y_pred_reg)

    reg_results[name] = {
        'model': model,
        'mse': mse,
        'rmse': rmse,
        'r2': r2,
        'predictions': y_pred_reg
    }

    print(f"RMSE: {rmse:.4f}")
    print(f"R² Score: {r2:.4f}")

# Find best regression model
best_reg_name = max(reg_results.keys(), key=lambda k: reg_results[k]['r2'])
best_reg_model = reg_results[best_reg_name]['model']

print(f"\nBest regression model: {best_reg_name}")
print(f"Best R² score: {reg_results[best_reg_name]['r2']:.4f}")

# Plot actual vs predicted
plt.figure(figsize=(10, 8))
y_pred_best = reg_results[best_reg_name]['predictions']
plt.scatter(y_test_reg, y_pred_best, alpha=0.6)
plt.plot([y_test_reg.min(), y_test_reg.max()], [y_test_reg.min(), y_test_reg.max()], 'r--', lw=2)
plt.xlabel('Actual Democracy Score')
plt.ylabel('Predicted Democracy Score')
plt.title(f'Actual vs Predicted Democracy Scores - {best_reg_name}')
plt.grid(True, alpha=0.3)
plt.show()

# Residual plot
residuals = y_test_reg - y_pred_best
plt.figure(figsize=(10, 6))
plt.scatter(y_pred_best, residuals, alpha=0.6)
plt.axhline(y=0, color='r', linestyle='--')
plt.xlabel('Predicted Democracy Score')
plt.ylabel('Residuals')
plt.title(f'Residual Plot - {best_reg_name}')
plt.grid(True, alpha=0.3)
plt.show()


# ## 6. Model Insights and Policy Recommendations

# In[ ]:


# Generate comprehensive insights
print("=" * 70)
print("AFRICAN GOVERNANCE MACHINE LEARNING INSIGHTS")
print("=" * 70)

# Classification results
print(f"\n1. DEMOCRACY CLASSIFICATION RESULTS:")
print(f"   • Best Model: {best_model_name}")
print(f"   • Accuracy: {model_results[best_model_name]['accuracy']:.3f}")
print(f"   • Cross-validation Score: {model_results[best_model_name]['cv_mean']:.3f}")

# Regression results
print(f"\n2. DEMOCRACY SCORE PREDICTION RESULTS:")
print(f"   • Best Model: {best_reg_name}")
print(f"   • R² Score: {reg_results[best_reg_name]['r2']:.4f}")
print(f"   • RMSE: {reg_results[best_reg_name]['rmse']:.4f}")

# Feature importance insights
if hasattr(best_model, 'feature_importances_'):
    top_features = feature_importance.head(5)
    print(f"\n3. KEY GOVERNANCE FACTORS (Top 5):")
    for idx, row in top_features.iterrows():
        print(f"   • {row['feature']}: {row['importance']:.3f}")

# Model performance by democracy category
print(f"\n4. MODEL PERFORMANCE BY CATEGORY:")
for i, category in enumerate(le.classes_):
    category_mask = y_test == i
    if category_mask.sum() > 0:
        category_accuracy = accuracy_score(y_test[category_mask], best_predictions[category_mask])
        print(f"   • {category}: {category_accuracy:.3f} accuracy ({category_mask.sum()} samples)")

print(f"\n5. POLICY RECOMMENDATIONS:")
print(f"   • Focus on improving governance indicators with highest predictive power")
print(f"   • Strengthen institutional frameworks (Rule of Law, Government Effectiveness)")
print(f"   • Invest in human development (education, healthcare) as foundation for democracy")
print(f"   • Address corruption as it significantly impacts democratic quality")
print(f"   • Tailor interventions based on current democracy level and regional context")

print(f"\n6. MODEL LIMITATIONS:")
print(f"   • Sample size limited to African countries (54 countries, 24 years)")
print(f"   • Some governance indicators may be correlated")
print(f"   • External factors (conflicts, economic shocks) not fully captured")
print(f"   • Model assumes linear/tree-based relationships")

print(f"\n7. FUTURE RESEARCH DIRECTIONS:")
print(f"   • Include additional variables (conflict data, natural resources, etc.)")
print(f"   • Develop time-series models to capture temporal dynamics")
print(f"   • Apply deep learning for complex pattern recognition")
print(f"   • Conduct country-specific case studies for detailed insights")

print("\n" + "="*70)

# Save model results
model_summary = pd.DataFrame({
    'Model': list(model_results.keys()),
    'Accuracy': [model_results[k]['accuracy'] for k in model_results.keys()],
    'CV_Mean': [model_results[k]['cv_mean'] for k in model_results.keys()],
    'CV_Std': [model_results[k]['cv_std'] for k in model_results.keys()]
})

model_summary.to_csv(processed_dir / 'model_performance_summary.csv', index=False)
print(f"\nModel performance summary saved to: {processed_dir / 'model_performance_summary.csv'}")

