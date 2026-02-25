from flask import Flask, render_template, request, jsonify
from datetime import date
import os
from dotenv import load_dotenv
from scheduler import TravelScheduler 
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER
import io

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

        destination = request.form.get("destination", "").strip()
        start = request.form.get("start_date")
        end = request.form.get("end_date")
        preferences = request.form.get("preferences", "")
        budget = request.form.get("budget", "moderate")

        # Auto attach country if single word
        if destination and "," not in destination and len(destination.split()) == 1:
            destination = f"{destination}, India"

        # 🏆 Premium AI Prompt
        premium_prompt = f"""
        Create a premium, luxury-style travel itinerary for {destination}
        from {start} to {end}.

        Travel Preferences: {preferences}
        Budget Level: {budget}

        Tone:
        - Elegant
        - Inspiring
        - Experience-focused
        - Professional travel brochure style

        Structure STRICTLY as:

        Day 1:
        Morning: Detailed and immersive description.
        Afternoon: Detailed and immersive description.
        Evening: Detailed and immersive description.

        Day 2:
        Morning:
        Afternoon:
        Evening:

        Rules:
        - No bullet points
        - No extra commentary
        - No summary at end
        - Only day-wise plan
        """

        # 🚀 Faster call (send clean structured prompt)
        itinerary = scheduler.plan_complete_trip(
            destination,
            start,
            end,
            preferences,
            budget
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

# -------- Universal Premium PDF --------
@app.route("/download-pdf", methods=["POST"])
def download_pdf():
    content = request.form.get("content", "")
    title = request.form.get("title", "Travel Document")

    if not content.strip():
        return "No content to generate PDF", 400

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=60, bottomMargin=60)
    elements = []

    styles = getSampleStyleSheet()

    # Title
    title_style = ParagraphStyle(
        'PremiumTitle',
        parent=styles['Heading1'],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1F618D"),
        fontSize=22,
        spaceAfter=20
    )
    elements.append(Paragraph(f"🌍 {title}", title_style))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.grey))
    elements.append(Spacer(1, 0.3 * inch))

    # Process itinerary day-wise
    lines = content.split("\n")
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Highlight Day headings
        if line.lower().startswith("day "):
            day_style = ParagraphStyle(
                'DayHeading',
                parent=styles['Heading2'],
                textColor=colors.HexColor("#0d6efd"),
                fontSize=16,
                spaceAfter=10,
            )
            elements.append(Paragraph(line, day_style))
        # Optional: add Morning / Afternoon / Evening subheading style
        elif any(x in line.lower() for x in ["morning", "afternoon", "evening"]):
            sub_style = ParagraphStyle(
                'SubHeading',
                parent=styles['Heading3'],
                textColor=colors.HexColor("#ff7f50"),
                fontSize=14,
                spaceAfter=6
            )
            elements.append(Paragraph(line, sub_style))
        else:
            elements.append(Paragraph(line, styles["Normal"]))
        elements.append(Spacer(1, 0.15 * inch))

    elements.append(Spacer(1, 0.3 * inch))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 0.2 * inch))

    closing = "✨ Your journey is a story waiting to be written. Travel smart. Travel bold. Create unforgettable memories."
    elements.append(Paragraph(closing, styles["Italic"]))

    doc.build(elements)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="Premium_Optimized_Itinerary.pdf",
        mimetype="application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True)