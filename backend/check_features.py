import joblib

features = joblib.load('models/feature_columns.pkl')
print("="*70)
print("MODEL FEATURE COLUMNS CHECK")
print("="*70)
print(f"\nTotal features: {len(features)}")
print("\nFeature list:")
for i, f in enumerate(features, 1):
    print(f"  {i}. {f}")
print("\n" + "="*70)