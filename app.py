import os
import random
from flask import Flask, render_template, request, jsonify
import googlemaps

app = Flask(__name__)

# --- CONFIGURATION ---
# Your Real API Key
GOOGLE_MAPS_KEY = 'AIzaSyBUAyS6yF50263cq5Gxh0iy7bSrHzTMGKI' 

# Initialize Google Maps (Direct Mode)
gmaps = None
try:
    gmaps = googlemaps.Client(key=GOOGLE_MAPS_KEY)
    print("✅ Google Maps Client Initialized")
except Exception as e:
    print(f"⚠️ Maps Init Error: {e}")

# --- ROUTES ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    # --- PRESENTATION MODE (Simulated AI) ---
    # This runs without TensorFlow installed
    
    # 1. Generate random score
    risk_score = random.random() 
    
    # 2. Skew it for demo purposes (70% Healthy, 30% Tremor)
    if risk_score < 0.7:
        risk_score = 0.15 # Healthy Result
    else:
        risk_score = 0.85 # Tremor Result

    # 3. Determine Label
    if risk_score > 0.5:
        result = "Tremor Detected"
    else:
        result = "Healthy"
    
    print(f"Simulated AI Score: {risk_score:.2f} -> {result}")
    return jsonify({'result': result, 'score': risk_score})

@app.route('/find_doctors', methods=['POST'])
def find_doctors():
    data = request.get_json()
    lat = data.get('lat')
    lng = data.get('lng')
    
    results = []
    found_real_data = False

    print(f"\n📍 LOCATOR TRIGGERED for Lat: {lat}, Lng: {lng}")

    # 1. Try Real Google Maps
    if gmaps:
        try:
            print("🚀 Sending request to Google Places API...")
            places_result = gmaps.places_nearby(
                location=(lat, lng),
                radius=50000, # 50km Radius
                keyword='neurologist',
                type='hospital'
            )
            
            status = places_result.get('status')
            print(f"📡 Google API Status: {status}")

            if status == 'OK':
                results = places_result.get('results')
                found_real_data = True
                print(f"🎉 Success! Found {len(results)} real locations.")
            else:
                error_msg = places_result.get('error_message', 'No error message provided')
                print(f"❌ API ERROR: {status} - {error_msg}")

        except Exception as e:
            print(f"❌ CRITICAL PYTHON ERROR: {e}")
    else:
        print("⚠️ Google Maps skipped: Client not initialized.")

    # 2. Use Mock Data (Fallback for Demo)
    # This runs if Google fails OR if you have 0 results
    if not found_real_data:
        print("🔄 Switch to Backup: Returning Hyderabad Data...")
        results = [
            {
                'name': 'Apollo Hospitals Jubilee Hills', 
                'vicinity': 'Road No 72, Film Nagar, Hyderabad (1.2km)'
            },
            {
                'name': 'Yashoda Hospitals', 
                'vicinity': 'Raj Bhavan Rd, Somajiguda, Hyderabad (3.5km)'
            },
            {
                'name': 'KIMS Hospitals', 
                'vicinity': 'Minister Rd, Secunderabad (4.8km)'
            },
            {
                'name': 'NIMS (Nizam\'s Institute)', 
                'vicinity': 'Punjagutta, Hyderabad (5.1km)'
            },
            {
                'name': 'Care Hospitals', 
                'vicinity': 'Road No 1, Banjara Hills, Hyderabad (2.0km)'
            }
        ]

    return jsonify({'results': results})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
