from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from traffic_simulator import get_traffic_data, get_street_traffic_signals, CITIES, get_weather_data, get_emergency_alerts, predict_traffic_flow
from database import user_db
import json
import time
import random
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "your_secret_key_here"  # Change this to a secure key

# Random module is available for use in routes

# City-specific street data for traffic maps
CITY_STREETS = {
    "Mumbai": {
        "intersections": 
            {"name": "Marine Drive & Chowpatty", "position": "top: 20%; left: 15%;", "streets": "Marine Drive & Chowpatty"},
            {"name": "Bandra & Linking Rd", "position": "top: 45%; left: 45%;", "streets": "Bandra & Linking Rd"},
            {"name": "Andheri & Juhu", "position": "top: 70%; left: 75%;", "streets": "Andheri & Juhu"},
            {"name": "Worli & Sea Face", "position": "top: 20%; left: 45%;", "streets": "Worli & Sea Face"},
            {"name": "Powai & IIT", "position": "top: 70%; left: 15%;", "streets": "Powai & IIT"}
        ]
    },
    "Delhi": {
        "intersections": [
            {"name": "Connaught Place & CP", "position": "top: 20%; left: 15%;", "streets": "Connaught Place & CP"},
            {"name": "India Gate & Rajpath", "position": "top: 45%; left: 45%;", "streets": "India Gate & Rajpath"},
            {"name": "Chandni Chowk & Red Fort", "position": "top: 70%; left: 75%;", "streets": "Chandni Chowk & Red Fort"},
            {"name": "Lajpat Nagar & Ring Rd", "position": "top: 20%; left: 45%;", "streets": "Lajpat Nagar & Ring Rd"},
            {"name": "Karol Bagh & Paharganj", "position": "top: 70%; left: 15%;", "streets": "Karol Bagh & Paharganj"}
        ]
    },
    "Bengaluru": {
        "intersections": [
            {"name": "MG Road & Brigade", "position": "top: 20%; left: 15%;", "streets": "MG Road & Brigade"},
            {"name": "Koramangala & 5th Block", "position": "top: 45%; left: 45%;", "streets": "Koramangala & 5th Block"},
            {"name": "Whitefield & ITPL", "position": "top: 70%; left: 75%;", "streets": "Whitefield & ITPL"},
            {"name": "Indiranagar & 100ft Rd", "position": "top: 20%; left: 45%;", "streets": "Indiranagar & 100ft Rd"},
            {"name": "Electronic City & Phase 1", "position": "top: 70%; left: 15%;", "streets": "Electronic City & Phase 1"}
        ]
    },
    "Chennai": {
        "intersections": [
            {"name": "Marina Beach & Kamarajar", "position": "top: 20%; left: 15%;", "streets": "Marina Beach & Kamarajar"},
            {"name": "T. Nagar & Pondy Bazaar", "position": "top: 45%; left: 45%;", "streets": "T. Nagar & Pondy Bazaar"},
            {"name": "Anna Nagar & Roundtana", "position": "top: 70%; left: 75%;", "streets": "Anna Nagar & Roundtana"},
            {"name": "Mylapore & Luz Church", "position": "top: 20%; left: 45%;", "streets": "Mylapore & Luz Church"},
            {"name": "Adyar & Besant Nagar", "position": "top: 70%; left: 15%;", "streets": "Adyar & Besant Nagar"}
        ]
    },
    "Pune": {
        "intersections": [
            {"name": "Shivajinagar & FC Road", "position": "top: 20%; left: 15%;", "streets": "Shivajinagar & FC Road"},
            {"name": "Koregaon Park & North Main", "position": "top: 45%; left: 45%;", "streets": "Koregaon Park & North Main"},
            {"name": "Hinjewadi & IT Park", "position": "top: 70%; left: 75%;", "streets": "Hinjewadi & IT Park"},
            {"name": "Baner & Balewadi", "position": "top: 20%; left: 45%;", "streets": "Baner & Balewadi"},
            {"name": "Kothrud & Karve Rd", "position": "top: 70%; left: 15%;", "streets": "Kothrud & Karve Rd"}
        ]
    },
    "Hyderabad": {
        "intersections": [
            {"name": "Charminar & Laad Bazaar", "position": "top: 20%; left: 15%;", "streets": "Charminar & Laad Bazaar"},
            {"name": "HITEC City & Cyberabad", "position": "top: 45%; left: 45%;", "streets": "HITEC City & Cyberabad"},
            {"name": "Banjara Hills & Road No 1", "position": "top: 70%; left: 75%;", "streets": "Banjara Hills & Road No 1"},
            {"name": "Secunderabad & Clock Tower", "position": "top: 20%; left: 45%;", "streets": "Secunderabad & Clock Tower"},
            {"name": "Gachibowli & Financial Dist", "position": "top: 70%; left: 15%;", "streets": "Gachibowli & Financial Dist"}
        ]
    },
    "Kolkata": {
        "intersections": [
            {"name": "Howrah Bridge & Strand", "position": "top: 20%; left: 15%;", "streets": "Howrah Bridge & Strand"},
            {"name": "Park Street & Camac St", "position": "top: 45%; left: 45%;", "streets": "Park Street & Camac St"},
            {"name": "Salt Lake & Sector 5", "position": "top: 70%; left: 75%;", "streets": "Salt Lake & Sector 5"},
            {"name": "New Market & Lindsay St", "position": "top: 20%; left: 45%;", "streets": "New Market & Lindsay St"},
            {"name": "Ballygunge & Gariahat", "position": "top: 70%; left: 15%;", "streets": "Ballygunge & Gariahat"}
        ]
    }
}

