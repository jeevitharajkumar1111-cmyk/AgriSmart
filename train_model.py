
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

# 1. Load dataset
data = pd.read_csv("crop_prices.csv")

# 2. Create encoders
crop_encoder = LabelEncoder()
season_encoder = LabelEncoder()

# 3. Convert crop and season names into numbers
data["Crop"] = crop_encoder.fit_transform(data["Crop"])
data["Season"] = season_encoder.fit_transform(data["Season"])

# 4. Select input features
X = data[
    [
        "Crop",
        "Month",
        "Season",
        "Temperature",
        "Rainfall"
    ]
]

# 5. Select output
y = data["Price"]

# 6. Create Random Forest model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

# 7. Train the model
model.fit(X, y)

print("Crop Price Prediction Model Trained Successfully!")

# 8. Test prediction
sample = pd.DataFrame([{
    "Crop": crop_encoder.transform(["Tomato"])[0],
    "Month": 5,
    "Season": season_encoder.transform(["Summer"])[0],
    "Temperature": 36,
    "Rainfall": 5
}])

prediction = model.predict(sample)

print(
    "Predicted Tomato Price: ₹",
    round(prediction[0], 2),
    "per kg"
)

# 9. Save trained model
joblib.dump(model, "crop_price_model.pkl")
joblib.dump(crop_encoder, "crop_encoder.pkl")
joblib.dump(season_encoder, "season_encoder.pkl")

print("Model saved successfully!")
print("Total training records:", len(data))
print("Available crops:", list(crop_encoder.classes_))
print("Available seasons:", list(season_encoder.classes_))
