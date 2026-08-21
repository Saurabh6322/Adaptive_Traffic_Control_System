import requests
import random
import time
from datetime import datetime, timedelta
import json

# Your TomTom API Key
API_KEY = "ZURiylAkLmnaq1iPEQ7blI2VVtg3aeEh"

# List of supported cities with their latitude and longitude
CITIES = {
    "Mumbai": "19.0760,72.8777",
    "Delhi": "28.6139,77.2090",
    "Bengaluru": "12.9716,77.5946",
    "Chennai": "13.0827,80.2707",
    "Pune": "18.5204,73.8567",
    "Hyderabad": "17.3850,78.4867",
    "Kolkata": "22.5726,88.3639"
}

# Emergency vehicle types
EMERGENCY_TYPES = ["Ambulance", "Fire Truck", "Police Car", "Emergency Response"]

# Weather conditions that affect traffic
WEATHER_CONDITIONS = ["Clear", "Rainy", "Foggy", "Stormy", "Snowy"]

def get_traffic_data(city):
    try:
        location = CITIES.get(city)
        if not location:
            return {"Error": "City not found."}

        # TomTom Traffic Flow API
        url = "https://api.tomtom.com/traffic/services/4/flowSegmentData/relative0/10/json"
        params = {
            "key": API_KEY,
            "point": location
        }
        response = requests.get(url, params=params)
        data = response.json()

        if "flowSegmentData" in data:
            segment = data["flowSegmentData"]
            current_speed = segment.get("currentSpeed", 0)
            free_flow_speed = segment.get("freeFlowSpeed", 0)
            confidence = segment.get("confidence", 1.0)

            # Determine traffic light status based on speed ratio
            ratio = current_speed / free_flow_speed if free_flow_speed > 0 else 0
            if ratio < 0.4:
                status_color = "red"
            elif ratio < 0.7:
                status_color = "yellow"
            else:
                status_color = "green"

            return {
                "City": city,
                "Current Speed": f"{current_speed} km/h",
                "Free Flow Speed": f"{free_flow_speed} km/h",
                "Confidence": confidence,
                "Status": status_color
            }
        else:
            return {"Error": "No real-time data available for this city."}

    except Exception as e:
        return {"Error": str(e)}

