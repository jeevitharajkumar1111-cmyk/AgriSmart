
from flask import Flask, render_template, request, redirect, session
import sqlite3
import joblib
import pandas as pd

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

app = Flask(__name__)
app.secret_key = "agrismart_secret_key"

# --------------------------------
# LOAD MACHINE LEARNING MODEL
# --------------------------------

model = joblib.load("crop_price_model.pkl")
crop_encoder = joblib.load("crop_encoder.pkl")
season_encoder = joblib.load("season_encoder.pkl")


# --------------------------------
# DATABASE CONNECTION
# --------------------------------

def get_db():
    conn = sqlite3.connect("agrismart.db", timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


# --------------------------------
# CREATE / UPDATE DATABASE TABLES
# --------------------------------

def create_table():

    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS farmers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            location TEXT,
            crop TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS crop_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop TEXT,
            month INTEGER,
            season TEXT,
            temperature REAL,
            rainfall REAL,
            FOREIGN KEY (farmer_id) REFERENCES farmers(id)
        )
    """)

    # Add missing farmer columns without deleting old data
    farmer_columns = [
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(farmers)"
        ).fetchall()
    ]

    if "location" not in farmer_columns:
        conn.execute(
            "ALTER TABLE farmers ADD COLUMN location TEXT"
        )

    if "crop" not in farmer_columns:
        conn.execute(
            "ALTER TABLE farmers ADD COLUMN crop TEXT"
        )

    conn.commit()
    conn.close()


create_table()


# --------------------------------
# HOME PAGE
# --------------------------------

@app.route("/")
def home():
    return render_template("home.html")


# --------------------------------
# FARMER REGISTRATION
# NO PHONE NUMBER
# --------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        location = request.form.get("location", "").strip()
        crop = request.form.get("crop", "").strip()

        if not all([name, email, password, location, crop]):
            return render_template(
                "register.html",
                message="Please fill in all fields."
            )

        hashed_password = generate_password_hash(password)

        conn = get_db()

        try:

            conn.execute("""
                INSERT INTO farmers
                (name, email, password, location, crop)
                VALUES (?, ?, ?, ?, ?)
            """, (
                name,
                email,
                hashed_password,
                location,
                crop
            ))

            conn.commit()
            conn.close()

            return redirect("/login")

        except sqlite3.IntegrityError:

            conn.close()

            return render_template(
                "register.html",
                message="Email already registered. Please login."
            )

        except sqlite3.Error as e:

            conn.close()

            return render_template(
                "register.html",
                message="Registration error: " + str(e)
            )

    return render_template("register.html")


# --------------------------------
# FARMER LOGIN
# --------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        conn = get_db()

        farmer = conn.execute("""
            SELECT * FROM farmers
            WHERE email = ?
        """, (email,)).fetchone()

        conn.close()

        if farmer and check_password_hash(
            farmer["password"], password
        ):

            session["farmer_id"] = farmer["id"]
            session["name"] = farmer["name"]

            return redirect("/dashboard")

        return render_template(
            "login.html",
            message="Invalid email or password."
        )

    return render_template("login.html")


# --------------------------------
# DASHBOARD
# --------------------------------

@app.route("/dashboard")
def dashboard():

    if "farmer_id" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        name=session.get("name")
    )


# --------------------------------
# PROFILE
# --------------------------------

@app.route("/profile")
def profile():

    if "farmer_id" not in session:
        return redirect("/login")

    conn = get_db()

    farmer = conn.execute("""
        SELECT id, name, email, location, crop
        FROM farmers
        WHERE id = ?
    """, (session["farmer_id"],)).fetchone()

    conn.close()

    return render_template(
        "profile.html",
        farmer=farmer
    )


# --------------------------------
# CROP DATA COLLECTION
# --------------------------------

@app.route("/data", methods=["GET", "POST"])
def data():

    if "farmer_id" not in session:
        return redirect("/login")

    message = None

    if request.method == "POST":

        crop = request.form.get("crop")
        month = request.form.get("month")
        season = request.form.get("season")
        temperature = request.form.get("temperature")
        rainfall = request.form.get("rainfall")

        try:

            month = int(month)
            temperature = float(temperature)
            rainfall = float(rainfall)

            if not crop or not season:
                raise ValueError

            if month < 1 or month > 12:
                raise ValueError

            if temperature < 0 or rainfall < 0:
                raise ValueError

            conn = get_db()

            conn.execute("""
                INSERT INTO crop_data
                (farmer_id, crop, month, season,
                 temperature, rainfall)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                session["farmer_id"],
                crop,
                month,
                season,
                temperature,
                rainfall
            ))

            conn.commit()
            conn.close()

            message = "Crop data saved successfully!"

        except (ValueError, TypeError):

            message = "Please enter valid crop details."

        except sqlite3.Error as e:

            message = "Database error: " + str(e)

    return render_template(
        "data.html",
        message=message
    )


