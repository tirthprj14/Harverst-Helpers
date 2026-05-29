import schedule
import time
import requests
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, messaging

# ==========================================
# CONFIGURATION
# ==========================================
WEATHER_API_KEY = "245eb45fd721432893e53740262805"
CITY = "Patan"

LARAVEL_TOKENS_URL = "http://10.105.135.1:8000/api/get-all-tokens"
LARAVEL_SAVE_ALERT_URL = "http://10.105.135.1:8000/api/save-auto-alert"

# ==========================================
# 1. Firebase Setup
# ==========================================
print("Firebase initialize ho raha hai...")

cred = credentials.Certificate("firebase_key.json")

if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

# ==========================================
# 2. Notification Function
# ==========================================
def fetch_tokens_and_send_alert(title, message):

    print(f"[{datetime.now()}] Alert bheja ja raha hai: {title}")

    try:
        response = requests.get(LARAVEL_TOKENS_URL)

        data = response.json()

        if data.get('status') == 'success':

            tokens = data.get('tokens', [])

            if len(tokens) == 0:
                print("❌ Database mein koi FCM token nahi mila.")
                return

            # Firebase Notification
            message_obj = messaging.MulticastMessage(
                notification=messaging.Notification(
                    title=title,
                    body=message,
                ),
                tokens=tokens,
            )

            # Send Notification
            response_fcm = messaging.send_each_for_multicast(message_obj)

            print(f"✅ Success! {response_fcm.success_count} users ko alert bhej diya.")

            # Save Alert in Laravel
            if response_fcm.success_count > 0:

                try:
                    alert_data = {
                        "title": title,
                        "message": message
                    }

                    save_res = requests.post(
                        LARAVEL_SAVE_ALERT_URL,
                        json=alert_data
                    )

                    save_json = save_res.json()

                    if save_json.get('status') == 'success':
                        print("💾 Alert Admin Panel mein save ho gaya!")
                    else:
                        print("⚠️ Save issue:", save_res.text)

                except Exception as db_err:
                    print(f"❌ Laravel Save Error: {db_err}")

    except Exception as e:
        print(f"❌ Notification Error: {e}")

# ==========================================
# 3. Weather Check Logic
# ==========================================
def check_weather_and_alert():

    print(f"\n[{datetime.now()}] Mausam check ho raha hai...")

    try:

        url = f"http://api.weatherapi.com/v1/forecast.json?key={WEATHER_API_KEY}&q={CITY}&days=1"

        response = requests.get(url)

        weather_data = response.json()

        # API Error Check
        if 'error' in weather_data:
            print(f"❌ Weather API Error: {weather_data['error']['message']}")
            return

        # Correct Parsing
        forecast_list = weather_data['forecast']['forecastday']

        today_data = forecast_list[0]['day']

        max_temp = float(today_data['maxtemp_c'])
        total_precip = float(today_data['totalprecip_mm'])
        max_wind = float(today_data['maxwind_kph'])

        print(
            f"📊 Aaj ka Mausam:\n"
            f"🌡 Temp: {max_temp}°C\n"
            f"🌧 Rain: {total_precip} mm\n"
            f"💨 Wind: {max_wind} km/h"
        )

        # ======================================
        # AI RULES
        # ======================================

        if total_precip > 20.0:

            fetch_tokens_and_send_alert(
                "⛈️ Bhari Barish Alert",
                f"{CITY} mein {total_precip}mm barish ho sakti hai. Fasal dhak lein."
            )

        elif max_temp > 38.0:

            fetch_tokens_and_send_alert(
                "🔥 Heatwave Alert",
                f"Tapman {max_temp}°C tak ja sakta hai. Khet mein pani dein."
            )

        elif max_wind > 30.0:

            fetch_tokens_and_send_alert(
                "🌪️ Tez Hawa Alert",
                f"{max_wind} km/h ki tez hawa chal sakti hai. Spray aaj na karein."
            )

        else:
            print("✅ Mausam normal hai. Koi khatra nahi.")

    except Exception as e:
        print(f"❌ Weather Fetch Error: {e}")

# ==========================================
# 4. Scheduler
# ==========================================
schedule.every().day.at("06:00").do(check_weather_and_alert)

print("🤖 Python Automation Script Ready!")

# Initial Test Run
check_weather_and_alert()

# Infinite Loop
while True:
    schedule.run_pending()
    time.sleep(60)