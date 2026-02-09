from flask import Flask, render_template, request, jsonify
from datetime import date
import os
from dotenv import load_dotenv
from scheduler import TravelScheduler

load_dotenv()

app = Flask(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
WEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

scheduler = TravelScheduler(GEMINI_API_KEY, WEATHER_API_KEY)


@app.route("/")
def home():
    return render_template("index.html")


# -------- Plan Trip --------
@app.route("/plan", methods=["GET", "POST"])
def plan():
    itinerary = None

    if request.method == "POST":
        destination = request.form["destination"].strip()
        start = request.form["start_date"]
        end = request.form["end_date"]
        preferences = request.form["preferences"]
        budget = request.form["budget"]

        if "," not in destination and " " not in destination:
            destination = f"{destination}, India"

        prompt = f"""
        Create a detailed travel itinerary for {destination} from {start} to {end}.
        Preferences: {preferences}
        Budget: {budget}

        Format the response strictly like this:

        Day 1:
        - Morning:
        - Afternoon:
        - Evening:

        Day 2:
        - Morning:
        - Afternoon:
        - Evening:
        """

        itinerary = scheduler.plan_complete_trip(
            destination, start, end, preferences, budget
        )

    return render_template("plan.html", itinerary=itinerary)


# -------- Recommendations --------
@app.route("/recommend", methods=["GET", "POST"])
def recommend():
    recos = None
    if request.method == "POST":
        recos = scheduler.get_destination_recommendations(
            request.form["prefs"],
            request.form["season"],
            request.form["budget"],
            request.form["duration"]
        )
    return render_template("recommend.html", recos=recos)


# -------- Tips --------
@app.route("/tips", methods=["GET", "POST"])
def tips():
    tips_data = None
    if request.method == "POST":
        tips_data = scheduler.get_travel_tips(
            request.form["dest"],
            request.form["style"]
        )
    return render_template("tips.html", tips=tips_data)


# -------- Optimize --------
@app.route("/optimize", methods=["GET", "POST"])
def optimize():
    optimized = None
    if request.method == "POST":
        optimized = scheduler.optimize_itinerary(
            request.form["itinerary_text"],
            request.form["feedback"]
        )
    return render_template("optimize.html", optimized=optimized)


# -------- History --------
@app.route("/history")
def history():
    history_data = scheduler.recall_travel_history()
    return render_template("history.html", history=history_data)


# -------- Weather --------
@app.route("/weather", methods=["GET", "POST"])
def weather():
    current = forecast = None
    if request.method == "POST":
        city = request.form["city"]
        country = request.form["country"]
        current = scheduler.weather_tool.get_current_weather(city, country)
        forecast = scheduler.weather_tool.get_weather_forecast(city, 3, country)
    return render_template("weather.html", current=current, forecast=forecast)
    
@app.context_processor
def utility_processor():
    def getWeatherIcon(condition):
        condition = condition.lower()
        if "sun" in condition or "clear" in condition:
            return "☀️"
        if "cloud" in condition:
            return "☁️"
        if "rain" in condition or "drizzle" in condition:
            return "🌧️"
        if "storm" in condition or "thunder" in condition:
            return "⛈️"
        if "snow" in condition:
            return "❄️"
        if "fog" in condition or "mist" in condition or "haze" in condition:
            return "🌫️"
        return "🌡️"
    return dict(getWeatherIcon=getWeatherIcon)



# -------- Chat API --------
@app.route("/chat_api", methods=["POST"])
def chat_api():
    msg = request.json["message"]
    reply = scheduler.chat_with_agent(msg)
    return jsonify({"reply": reply})


@app.route("/chat")
def chat_ui():
    return render_template("chat.html")


if __name__ == "__main__":
    app.run(debug=True)