# Database-based user management
# Users are now stored in SQLite database

# In-memory data storage for analytics
TRAFFIC_HISTORY = {}
EMERGENCY_VEHICLES = []

# Traffic management system (RL components removed)

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        # Authenticate using database
        auth_result = user_db.authenticate_user(username, password)
        
        if auth_result["success"]:
            session["username"] = username
            session["user_id"] = auth_result["user_id"]
            return redirect(url_for("index"))
        else:
            error = auth_result["message"]
    
    return render_template("login.html", error=error)

# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    success = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        # Create user in database
        result = user_db.create_user(username, password)
        
        if result["success"]:
            success = result["message"]
        else:
            error = result["message"]
    
    return render_template("signup.html", error=error, success=success)

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))

# ---------------- HOME / CITY SELECTION ----------------
@app.route("/", methods=["GET", "POST"])
def index():
    # Redirect to login if user not logged in
    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        selected_city = request.form.get("city", "")
        if not selected_city:
            return render_template("index.html", cities=CITIES.keys() if CITIES else [], error="Please select a city")
        
        try:
            # Get street-wise traffic data
            traffic_data = get_street_traffic_signals(selected_city)
            
            # Ensure traffic_data is a dictionary
            if not isinstance(traffic_data, dict):
                traffic_data = {"Error": "Invalid traffic data format"}
            
            # Store traffic history for analytics
            if selected_city not in TRAFFIC_HISTORY:
                TRAFFIC_HISTORY[selected_city] = []
            
            TRAFFIC_HISTORY[selected_city].append({
                'timestamp': datetime.now().isoformat(),
                'data': traffic_data
            })
            
            # Keep only last 100 records
            if len(TRAFFIC_HISTORY[selected_city]) > 100:
                TRAFFIC_HISTORY[selected_city] = TRAFFIC_HISTORY[selected_city][-100:]
            
            # Get city-specific street data for map display
            city_streets = CITY_STREETS.get(selected_city, CITY_STREETS["Mumbai"])  # Default to Mumbai if city not found
            
            return render_template("dashboard.html", 
                                 traffic=traffic_data, 
                                 city=selected_city,
                                 city_streets=city_streets)
        except Exception as e:
            # Get city-specific street data even for error case
            city_streets = CITY_STREETS.get(selected_city, CITY_STREETS["Mumbai"])
            return render_template("dashboard.html", 
                                 traffic={"Error": f"Failed to load traffic data: {str(e)}"}, 
                                 city=selected_city,
                                 city_streets=city_streets)

    return render_template("index.html", cities=CITIES.keys() if CITIES else [])

# ---------------- STATIC PAGES ----------------
@app.route("/about")
def about():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template("about.html")

