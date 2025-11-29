from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import pickle
import numpy as np
import os
from datetime import datetime

# Import ML libraries for KNN feature
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
import pandas as pd

# Import modules
from auth import auth_bp, login_required, admin_required, superuser_required
from admin import admin_bp
from db_config import get_mysql_connection, close_connection

# Create Flask app
app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production-make-it-random-and-long'

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')

# Load trained models and scalers
models = {}
scalers = {}
label_encoders = {}

def load_models():
    """Load ML models from models directory with correct naming"""
    global models, scalers, label_encoders
    
    print("\n" + "="*70)
    print("📄 LOADING MODELS...")
    print("="*70)
    
    # Get the directory where app.py is located
    base_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(base_dir, 'models')
    
    print(f"📂 Base directory: {base_dir}")
    print(f"📂 Models directory: {models_dir}")
    
    # Check if models directory exists
    if not os.path.exists(models_dir):
        print(f"❌ Models directory not found: {models_dir}")
        return False
    
    # List all files in the models directory
    print(f"\n📋 Files in models directory:")
    try:
        files = os.listdir(models_dir)
        for f in files:
            if f.endswith('.pkl'):
                print(f"   - {f}")
    except Exception as e:
        print(f"   Error listing files: {e}")
        return False
    
    try:
        # Map disease names to ACTUAL model file names (matching your files)
        model_files = {
            "heart_disease": "heart_disease_model.pkl",
            "liver_disease": "liver_disease_model.pkl", 
            "diabetes": "diabetes_model.pkl",
            "chronic_kidney_disease": "chronic_kidney_disease_model.pkl"
        }
        
        # Map disease names to ACTUAL scaler file names
        scaler_files = {
            "heart_disease": "heart_scaler.pkl",
            "liver_disease": "liver_scaler.pkl",
            "diabetes": "diabetes_scaler.pkl", 
            "chronic_kidney_disease": "kidney_scaler.pkl"
        }

        # Load models
        for disease, file in model_files.items():
            file_path = os.path.join(models_dir, file)
            print(f"\n🔍 Looking for model: {file_path}")
            
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'rb') as f:
                        models[disease] = pickle.load(f)
                        print(f"✅ Loaded model: {file}")
                except Exception as e:
                    print(f"❌ Error loading {file}: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"⚠️ Model file not found: {file}")

        # Load scalers - Try individual scaler files first
        for disease, file in scaler_files.items():
            file_path = os.path.join(models_dir, file)
            print(f"\n🔍 Looking for scaler: {file_path}")
            
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'rb') as f:
                        scalers[disease] = pickle.load(f)
                        print(f"✅ Loaded scaler: {file}")
                except Exception as e:
                    print(f"❌ Error loading {file}: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"⚠️ Scaler file not found: {file}")
        
        # If no individual scalers found, try loading the generic scaler.pkl for all diseases
        if len(scalers) == 0:
            generic_scaler_path = os.path.join(models_dir, 'scaler.pkl')
            print(f"\n🔍 Looking for generic scaler: {generic_scaler_path}")
            
            if os.path.exists(generic_scaler_path):
                try:
                    with open(generic_scaler_path, 'rb') as f:
                        generic_scaler = pickle.load(f)
                        # Use the same scaler for all diseases
                        for disease in models.keys():
                            scalers[disease] = generic_scaler
                        print(f"✅ Loaded generic scaler for all diseases")
                except Exception as e:
                    print(f"❌ Error loading generic scaler: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print("⚠️ No scaler files found, predictions will use unscaled features")

        # Load label encoders
        encoder_path = os.path.join(models_dir, 'label_encoders.pkl')
        print(f"\n🔍 Looking for encoders: {encoder_path}")
        
        if os.path.exists(encoder_path):
            try:
                with open(encoder_path, 'rb') as f:
                    label_encoders = pickle.load(f)
                    print("✅ Loaded label encoders")
                    print(f"   Available encoders: {list(label_encoders.keys())}")
            except Exception as e:
                print(f"❌ Error loading label encoders: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("⚠️ Label encoders not found, creating default encoders")
            # Create default label encoders
            from sklearn.preprocessing import LabelEncoder
            
            # Gender encoder
            gender_encoder = LabelEncoder()
            gender_encoder.fit(['Male', 'Female'])
            label_encoders['gender'] = gender_encoder
            
            # Smoking encoder
            smoking_encoder = LabelEncoder()
            smoking_encoder.fit(['No', 'Yes'])
            label_encoders['smoking'] = smoking_encoder
            
            # Exercise encoder
            exercise_encoder = LabelEncoder()
            exercise_encoder.fit(['No', 'Yes'])
            label_encoders['exercise'] = exercise_encoder
            
            print("✅ Created default label encoders")

        print("\n" + "="*70)
        print(f"✅ MODELS LOADED: {len(models)} models available")
        print(f"✅ SCALERS LOADED: {len(scalers)} scalers available")
        if models:
            print(f"   Available diseases: {list(models.keys())}")
        else:
            print("   ⚠️ NO MODELS LOADED!")
        print("="*70 + "\n")
        
        return len(models) > 0

    except Exception as e:
        print(f"\n❌ CRITICAL ERROR loading models: {e}")
        import traceback
        traceback.print_exc()
        return False

# Load models on startup
models_loaded = load_models()

# Disease information
DISEASE_INFO = {
    "heart_disease": {
        "name": "Heart Disease",
        "icon": "❤️",
        "description": "Conditions affecting the heart and blood vessels",
        "tips": [
            "Exercise regularly for at least 30 minutes daily",
            "Maintain a healthy diet low in saturated fats",
            "Monitor blood pressure and cholesterol levels",
            "Avoid smoking and limit alcohol consumption",
            "Manage stress through relaxation techniques"
        ]
    },
    "liver_disease": {
        "name": "Liver Disease",
        "icon": "🫀",
        "description": "Conditions affecting liver function and health",
        "tips": [
            "Avoid excessive alcohol consumption",
            "Maintain a healthy weight through diet and exercise",
            "Get vaccinated for hepatitis A and B",
            "Avoid sharing needles or personal items",
            "Eat a balanced diet rich in fruits and vegetables"
        ]
    },
    "diabetes": {
        "name": "Diabetes",
        "icon": "💉",
        "description": "Metabolic disorder affecting blood sugar regulation",
        "tips": [
            "Monitor blood sugar levels regularly",
            "Follow a balanced diet with controlled carbohydrates",
            "Exercise regularly to improve insulin sensitivity",
            "Take medications as prescribed by your doctor",
            "Maintain a healthy weight"
        ]
    },
    "chronic_kidney_disease": {
        "name": "Chronic Kidney Disease",
        "icon": "🫘",
        "description": "Progressive loss of kidney function over time",
        "tips": [
            "Stay hydrated with adequate water intake",
            "Limit sodium and protein in your diet",
            "Monitor blood pressure regularly",
            "Avoid NSAIDs and unnecessary medications",
            "Control blood sugar if diabetic"
        ]
    }
}

# Doctors database by city
DOCTORS_DATABASE = {
    "Jaipur": {
        "heart_disease": [
            {
                "name": "Dr. Ashok Patel",
                "specialization": "Cardiologist",
                "hospital": "Eternal Heart Care Centre",
                "experience": "22 years",
                "rating": 4.9,
                "phone": "+91-141-4567124",
                "consultation_fee": "₹1000"
            },
            {
                "name": "Dr. Ritu Agarwal",
                "specialization": "Cardiac Surgeon",
                "hospital": "Fortis Escorts Hospital",
                "experience": "19 years",
                "rating": 4.8,
                "phone": "+91-141-2567892",
                "consultation_fee": "₹1200"
            }
        ],
        "liver_disease": [
            {
                "name": "Dr. Sanjay Kapoor",
                "specialization": "Hepatologist",
                "hospital": "Rukmani Birla Hospital",
                "experience": "16 years",
                "rating": 4.8,
                "phone": "+91-141-2566251",
                "consultation_fee": "₹850"
            }
        ],
        "diabetes": [
            {
                "name": "Dr. Sunita Verma",
                "specialization": "Endocrinologist",
                "hospital": "SMS Hospital",
                "experience": "20 years",
                "rating": 4.9,
                "phone": "+91-141-2518121",
                "consultation_fee": "₹500"
            }
        ],
        "chronic_kidney_disease": [
            {
                "name": "Dr. Rajesh Kumar",
                "specialization": "Nephrologist",
                "hospital": "Fortis Escorts Hospital",
                "experience": "15 years",
                "rating": 4.8,
                "phone": "+91-141-2567890",
                "consultation_fee": "₹800"
            }
        ]
    }
}

# Home route - Public landing page
@app.route('/')
def home():
    return render_template('index.html')

# Dashboard route - Redirects based on role
@app.route('/dashboard')
@login_required
def dashboard():
    # Check user role and redirect accordingly
    if session.get('role') in ['admin', 'superuser']:
        return redirect(url_for('admin.dashboard'))
    
    # Regular user dashboard
    connection = get_mysql_connection()
    if not connection:
        return "Database connection failed", 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get user predictions
        cursor.execute(
            'SELECT * FROM prediction_logs WHERE user_id = %s ORDER BY created_at DESC LIMIT 10',
            (session['user_id'],)
        )
        predictions = cursor.fetchall()
        
        # Get statistics
        cursor.execute(
            'SELECT COUNT(*) as count FROM prediction_logs WHERE user_id = %s',
            (session['user_id'],)
        )
        total_predictions = cursor.fetchone()['count']
        
        cursor.execute(
            'SELECT COUNT(*) as count FROM prediction_logs WHERE user_id = %s AND result = "High Risk"',
            (session['user_id'],)
        )
        high_risk = cursor.fetchone()['count']
        
        return render_template('dashboard.html', 
                             predictions=predictions,
                             total_predictions=total_predictions,
                             high_risk=high_risk)
    except Exception as e:
        print(f"Dashboard error: {e}")
        return f"Error loading dashboard: {str(e)}", 500
    finally:
        cursor.close()
        close_connection(connection)

@app.route('/prediction')
@login_required
def prediction_form():
    return render_template('prediction.html')

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    try:
        print("\n" + "="*70)
        print("🔬 PREDICTION REQUEST RECEIVED")
        print("="*70)
        
        # Check if models are loaded
        if not models:
            print("❌ No models loaded!")
            return jsonify({
                'success': False,
                'error': "Models not loaded. Please check if model files exist in the models/ directory."
            })
        
        print(f"✅ Available models: {list(models.keys())}")
        print(f"Content-Type: {request.content_type}")
        
        # Get form data
        disease = request.form.get('disease')
        print(f"🔍 Disease requested: {disease}")
        
        # Validate disease
        if not disease:
            return jsonify({
                'success': False,
                'error': "Please select a disease type."
            })
            
        if disease not in models:
            return jsonify({
                'success': False,
                'error': f"Invalid disease selected: {disease}. Available models: {list(models.keys())}"
            })

        # Collect input features
        try:
            age = float(request.form.get('age', 0))
            bp = float(request.form.get('bp', 0))
            bmi = float(request.form.get('bmi', 0))
            glucose = float(request.form.get('glucose', 0))
            heartbeat = float(request.form.get('heartbeat', 0))
            gender = request.form.get('gender', '')
            smoking = request.form.get('smoking', '')
            exercise = request.form.get('exercise', '')
        except (ValueError, TypeError) as e:
            return jsonify({
                'success': False,
                'error': f"Invalid numeric value: {str(e)}"
            })
        
        # Validate all fields
        if not all([age, bp, bmi, glucose, heartbeat, gender, smoking, exercise]):
            return jsonify({
                'success': False,
                'error': "Missing required fields."
            })
        
        print(f"📊 Input data: Age={age}, BP={bp}, BMI={bmi}, Glucose={glucose}, HR={heartbeat}")
        print(f"📊 Categories: Gender={gender}, Smoking={smoking}, Exercise={exercise}")
        
        # Check if label encoders exist
        if not label_encoders:
            return jsonify({
                'success': False,
                'error': "Label encoders not loaded. Please check server configuration."
            })
        
        # Encode categorical variables
        try:
            gender_encoded = label_encoders['gender'].transform([gender])[0]
            smoking_encoded = label_encoders['smoking'].transform([smoking])[0]
            exercise_encoded = label_encoders['exercise'].transform([exercise])[0]
            print(f"✅ Encoded values: Gender={gender_encoded}, Smoking={smoking_encoded}, Exercise={exercise_encoded}")
        except KeyError as e:
            return jsonify({
                'success': False,
                'error': f"Invalid value for {str(e)}. Please check your selections."
            })
        except ValueError as e:
            return jsonify({
                'success': False,
                'error': f"Encoding error: {str(e)}"
            })
        
        # Create feature array (order matters - should match training data)
        features = np.array([[
            bp, age, gender_encoded, smoking_encoded, 
            exercise_encoded, bmi, glucose, heartbeat
        ]])
        
        print(f"🔢 Feature array (before scaling): {features}")
        
        # Scale features if scaler exists
        if disease in scalers:
            try:
                features = scalers[disease].transform(features)
                print(f"✅ Features scaled using {disease} scaler")
                print(f"🔢 Feature array (after scaling): {features}")
            except Exception as scale_error:
                print(f"⚠️ Scaling error: {scale_error}")
        else:
            print(f"⚠️ No scaler found for {disease}, using unscaled features")
        
        # Get model and make prediction
        model = models[disease]
        prediction = model.predict(features)[0]
        print(f"🎯 Prediction result: {prediction}")
        
        # Get probability
        probability = None
        risk_percentage = None
        try:
            proba = model.predict_proba(features)[0]
            probability = proba[1]
            risk_percentage = round(probability * 100, 2)
            print(f"📈 Risk percentage: {risk_percentage}%")
        except Exception as prob_error:
            print(f"⚠️ Probability calculation error: {prob_error}")
        
        # Determine risk level
        if prediction == 0:
            result = "Low Risk"
            result_class = "success"
            message = f"Based on the analysis, you have a low risk of {DISEASE_INFO[disease]['name']}."
            show_doctors = False
        else:
            result = "High Risk"
            result_class = "danger"
            message = f"Based on the analysis, you may be at risk of {DISEASE_INFO[disease]['name']}. Please consult a healthcare professional."
            show_doctors = True
        
        # Get disease information
        disease_data = DISEASE_INFO[disease]
        
        # Get doctors
        doctors = DOCTORS_DATABASE.get("Jaipur", {}).get(disease, [])
        
        # Save to database
        connection = get_mysql_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute('''
                    INSERT INTO prediction_logs 
                    (user_id, disease, result, risk_percentage, age, gender, bp, bmi, glucose, heartbeat, smoking, exercise)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ''', (session['user_id'], disease_data['name'], result, risk_percentage, 
                      age, gender, bp, bmi, glucose, heartbeat, smoking, exercise))
                connection.commit()
                print("✅ Prediction saved to database")
            except Exception as db_error:
                connection.rollback()
                print(f"❌ Database error: {db_error}")
            finally:
                cursor.close()
                close_connection(connection)
        
        print("="*70)
        print("✅ PREDICTION COMPLETED SUCCESSFULLY")
        print("="*70 + "\n")
        
        # Return response
        return jsonify({
            'success': True,
            'disease': disease,
            'disease_name': disease_data['name'],
            'disease_icon': disease_data['icon'],
            'result': result,
            'result_class': result_class,
            'message': message,
            'risk_percentage': risk_percentage,
            'tips': disease_data['tips'],
            'doctors': doctors if show_doctors else [],
            'show_doctors': show_doctors,
            'user_data': {
                'age': age, 'gender': gender, 'bp': bp, 'bmi': bmi,
                'glucose': glucose, 'heartbeat': heartbeat,
                'smoking': smoking, 'exercise': exercise
            }
        })
        
    except Exception as e:
        print(f"\n❌ ERROR during prediction: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f"An error occurred during prediction: {str(e)}"
        })

# History route
@app.route('/history')
@login_required
def history():
    connection = get_mysql_connection()
    if not connection:
        return "Database connection failed", 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            'SELECT * FROM prediction_logs WHERE user_id = %s ORDER BY created_at DESC',
            (session['user_id'],)
        )
        predictions = cursor.fetchall()
        
        return render_template('history.html', predictions=predictions)
        
    except Exception as e:
        print(f"History error: {e}")
        return f"Error loading history: {str(e)}", 500
    finally:
        cursor.close()
        close_connection(connection)

# ============================================================================
# KNN FEATURE: SIMILAR HEALTH PROFILES
# ============================================================================

@app.route('/similar-profiles')
@login_required
def similar_profiles():
    """Show users with similar health profiles and their risk patterns"""
    return render_template('similar_profiles.html')

@app.route('/api/find-similar-profiles', methods=['POST'])
@login_required
def find_similar_profiles():
    """
    KNN-based feature to find users with similar health metrics
    Benefits:
    - Early warning: See what diseases others with similar profiles had
    - Preventive care: Learn from similar cases
    - Personalized recommendations: Get relevant health tips
    """
    try:
        connection = get_mysql_connection()
        if not connection:
            return jsonify({'success': False, 'error': 'Database connection failed'})
        
        cursor = connection.cursor(dictionary=True)
        
        # Get current user's latest health data
        cursor.execute('''
            SELECT age, gender, bp, bmi, glucose, heartbeat, smoking, exercise
            FROM prediction_logs 
            WHERE user_id = %s 
            ORDER BY created_at DESC 
            LIMIT 1
        ''', (session['user_id'],))
        
        current_user_data = cursor.fetchone()
        
        if not current_user_data:
            close_connection(connection)
            return jsonify({
                'success': False, 
                'error': 'No health data found. Please make a prediction first.'
            })
        
        # Get all prediction logs (anonymized for privacy)
        cursor.execute('''
            SELECT 
                p.id,
                p.user_id,
                p.age, 
                p.gender, 
                p.bp, 
                p.bmi, 
                p.glucose, 
                p.heartbeat, 
                p.smoking, 
                p.exercise,
                p.disease,
                p.result,
                p.risk_percentage,
                p.created_at,
                u.name as user_name
            FROM prediction_logs p
            JOIN users u ON p.user_id = u.id
            WHERE p.user_id != %s
        ''', (session['user_id'],))
        
        all_logs = cursor.fetchall()
        close_connection(connection)
        
        if len(all_logs) < 3:
            return jsonify({
                'success': False,
                'error': 'Not enough data to find similar profiles. Need at least 3 other users.'
            })
        
        # Prepare data for KNN
        df = pd.DataFrame(all_logs)
        
        # Encode categorical variables
        df['gender_encoded'] = df['gender'].map({'Male': 1, 'Female': 0})
        df['smoking_encoded'] = df['smoking'].map({'Yes': 1, 'No': 0})
        df['exercise_encoded'] = df['exercise'].map({'Yes': 1, 'No': 0})
        
        # Select features for similarity comparison
        feature_columns = ['age', 'bp', 'bmi', 'glucose', 'heartbeat', 
                          'gender_encoded', 'smoking_encoded', 'exercise_encoded']
        
        X = df[feature_columns].values
        
        # Encode current user data
        current_user_encoded = [
            current_user_data['age'],
            current_user_data['bp'],
            current_user_data['bmi'],
            current_user_data['glucose'],
            current_user_data['heartbeat'],
            1 if current_user_data['gender'] == 'Male' else 0,
            1 if current_user_data['smoking'] == 'Yes' else 0,
            1 if current_user_data['exercise'] == 'Yes' else 0
        ]
        
        # Scale features for better KNN performance
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        current_user_scaled = scaler.transform([current_user_encoded])
        
        # Apply KNN to find 5 most similar profiles
        n_neighbors = min(5, len(X_scaled))
        knn = NearestNeighbors(n_neighbors=n_neighbors, metric='euclidean')
        knn.fit(X_scaled)
        
        distances, indices = knn.kneighbors(current_user_scaled)
        
        # Get similar profiles
        similar_profiles = []
        diseases_found = {}
        
        for idx, distance in zip(indices[0], distances[0]):
            profile = df.iloc[idx]
            
            # Calculate similarity percentage (inverse of distance, normalized)
            similarity = max(0, 100 - (distance * 10))
            similarity = min(100, similarity)
            
            similar_profiles.append({
                'user_name': profile['user_name'][:1] + '***',  # Anonymize: "J***"
                'age': int(profile['age']),
                'gender': profile['gender'],
                'bmi': round(float(profile['bmi']), 1),
                'bp': int(profile['bp']),
                'glucose': int(profile['glucose']),
                'disease': profile['disease'],
                'result': profile['result'],
                'risk_percentage': round(float(profile['risk_percentage']), 1) if profile['risk_percentage'] else None,
                'similarity': round(similarity, 1),
                'similarity_distance': round(float(distance), 2)
            })
            
            # Track disease occurrences
            disease = profile['disease']
            if disease not in diseases_found:
                diseases_found[disease] = {'count': 0, 'high_risk': 0}
            diseases_found[disease]['count'] += 1
            if profile['result'] == 'High Risk':
                diseases_found[disease]['high_risk'] += 1
        
        # Calculate risk insights
        risk_insights = []
        for disease, stats in diseases_found.items():
            risk_rate = (stats['high_risk'] / stats['count']) * 100
            risk_insights.append({
                'disease': disease,
                'occurrence_count': stats['count'],
                'high_risk_count': stats['high_risk'],
                'risk_rate': round(risk_rate, 1),
                'warning_level': 'high' if risk_rate > 60 else 'medium' if risk_rate > 30 else 'low'
            })
        
        # Sort by risk rate
        risk_insights.sort(key=lambda x: x['risk_rate'], reverse=True)
        
        # Generate personalized recommendations
        recommendations = generate_recommendations(current_user_data, risk_insights)
        
        return jsonify({
            'success': True,
            'current_profile': current_user_data,
            'similar_profiles': similar_profiles,
            'risk_insights': risk_insights,
            'recommendations': recommendations,
            'total_similar': len(similar_profiles)
        })
        
    except Exception as e:
        print(f"KNN Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})

def generate_recommendations(user_data, risk_insights):
    """Generate personalized recommendations based on similar profiles"""
    recommendations = []
    
    # BMI-based recommendations
    bmi = float(user_data['bmi'])
    if bmi > 25:
        recommendations.append({
            'category': 'Weight Management',
            'priority': 'high',
            'message': 'Your BMI is in the overweight range. Similar profiles show increased risk for heart disease and diabetes.',
            'action': 'Consider consulting a nutritionist and starting a regular exercise routine.'
        })
    elif bmi < 18.5:
        recommendations.append({
            'category': 'Weight Management',
            'priority': 'medium',
            'message': 'Your BMI is below normal range. This may affect your immune system.',
            'action': 'Consult a nutritionist for a healthy weight gain plan.'
        })
    
    # Blood pressure recommendations
    bp = float(user_data['bp'])
    if bp > 130:
        recommendations.append({
            'category': 'Blood Pressure',
            'priority': 'high',
            'message': 'Your blood pressure is elevated. Similar profiles show higher risk for heart disease.',
            'action': 'Monitor your BP daily and reduce sodium intake. Consult a cardiologist.'
        })
    elif bp < 90:
        recommendations.append({
            'category': 'Blood Pressure',
            'priority': 'medium',
            'message': 'Your blood pressure is low. This may cause dizziness or fatigue.',
            'action': 'Stay hydrated and consult your doctor if symptoms persist.'
        })
    
    # Glucose recommendations
    glucose = float(user_data['glucose'])
    if glucose > 125:
        recommendations.append({
            'category': 'Blood Sugar',
            'priority': 'high',
            'message': 'Your glucose levels are elevated. Similar profiles show increased diabetes risk.',
            'action': 'Get an HbA1c test and consult an endocrinologist for diabetes screening.'
        })
    elif glucose > 100:
        recommendations.append({
            'category': 'Blood Sugar',
            'priority': 'medium',
            'message': 'Your glucose levels are in the pre-diabetic range.',
            'action': 'Reduce sugar intake and increase physical activity. Monitor regularly.'
        })
    
    # Lifestyle recommendations
    if user_data['smoking'] == 'Yes':
        recommendations.append({
            'category': 'Smoking Cessation',
            'priority': 'critical',
            'message': 'Smoking significantly increases your disease risk across all categories.',
            'action': 'Join a smoking cessation program immediately. Similar profiles show 3x higher risk.'
        })
    
    if user_data['exercise'] == 'No':
        recommendations.append({
            'category': 'Physical Activity',
            'priority': 'medium',
            'message': 'Lack of exercise increases risk for multiple diseases.',
            'action': 'Start with 30 minutes of moderate exercise 5 days a week.'
        })
    
    # Heart rate recommendations
    heartbeat = float(user_data['heartbeat'])
    if heartbeat > 100:
        recommendations.append({
            'category': 'Heart Rate',
            'priority': 'medium',
            'message': 'Your resting heart rate is elevated. This may indicate stress or cardiovascular issues.',
            'action': 'Practice relaxation techniques and consult a cardiologist if it persists.'
        })
    elif heartbeat < 60:
        recommendations.append({
            'category': 'Heart Rate',
            'priority': 'low',
            'message': 'Your resting heart rate is low. This is common in athletes but monitor for symptoms.',
            'action': 'If you experience dizziness or fatigue, consult your doctor.'
        })
    
    # Age-based recommendations
    age = int(user_data['age'])
    if age > 50:
        recommendations.append({
            'category': 'Preventive Screening',
            'priority': 'medium',
            'message': 'At your age, regular health screenings become more important.',
            'action': 'Schedule annual comprehensive health checkups including cardiac and metabolic panels.'
        })
    
    # Disease-specific warnings based on similar profiles
    if risk_insights:
        top_risk = risk_insights[0]
        if top_risk['risk_rate'] > 50:
            recommendations.append({
                'category': 'Screening Alert',
                'priority': 'high',
                'message': f"{top_risk['high_risk_count']} out of {top_risk['occurrence_count']} people with similar profiles had high risk for {top_risk['disease']}.",
                'action': f"Get screened for {top_risk['disease']} as a preventive measure."
            })
    
    # If no major issues found
    if not recommendations:
        recommendations.append({
            'category': 'General Health',
            'priority': 'low',
            'message': 'Your health metrics are within normal ranges!',
            'action': 'Continue maintaining a healthy lifestyle with balanced diet and regular exercise.'
        })
    
    return recommendations

# Add this route for health insights dashboard (optional enhancement)
@app.route('/health-insights')
@login_required
def health_insights():
    """Dashboard showing personalized health insights using ML"""
    return render_template('health_insights.html')

# ============================================================================
# END OF KNN FEATURE
# ============================================================================

# BMI Calculator API
@app.route('/api/calculate-bmi', methods=['POST'])
def calculate_bmi():
    data = request.json
    weight = float(data.get('weight', 0))
    height = float(data.get('height', 0))
    
    if height > 0:
        bmi = weight / ((height / 100) ** 2)
        
        if bmi < 18.5:
            category = "Underweight"
            color = "#3b82f6"
        elif 18.5 <= bmi < 25:
            category = "Normal"
            color = "#10b981"
        elif 25 <= bmi < 30:
            category = "Overweight"
            color = "#f59e0b"
        else:
            category = "Obese"
            color = "#ef4444"
            
        return jsonify({
            'bmi': round(bmi, 2),
            'category': category,
            'color': color
        })
    
    return jsonify({'error': 'Invalid input'}), 400

# Public pages
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# Run the app
if __name__ == "__main__":
    # Test MySQL connection
    test_conn = get_mysql_connection()
    if test_conn:
        print("✅ MySQL connection successful!")
        close_connection(test_conn)
    else:
        print("❌ MySQL connection failed! Check db_config.py")
    
    print("\n" + "="*70)
    print("🚀 Multi-Disease Prediction System with KNN Feature")
    print("="*70)
    print(f"📊 Loaded {len(models)} disease prediction models")
    print(f"🔍 Loaded {len(scalers)} feature scalers")
    print(f"🔑 Available diseases: {list(models.keys())}")
    print("🌐 Server running at: http://127.0.0.1:5000/")
    print("="*70)
    print("\n🔐 Default Login Credentials:")
    print("   Superuser: email='superuser@example.com', password='superuser123'")
    print("   Admin: email='admin@example.com', password='admin123'")
    print("   User: email='user@example.com', password='user123'")
    print("\n📄 Public Pages:")
    print("   Home: http://127.0.0.1:5000/")
    print("   Prediction: http://127.0.0.1:5000/prediction")
    print("   Login: http://127.0.0.1:5000/auth/login")
    print("\n🆕 NEW KNN Feature:")
    print("   Similar Profiles: http://127.0.0.1:5000/similar-profiles")
    print("   (Login required - uses K-Nearest Neighbors AI)")
    print("="*70 + "\n")
    
    if not models_loaded:
        print("⚠️ WARNING: No models loaded! Predictions will not work.")
        print("   Please ensure model files are in the 'models/' directory\n")
    
    app.run(debug=True)