def get_street_traffic_signals(city):
    """Get street-wise traffic signal statuses for a city"""
    try:
        # Get base traffic data
        base_traffic = get_traffic_data(city)
        if "Error" in base_traffic:
            return base_traffic
        
        # City-specific street data with individual signal statuses
        city_streets = {
            "Mumbai": {
                "intersections": [
                    {"name": "Marine Drive & Chowpatty", "streets": "Marine Drive & Chowpatty", "status": "green", "wait_time": "2 min", "vehicle_count": 45},
                    {"name": "Bandra & Linking Rd", "streets": "Bandra & Linking Rd", "status": "yellow", "wait_time": "4 min", "vehicle_count": 78},
                    {"name": "Andheri & Juhu", "streets": "Andheri & Juhu", "status": "red", "wait_time": "6 min", "vehicle_count": 120},
                    {"name": "Worli & Sea Face", "streets": "Worli & Sea Face", "status": "green", "wait_time": "1 min", "vehicle_count": 32},
                    {"name": "Powai & IIT", "streets": "Powai & IIT", "status": "yellow", "wait_time": "3 min", "vehicle_count": 65}
                ]
            },
            "Delhi": {
                "intersections": [
                    {"name": "Connaught Place & CP", "streets": "Connaught Place & CP", "status": "red", "wait_time": "8 min", "vehicle_count": 150},
                    {"name": "India Gate & Rajpath", "streets": "India Gate & Rajpath", "status": "green", "wait_time": "2 min", "vehicle_count": 28},
                    {"name": "Chandni Chowk & Red Fort", "streets": "Chandni Chowk & Red Fort", "status": "red", "wait_time": "10 min", "vehicle_count": 180},
                    {"name": "Lajpat Nagar & Ring Rd", "streets": "Lajpat Nagar & Ring Rd", "status": "yellow", "wait_time": "5 min", "vehicle_count": 95},
                    {"name": "Karol Bagh & Paharganj", "streets": "Karol Bagh & Paharganj", "status": "green", "wait_time": "1 min", "vehicle_count": 40}
                ]
            },
            "Bengaluru": {
                "intersections": [
                    {"name": "MG Road & Brigade", "streets": "MG Road & Brigade", "status": "yellow", "wait_time": "4 min", "vehicle_count": 85},
                    {"name": "Koramangala & 5th Block", "streets": "Koramangala & 5th Block", "status": "green", "wait_time": "2 min", "vehicle_count": 55},
                    {"name": "Whitefield & ITPL", "streets": "Whitefield & ITPL", "status": "red", "wait_time": "7 min", "vehicle_count": 140},
                    {"name": "Indiranagar & 100ft Rd", "streets": "Indiranagar & 100ft Rd", "status": "yellow", "wait_time": "3 min", "vehicle_count": 70},
                    {"name": "Electronic City & Phase 1", "streets": "Electronic City & Phase 1", "status": "green", "wait_time": "1 min", "vehicle_count": 35}
                ]
            },
            "Chennai": {
                "intersections": [
                    {"name": "Marina Beach & Kamarajar", "streets": "Marina Beach & Kamarajar", "status": "green", "wait_time": "2 min", "vehicle_count": 50},
                    {"name": "T. Nagar & Pondy Bazaar", "streets": "T. Nagar & Pondy Bazaar", "status": "red", "wait_time": "6 min", "vehicle_count": 110},
                    {"name": "Anna Nagar & Roundtana", "streets": "Anna Nagar & Roundtana", "status": "yellow", "wait_time": "4 min", "vehicle_count": 75},
                    {"name": "Mylapore & Luz Church", "streets": "Mylapore & Luz Church", "status": "green", "wait_time": "1 min", "vehicle_count": 30},
                    {"name": "Adyar & Besant Nagar", "streets": "Adyar & Besant Nagar", "status": "yellow", "wait_time": "3 min", "vehicle_count": 60}
                ]
            },
            "Pune": {
                "intersections": [
                    {"name": "Shivajinagar & FC Road", "streets": "Shivajinagar & FC Road", "status": "green", "wait_time": "2 min", "vehicle_count": 45},
                    {"name": "Koregaon Park & North Main", "streets": "Koregaon Park & North Main", "status": "yellow", "wait_time": "4 min", "vehicle_count": 80},
                    {"name": "Hinjewadi & IT Park", "streets": "Hinjewadi & IT Park", "status": "red", "wait_time": "8 min", "vehicle_count": 160},
                    {"name": "Baner & Balewadi", "streets": "Baner & Balewadi", "status": "green", "wait_time": "1 min", "vehicle_count": 25},
                    {"name": "Kothrud & Karve Rd", "streets": "Kothrud & Karve Rd", "status": "yellow", "wait_time": "3 min", "vehicle_count": 70}
                ]
            },
            "Hyderabad": {
                "intersections": [
                    {"name": "Charminar & Laad Bazaar", "streets": "Charminar & Laad Bazaar", "status": "red", "wait_time": "9 min", "vehicle_count": 170},
                    {"name": "HITEC City & Cyberabad", "streets": "HITEC City & Cyberabad", "status": "green", "wait_time": "2 min", "vehicle_count": 40},
                    {"name": "Banjara Hills & Road No 1", "streets": "Banjara Hills & Road No 1", "status": "yellow", "wait_time": "4 min", "vehicle_count": 85},
                    {"name": "Secunderabad & Clock Tower", "streets": "Secunderabad & Clock Tower", "status": "red", "wait_time": "6 min", "vehicle_count": 120},
                    {"name": "Gachibowli & Financial Dist", "streets": "Gachibowli & Financial Dist", "status": "green", "wait_time": "1 min", "vehicle_count": 35}
                ]
            },
            "Kolkata": {
                "intersections": [
                    {"name": "Howrah Bridge & Strand", "streets": "Howrah Bridge & Strand", "status": "red", "wait_time": "12 min", "vehicle_count": 200},
                    {"name": "Park Street & Camac St", "streets": "Park Street & Camac St", "status": "yellow", "wait_time": "5 min", "vehicle_count": 90},
                    {"name": "Salt Lake & Sector 5", "streets": "Salt Lake & Sector 5", "status": "green", "wait_time": "2 min", "vehicle_count": 45},
                    {"name": "New Market & Lindsay St", "streets": "New Market & Lindsay St", "status": "red", "wait_time": "8 min", "vehicle_count": 140},
                    {"name": "Ballygunge & Gariahat", "streets": "Ballygunge & Gariahat", "status": "yellow", "wait_time": "4 min", "vehicle_count": 75}
                ]
            }
        }
        
        # Get city-specific street data
        streets_data = city_streets.get(city, city_streets["Mumbai"])
        
        # Add overall city status based on the most congested intersection
        red_count = sum(1 for intersection in streets_data["intersections"] if intersection["status"] == "red")
        yellow_count = sum(1 for intersection in streets_data["intersections"] if intersection["status"] == "yellow")
        
        if red_count >= 2:
            overall_status = "red"
        elif yellow_count >= 2 or red_count >= 1:
            overall_status = "yellow"
        else:
            overall_status = "green"
        
        return {
            "City": city,
            "Current Speed": base_traffic.get("Current Speed", "0 km/h"),
            "Free Flow Speed": base_traffic.get("Free Flow Speed", "60 km/h"),
            "Confidence": base_traffic.get("Confidence", 0.8),
            "Status": overall_status,
            "Street_Signals": streets_data["intersections"],
            "Traffic_Summary": {
                "Red_Signals": red_count,
                "Yellow_Signals": yellow_count,
                "Green_Signals": len(streets_data["intersections"]) - red_count - yellow_count,
                "Total_Intersections": len(streets_data["intersections"]),
                "Average_Wait_Time": sum(int(intersection["wait_time"].split()[0]) for intersection in streets_data["intersections"]) * 60 / len(streets_data["intersections"])
            }
        }
        
    except Exception as e:
        return {"Error": str(e)}

