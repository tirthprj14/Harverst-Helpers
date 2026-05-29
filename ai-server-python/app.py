from flask import Flask, request, jsonify
import joblib
import pandas as pd
import json
import os
import io
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

app = Flask(__name__)

# =========================
# 1. Models Load Karein
# =========================
# Crop Model
crop_model = joblib.load('crop_model.pkl')

# Disease Detection Model (CNN)
disease_model = load_model('disease_model.h5')
with open('disease_classes.json', 'r') as f:
    class_names = json.load(f)

# =========================
# 2. Crop Prediction API
# =========================
@app.route('/predict_crop', methods=['POST'])
def predict_crop():
    try:
        data = request.get_json()
        input_data = pd.DataFrame([[
            float(data['soil_type']),
            float(data['ph_level']),
            float(data['temperature']),
            float(data['rainfall'])
        ]], columns=['soil_type', 'ph_level', 'temperature', 'rainfall'])

        prediction = crop_model.predict(input_data)
        return jsonify({'status': 'success', 'recommended_crop': str(prediction[0])})

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

# =========================
# 3. Disease Detection API (New Feature)
# =========================
@app.route('/predict_disease', methods=['POST'])
def predict_disease():
    try:
        if 'file' not in request.files:
            return jsonify({'status': 'error', 'message': 'No image uploaded'})
        
        file = request.files['file']
        # Image load aur process karein
        img = image.load_img(io.BytesIO(file.read()), target_size=(64, 64))
        img_array = image.img_to_array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        
        # Prediction
        prediction = disease_model.predict(img_array)
        class_idx = np.argmax(prediction)
        result = class_names[str(class_idx)]
        
        return jsonify({'status': 'success', 'disease': result})
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

# =========================
# 4. Main Server Run
# =========================
if __name__ == '__main__':
    print("✅ Flask AI Server (Crop + Disease) Start Ho Raha Hai...")
    print("🌐 API URL: http://0.0.0.0:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)