# --------------------------------
# VIEW CROP RECORDS
# --------------------------------

@app.route("/records")
def records():

    if "farmer_id" not in session:
        return redirect("/login")

    conn = get_db()

    records = conn.execute("""
        SELECT * FROM crop_data
        WHERE farmer_id = ?
        ORDER BY id DESC
    """, (session["farmer_id"],)).fetchall()

    conn.close()

    return render_template(
        "records.html",
        records=records
    )


# --------------------------------
# EDIT CROP RECORD
# --------------------------------

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    if "farmer_id" not in session:
        return redirect("/login")

    conn = get_db()

    record = conn.execute("""
        SELECT * FROM crop_data
        WHERE id = ? AND farmer_id = ?
    """, (id, session["farmer_id"])).fetchone()

    if record is None:
        conn.close()
        return "Crop record not found.", 404

    if request.method == "POST":

        crop = request.form.get("crop")
        month = request.form.get("month")
        season = request.form.get("season")
        temperature = request.form.get("temperature")
        rainfall = request.form.get("rainfall")

        try:

            month = int(month)
            temperature = float(temperature)
            rainfall = float(rainfall)

            if not crop or not season:
                raise ValueError

            if month < 1 or month > 12:
                raise ValueError

            if temperature < 0 or rainfall < 0:
                raise ValueError

            conn.execute("""
                UPDATE crop_data
                SET crop = ?,
                    month = ?,
                    season = ?,
                    temperature = ?,
                    rainfall = ?
                WHERE id = ? AND farmer_id = ?
            """, (
                crop,
                month,
                season,
                temperature,
                rainfall,
                id,
                session["farmer_id"]
            ))

            conn.commit()
            conn.close()

            return redirect("/records")

        except (ValueError, TypeError):

            conn.close()

            return "Please enter valid crop details.", 400

    conn.close()

    return render_template(
        "edit.html",
        record=record
    )


# --------------------------------
# DELETE CROP RECORD
# --------------------------------

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):

    if "farmer_id" not in session:
        return redirect("/login")

    conn = get_db()

    conn.execute("""
        DELETE FROM crop_data
        WHERE id = ? AND farmer_id = ?
    """, (id, session["farmer_id"]))

    conn.commit()
    conn.close()

    return redirect("/records")


# --------------------------------
# MACHINE LEARNING PREDICTION
# --------------------------------

def predict_crop_price(crop, month, season,
                       temperature, rainfall):

    encoded_crop = crop_encoder.transform([crop])[0]
    encoded_season = season_encoder.transform([season])[0]

    input_data = pd.DataFrame([{
        "Crop": encoded_crop,
        "Month": month,
        "Season": encoded_season,
        "Temperature": temperature,
        "Rainfall": rainfall
    }])

    result = model.predict(input_data)[0]

    return round(float(result), 2)