def get_weather_data(city):
    """Simulate weather data that affects traffic"""
    try:
        # Simulate weather API call
        weather_condition = random.choice(WEATHER_CONDITIONS)
        
        # Weather impact on traffic
        impact_multiplier = {
            "Clear": 1.0,
            "Rainy": 0.7,
            "Foggy": 0.5,
            "Stormy": 0.3,
            "Snowy": 0.2
        }
        
        return {
            "condition": weather_condition,
            "temperature": random.randint(15, 35),
            "humidity": random.randint(30, 90),
            "visibility": random.randint(1, 10),
            "wind_speed": random.randint(5, 25),
            "traffic_impact": impact_multiplier[weather_condition],
            "road_conditions": "Wet" if weather_condition in ["Rainy", "Stormy", "Snowy"] else "Dry"
        }
    except Exception as e:
        return {"Error": str(e)}

def get_emergency_alerts():
    """Simulate emergency vehicle detection"""
    try:
        # Simulate random emergency vehicle detection
        if random.random() < 0.1:  # 10% chance of emergency
            emergency_type = random.choice(EMERGENCY_TYPES)
            return {
                "active": True,
                "type": emergency_type,
                "location": f"Intersection {random.randint(1, 10)}",
                "priority": "HIGH",
                "estimated_arrival": random.randint(30, 120),
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {"active": False}
    except Exception as e:
        return {"Error": str(e)}

def predict_traffic_flow(city):
    """AI-powered traffic prediction"""
    try:
        # Simulate ML prediction based on historical data
        current_hour = datetime.now().hour
        
        # Peak hours simulation
        if 7 <= current_hour <= 9 or 17 <= current_hour <= 19:
            congestion_level = "HIGH"
            predicted_speed = random.randint(15, 25)
        elif 10 <= current_hour <= 16:
            congestion_level = "MODERATE"
            predicted_speed = random.randint(25, 40)
        else:
            congestion_level = "LOW"
            predicted_speed = random.randint(40, 60)
        
        # Predict next 2 hours
        predictions = []
        for i in range(12):  # 12 x 10-minute intervals
            future_hour = (current_hour + (i * 10) // 60) % 24
            if 7 <= future_hour <= 9 or 17 <= future_hour <= 19:
                pred_speed = random.randint(15, 30)
            else:
                pred_speed = random.randint(30, 55)
            
            predictions.append({
                "time": (datetime.now() + timedelta(minutes=i*10)).strftime("%H:%M"),
                "predicted_speed": pred_speed,
                "confidence": random.uniform(0.7, 0.95)
            })
        
        return {
            "city": city,
            "current_congestion": congestion_level,
            "predicted_speed": predicted_speed,
            "peak_hours": "5:30 PM - 7:00 PM",
            "recommendations": [
                "Consider alternative routes",
                "Use public transportation",
                "Adjust departure time"
            ],
            "hourly_predictions": predictions,
            "ai_confidence": random.uniform(0.8, 0.95)
        }
    except Exception as e:
        return {"Error": str(e)}

def get_smart_routing_suggestions(city, destination):
    """AI-powered routing suggestions"""
    try:
        routes = [
            {
                "route_id": 1,
                "name": "Fastest Route",
                "duration": random.randint(15, 45),
                "distance": random.randint(5, 20),
                "traffic_level": "MODERATE",
                "fuel_efficiency": random.uniform(0.7, 0.9)
            },
            {
                "route_id": 2,
                "name": "Eco-Friendly Route",
                "duration": random.randint(20, 50),
                "distance": random.randint(8, 25),
                "traffic_level": "LOW",
                "fuel_efficiency": random.uniform(0.8, 0.95)
            },
            {
                "route_id": 3,
                "name": "Scenic Route",
                "duration": random.randint(25, 60),
                "distance": random.randint(10, 30),
                "traffic_level": "LOW",
                "fuel_efficiency": random.uniform(0.6, 0.8)
            }
        ]
        
        return {
            "origin": city,
            "destination": destination,
            "routes": routes,
            "recommended_route": routes[0]["route_id"],
            "ai_optimization": "Enabled"
        }
    except Exception as e:
        return {"Error": str(e)}

def get_traffic_analytics(city):
    """Advanced traffic analytics"""
    try:
        # Simulate comprehensive analytics
        analytics = {
            "city": city,
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "average_speed": random.randint(20, 50),
                "congestion_index": random.uniform(0.2, 0.8),
                "efficiency_score": random.uniform(0.6, 0.95),
                "safety_rating": random.uniform(0.7, 0.9)
            },
            "trends": {
                "speed_trend": random.choice(["improving", "stable", "declining"]),
                "congestion_trend": random.choice(["increasing", "stable", "decreasing"]),
                "peak_hours": ["7:00-9:00 AM", "5:00-7:00 PM"]
            },
            "recommendations": [
                "Implement smart traffic lights",
                "Add bike lanes",
                "Optimize signal timing",
                "Consider carpool lanes"
            ]
        }
        
        return analytics
    except Exception as e:
        return {"Error": str(e)}
