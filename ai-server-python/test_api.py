import urllib.request
import json

# Humari API ka URL
url = 'http://127.0.0.1:5000/predict_crop'

# Jo data hum app se bhejenge
data = {
    "soil_type": 1,
    "ph_level": 7.1,
    "temperature": 29.0,
    "rainfall": 82.0
}

print("AI dimaag se fasal pooch rahe hain...")

try:
    # Data ko JSON format mein pack karna
    json_data = json.dumps(data).encode('utf-8')
    
    # API ko POST request bhejna
    req = urllib.request.Request(url, data=json_data, headers={'Content-Type': 'application/json'})
    response = urllib.request.urlopen(req)
    
    # AI ka jawab padhna
    result = json.loads(response.read().decode('utf-8'))
    print("\n✅ AI Ka Jawab (Response):")
    print(result)

except Exception as e:
    print("\n❌ Error aaya:", e)