@app.route("/analytics")
def analytics_page():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template("analytics.html")

# RL Lab page removed - no longer needed

# ---------------- API ENDPOINTS ----------------
@app.route("/api/traffic/<city>")
def api_traffic(city):
    """API endpoint for real-time traffic data"""
    traffic_data = get_traffic_data(city)
    return jsonify(traffic_data)

@app.route("/api/analytics/<city>")
def api_analytics(city):
    """API endpoint for traffic analytics"""
    if city not in TRAFFIC_HISTORY:
        return jsonify({"error": "No historical data available"})
    
    history = TRAFFIC_HISTORY[city]
    if not history:
        return jsonify({"error": "No data available"})
    
    # Calculate analytics
    speeds = [float(h['data'].get('Current Speed', '0 km/h').replace(' km/h', '')) for h in history if 'Current Speed' in h['data']]
    avg_speed = sum(speeds) / len(speeds) if speeds else 0
    
    # Traffic trend analysis
    recent_speeds = speeds[-10:] if len(speeds) >= 10 else speeds
    trend = "stable"
    if len(recent_speeds) >= 2:
        if recent_speeds[-1] > recent_speeds[0] * 1.1:
            trend = "improving"
        elif recent_speeds[-1] < recent_speeds[0] * 0.9:
            trend = "worsening"
    
    return jsonify({
        "average_speed": round(avg_speed, 2),
        "trend": trend,
        "data_points": len(history),
        "last_update": history[-1]['timestamp'] if history else None
    })

@app.route("/api/emergency")
def api_emergency():
    """API endpoint for emergency vehicle detection"""
    return jsonify({
        "emergency_vehicles": EMERGENCY_VEHICLES,
        "total_active": len(EMERGENCY_VEHICLES)
    })

@app.route("/api/predict/<city>")
def api_predict(city):
    """API endpoint for traffic predictions"""
    prediction = predict_traffic_flow(city)
    return jsonify(prediction)

@app.route("/api/weather/<city>")
def api_weather(city):
    """API endpoint for weather data"""
    weather = get_weather_data(city)
    return jsonify(weather)

# RL endpoints removed - no longer needed

# ---------------- USER MANAGEMENT ENDPOINTS ----------------
@app.route("/api/users/stats")
def api_user_stats():
    """API endpoint to get user database statistics"""
    try:
        stats = user_db.get_user_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route("/api/users/list")
def api_users_list():
    """API endpoint to get all users (admin only)"""
    try:
        if "username" not in session or session["username"] != "admin":
            return jsonify({"status": "error", "message": "Admin access required"})
        
        users = user_db.get_all_users()
        return jsonify({"status": "success", "users": users})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route("/api/users/change-password", methods=["POST"])
def api_change_password():
    """API endpoint to change user password"""
    try:
        if "username" not in session:
            return jsonify({"status": "error", "message": "Login required"})
        
        data = request.get_json()
        old_password = data.get("old_password")
        new_password = data.get("new_password")
        
        if not old_password or not new_password:
            return jsonify({"status": "error", "message": "Old and new passwords required"})
        
        result = user_db.update_user_password(session["username"], old_password, new_password)
        return jsonify(result)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route("/api/users/profile")
def api_user_profile():
    """API endpoint to get current user profile"""
    try:
        if "user_id" not in session:
            return jsonify({"status": "error", "message": "Login required"})
        
        user = user_db.get_user_by_id(session["user_id"])
        if user:
            return jsonify({"status": "success", "user": user})
        else:
            return jsonify({"status": "error", "message": "User not found"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route("/api/users/create", methods=["POST"])
def api_create_user():
    """API endpoint to create new user (admin only)"""
    try:
        if "username" not in session or session["username"] != "admin":
            return jsonify({"status": "error", "message": "Admin access required"})
        
        data = request.get_json()
        username = data.get("username")
        password = data.get("password")
        
        if not username or not password:
            return jsonify({"status": "error", "message": "Username and password required"})
        
        result = user_db.create_user(username, password)
        return jsonify(result)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin")
def admin_dashboard():
    """Admin dashboard for user management"""
    if "username" not in session or session["username"] != "admin":
        return redirect(url_for("login"))
    
    return render_template("admin.html")

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
