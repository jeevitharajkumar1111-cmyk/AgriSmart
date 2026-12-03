# 🌱 AgriSmart

## AI-Based Smart Market Price Prediction and Crop Selling Recommendation System for Farmers

### 📌 Project Overview

AgriSmart is a web-based application developed to help farmers understand estimated crop prices and make better selling decisions using Machine Learning.

### 🎯 Objectives

- Predict estimated crop market prices.
- Provide crop selling recommendations.
- Manage farmer and crop information.
- Display weather analysis.
- Visualize crop data through charts.

### 🛠️ Technologies Used

- Python
- Flask
- Machine Learning
- Random Forest Regressor
- SQLite
- Pandas
- Scikit-learn
- Joblib
- HTML
- CSS
- Matplotlib

### ✨ Modules

1. Farmer Registration and Login
2. Farmer Profile
3. Crop Data Management
4. Crop Price Prediction
5. Selling Recommendation
6. Weather Analysis
7. Data Visualization
8. Price Alerts
9. Crop Records Management

### 📁 Project Structure

```text
AgriSmart/
│
├── app.py
├── train_model.py
├── crop_prices.csv
├── crop_price_model.pkl
├── crop_encoder.pkl
├── season_encoder.pkl
├── requirements.txt
├── agrismart.db
│
├── static/
│   └── style.css
│
└── templates/
    ├── home.html
    ├── register.html
    ├── login.html
    ├── dashboard.html
    ├── profile.html
    ├── data.html
    ├── prediction.html
    ├── recommendation.html
    ├── weather.html
    ├── visualization.html
    ├── alerts.html
    ├── records.html
    └── edit.html
```

### ⚙️ Working Process

1. **Farmer Registration:** Farmers create an account with their details.
2. **Login:** Registered farmers log in to the application.
3. **Dashboard:** Farmers access the available features.
4. **Crop Data Entry:** Farmers enter crop details such as crop type, season, month, temperature and rainfall.
5. **Data Storage:** Farmer and crop information is stored in the SQLite database.
6. **Price Prediction:** The trained Random Forest model predicts an estimated crop price based on the entered details.
7. **Selling Recommendation:** The application provides a selling suggestion based on the estimated price.
8. **Weather Analysis:** Farmers can view rule-based weather analysis.
9. **Visualization:** Crop information is presented through charts.
10. **Price Alerts:** Farmers can view useful price and weather reminders.

### 🤖 Machine Learning

The project uses a Random Forest Regressor to predict estimated crop prices based on crop-related input data.

The model is trained using crop price data and saved as a `.pkl` file for use in the Flask application.

### 🗄️ Database

SQLite is used to store farmer details and crop information.

The database contains:
- Farmers table
- Crop Data table

### 🌐 Live Demo

https://jeevitha2805.pythonanywhere.com

### 💻 GitHub Repository

https://github.com/jeevitharajkumar1111-cmyk/AgriSmart

### ▶️ How to Run Locally

**Step 1: Clone the repository**

```bash
git clone https://github.com/jeevitharajkumar1111-cmyk/AgriSmart.git
```

**Step 2: Open the project folder**

```bash
cd AgriSmart
```

**Step 3: Install the required packages**

```bash
pip install -r requirements.txt
```

**Step 4: Run the application**

```bash
python app.py
```

**Step 5: Open in your browser**

http://127.0.0.1:5002

### 🚀 Deployment

The AgriSmart web application is deployed using PythonAnywhere.

Live website: https://jeevitha2805.pythonanywhere.com

### 📌 Note

The current ML model uses demonstration training data. Weather analysis is rule-based, and price alerts are reminder messages rather than live notifications. Predictions are estimates and not guaranteed market prices.

### 👩‍💻 Developed By

**Jeevitha R**

Master of Computer Applications (MCA)

Date: 03 December 2026
