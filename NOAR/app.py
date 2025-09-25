from flask import Flask, render_template, redirect, url_for
import pandas as pd
import os
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

app = Flask(__name__)

# Folder containing Excel files (relative path, works on cloud)
FOLDER_PATH = os.path.join(os.path.dirname(__file__), "contracts")

# Global dictionary to store car status
car_status = {}

def check_cars():
    """Read all Excel files and update car availability"""
    global car_status
    car_status = {}

    for file in os.listdir(FOLDER_PATH):
        if file.endswith(".xlsx") or file.endswith(".xls"):
            filepath = os.path.join(FOLDER_PATH, file)
            try:
                df = pd.read_excel(filepath, header=None)
                last_reserved = df.iloc[2, 8]  # I3
                available_again = df.iloc[3, 8]  # I4

                # Ensure dates are datetime objects
                if not pd.isnull(available_again):
                    available_again_dt = pd.to_datetime(available_again)
                else:
                    available_again_dt = datetime.min

                car_status[file] = {
                    "last_reserved": last_reserved,
                    "available_again": available_again,
                    "available": datetime.now() >= available_again_dt
                }
            except Exception as e:
                car_status[file] = {"error": str(e), "available": False}

# Scheduler to run every 5 minutes
scheduler = BackgroundScheduler()
scheduler.add_job(check_cars, 'interval', minutes=5)
scheduler.start()

# Initial check
check_cars()

# Routes
@app.route("/")
def home():
    return render_template("index.html", cars=car_status)

@app.route("/refresh")
def refresh():
    check_cars()  # manually trigger the check
    return redirect(url_for("home"))

if __name__ == "__main__":
    # host="0.0.0.0" makes it accessible from outside (cloud hosting)
    app.run(host="0.0.0.0", port=5000, debug=True)
