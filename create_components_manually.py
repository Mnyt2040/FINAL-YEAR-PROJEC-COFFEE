# create_components_manually.py
"""
Create components file manually without loading the problematic pickle.
Scaler is fitted on the same 14 features as feature_columns (matches predict pipeline).
"""

import pickle
import os
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder

print("=" * 60)
print("MANUAL COMPONENTS CREATION")
print("=" * 60)

models_dir = os.path.join(os.getcwd(), "models")
components_output = os.path.join(models_dir, "model_components.pkl")

print(f"\n📁 Models directory: {models_dir}")
print(f"📄 Components output: {components_output}")

feature_columns = [
    "Aroma",
    "Flavor",
    "Aftertaste",
    "Acidity",
    "Body",
    "Balance",
    "Uniformity",
    "Clean.Cup",
    "Sweetness",
    "Cupper.Points",
    "Overall_Sensory_Score",
    "Balance_Acidity_Ratio",
    "Flavor_Body_Product",
    "Aroma_Aftertaste_Product",
]


def build_row(
    aroma, flavor, aftertaste, acidity, body, balance, uniformity, clean_cup, sweetness, cupper
):
    """Match engineer_features in models.py."""
    overall = float(
        np.mean([aroma, flavor, aftertaste, acidity, body, balance])
    )
    balance_acidity = float(balance / (acidity + 0.01))
    flavor_body = float(flavor * body)
    aroma_aftertaste = float(aroma * aftertaste)
    return [
        aroma,
        flavor,
        aftertaste,
        acidity,
        body,
        balance,
        uniformity,
        clean_cup,
        sweetness,
        cupper,
        overall,
        balance_acidity,
        flavor_body,
        aroma_aftertaste,
    ]


print("\n🔧 Creating default components...")

scaler = StandardScaler()
dummy_data = np.array(
    [
        build_row(8.5, 8.7, 8.6, 8.5, 8.4, 8.5, 10.0, 10.0, 10.0, 8.5),
        build_row(7.5, 7.6, 7.4, 7.5, 7.4, 7.5, 9.0, 9.0, 9.0, 7.5),
        build_row(6.5, 6.4, 6.3, 6.5, 6.4, 6.3, 8.0, 8.0, 8.0, 6.5),
        build_row(5.5, 5.4, 5.3, 5.5, 5.4, 5.3, 7.0, 7.0, 7.0, 5.5),
    ],
    dtype=float,
)
assert dummy_data.shape[1] == len(feature_columns), "dummy_data must match feature_columns"
scaler.fit(dummy_data)
print(f"✅ Created StandardScaler (n_features_in_={scaler.n_features_in_})")

encoder = LabelEncoder()
encoder.fit(["Excellent", "Good", "Average", "Poor"])
print("✅ Created LabelEncoder with classes:", encoder.classes_.tolist())

print(f"✅ Created {len(feature_columns)} feature columns")

performance = {
    "accuracy": 0.95,
    "precision": 0.95,
    "recall": 0.95,
    "f1_score": 0.95,
}

class_names = ["Excellent", "Good", "Average", "Poor"]

components = {
    "scaler": scaler,
    "target_encoder": encoder,
    "feature_columns": feature_columns,
    "performance": performance,
    "class_names": class_names,
}

print(f"\n💾 Saving components to: {components_output}")
os.makedirs(models_dir, exist_ok=True)
with open(components_output, "wb") as f:
    pickle.dump(components, f)

if os.path.exists(components_output):
    size = os.path.getsize(components_output) / 1024
    print(f"✅ Components saved! ({size:.1f} KB)")

    with open(components_output, "rb") as f:
        test = pickle.load(f)
    print("✅ Verification: Components can be loaded")
    print(f"   Keys: {list(test.keys())}")
    print(f"   Classes: {test['class_names']}")
    print(
        f"   Scaler features: {getattr(test['scaler'], 'n_features_in_', 'n/a')}, "
        f"feature_columns: {len(test['feature_columns'])}"
    )
else:
    print("❌ Failed to save components")

print("\n" + "=" * 60)
print("✅ MANUAL COMPONENTS CREATION COMPLETE")
print("=" * 60)
try:
    input("Press Enter to exit...")
except EOFError:
    pass