# --------------------------------
# PRICE PREDICTION
# --------------------------------

@app.route("/prediction", methods=["GET", "POST"])
def prediction():

    if "farmer_id" not in session:
        return redirect("/login")

    prediction = None

    if request.method == "POST":

        try:

            crop = request.form.get("crop")
            month = int(request.form.get("month"))
            season = request.form.get("season")
            temperature = float(
                request.form.get("temperature")
            )
            rainfall = float(
                request.form.get("rainfall")
            )

            if month < 1 or month > 12:
                raise ValueError

            if temperature < 0 or rainfall < 0:
                raise ValueError

            prediction = predict_crop_price(
                crop,
                month,
                season,
                temperature,
                rainfall
            )

        except (ValueError, TypeError, KeyError):

            prediction = "Please enter valid crop details."

    return render_template(
        "prediction.html",
        prediction=prediction
    )


# --------------------------------
# CROP SELLING RECOMMENDATION
# --------------------------------

@app.route("/recommendation", methods=["GET", "POST"])
def recommendation():

    if "farmer_id" not in session:
        return redirect("/login")

    recommendation = None

    if request.method == "POST":

        try:

            crop = request.form.get("crop")
            month = int(request.form.get("month"))
            season = request.form.get("season")
            temperature = float(
                request.form.get("temperature")
            )
            rainfall = float(
                request.form.get("rainfall")
            )

            if month < 1 or month > 12:
                raise ValueError

            if temperature < 0 or rainfall < 0:
                raise ValueError

            price = predict_crop_price(
                crop,
                month,
                season,
                temperature,
                rainfall
            )

            recommendation = (
                f"Predicted price: Rs. {price} per kg. "
            )

            if price >= 30:
                recommendation += (
                    "The sample model suggests considering selling."
                )
            else:
                recommendation += (
                    "The sample model suggests monitoring the price."
                )

            recommendation += (
                " This is a demo prediction, not live market advice."
            )

        except (ValueError, TypeError, KeyError):

            recommendation = "Please enter valid crop details."

    return render_template(
        "recommendation.html",
        recommendation=recommendation
    )


# --------------------------------
# WEATHER ANALYSIS
# --------------------------------

@app.route("/weather", methods=["GET", "POST"])
def weather():

    if "farmer_id" not in session:
        return redirect("/login")

    weather = None

    if request.method == "POST":

        location = request.form.get("location")
        season = request.form.get("season")

        temperature = request.form.get("temperature")
        rainfall = request.form.get("rainfall")

        weather = (
            f"Weather analysis for {location} during {season}. "
        )

        try:

            if temperature and rainfall:

                temperature = float(temperature)
                rainfall = float(rainfall)

                if temperature < 0 or rainfall < 0:
                    raise ValueError

                if temperature > 35:
                    weather += "High temperature detected. "

                if rainfall < 10:
                    weather += "Low rainfall detected. "

                if temperature <= 35 and rainfall >= 10:
                    weather += "Weather conditions appear moderate. "

            weather += (
                "This is a demo analysis, not a live weather forecast."
            )

        except ValueError:

            weather = "Please enter valid weather details."

    return render_template(
        "weather.html",
        weather=weather
    )


# --------------------------------
# VISUALIZATION
# --------------------------------

@app.route("/visualization")
def visualization():

    if "farmer_id" not in session:
        return redirect("/login")

    return render_template("visualization.html")


# --------------------------------
# ALERTS
# --------------------------------

@app.route("/alerts")
def alerts():

    if "farmer_id" not in session:
        return redirect("/login")

    return render_template("alerts.html")


# --------------------------------
# LOGOUT
# --------------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# --------------------------------
# DISPLAY REGISTERED ROUTES
# --------------------------------

if __name__ == "__main__":

    print("Registered Routes:")
    print(app.url_map)

    app.run(
    debug=False,
    use_reloader=False,
    host="0.0.0.0",
    port=5002
)