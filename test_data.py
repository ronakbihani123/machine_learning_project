# create_test_data.py
# Run this script to create sample prediction data for testing KNN feature

from db_config import get_mysql_connection, close_connection
from datetime import datetime, timedelta
import random

def create_test_users_and_predictions():
    """Create test users and their predictions for KNN testing"""
    
    connection = get_mysql_connection()
    if not connection:
        print("❌ Database connection failed!")
        return
    
    try:
        cursor = connection.cursor()
        
        print("\n" + "="*70)
        print("🏥 Creating Test Data for KNN Feature")
        print("="*70)
        
        # Test users data (if they don't exist)
        test_users = [
            ('John Doe', 'john@test.com', 'password123', 'user'),
            ('Jane Smith', 'jane@test.com', 'password123', 'user'),
            ('Mike Johnson', 'mike@test.com', 'password123', 'user'),
            ('Sarah Williams', 'sarah@test.com', 'password123', 'user'),
            ('David Brown', 'david@test.com', 'password123', 'user'),
        ]
        
        print("\n📝 Creating test users...")
        user_ids = []
        
        for name, email, password, role in test_users:
            try:
                # Check if user exists
                cursor.execute('SELECT id FROM users WHERE email = %s', (email,))
                existing_user = cursor.fetchone()
                
                if existing_user:
                    print(f"  ✓ User {name} already exists (ID: {existing_user[0]})")
                    user_ids.append(existing_user[0])
                else:
                    # Create user (password should be hashed in production!)
                    cursor.execute('''
                        INSERT INTO users (name, email, password, role)
                        VALUES (%s, %s, %s, %s)
                    ''', (name, email, password, role))
                    user_id = cursor.lastrowid
                    user_ids.append(user_id)
                    print(f"  ✅ Created user: {name} (ID: {user_id})")
            except Exception as e:
                print(f"  ⚠️ Error with user {name}: {e}")
        
        connection.commit()
        
        # Sample prediction data - varied health profiles
        print("\n📊 Creating test predictions...")
        
        sample_predictions = [
            # User 1 - High risk profile
            {
                'user_id': user_ids[0],
                'disease': 'Heart Disease',
                'result': 'High Risk',
                'risk_percentage': 78.5,
                'age': 55,
                'gender': 'Male',
                'bp': 145,
                'bmi': 29.5,
                'glucose': 145,
                'heartbeat': 95,
                'smoking': 'Yes',
                'exercise': 'No'
            },
            # User 2 - Low risk profile
            {
                'user_id': user_ids[1],
                'disease': 'Diabetes',
                'result': 'Low Risk',
                'risk_percentage': 25.3,
                'age': 32,
                'gender': 'Female',
                'bp': 115,
                'bmi': 22.5,
                'glucose': 88,
                'heartbeat': 68,
                'smoking': 'No',
                'exercise': 'Yes'
            },
            # User 3 - Medium risk profile
            {
                'user_id': user_ids[2],
                'disease': 'Heart Disease',
                'result': 'High Risk',
                'risk_percentage': 65.2,
                'age': 48,
                'gender': 'Male',
                'bp': 138,
                'bmi': 27.8,
                'glucose': 125,
                'heartbeat': 88,
                'smoking': 'No',
                'exercise': 'No'
            },
            # User 4 - Young healthy profile
            {
                'user_id': user_ids[3],
                'disease': 'Diabetes',
                'result': 'Low Risk',
                'risk_percentage': 18.7,
                'age': 28,
                'gender': 'Female',
                'bp': 110,
                'bmi': 21.2,
                'glucose': 82,
                'heartbeat': 65,
                'smoking': 'No',
                'exercise': 'Yes'
            },
            # User 5 - High risk, older
            {
                'user_id': user_ids[4],
                'disease': 'Chronic Kidney Disease',
                'result': 'High Risk',
                'risk_percentage': 72.4,
                'age': 62,
                'gender': 'Male',
                'bp': 152,
                'bmi': 28.9,
                'glucose': 142,
                'heartbeat': 92,
                'smoking': 'Yes',
                'exercise': 'No'
            },
            # Add more varied predictions
            {
                'user_id': user_ids[0],
                'disease': 'Diabetes',
                'result': 'High Risk',
                'risk_percentage': 68.9,
                'age': 55,
                'gender': 'Male',
                'bp': 145,
                'bmi': 29.5,
                'glucose': 148,
                'heartbeat': 95,
                'smoking': 'Yes',
                'exercise': 'No'
            },
            {
                'user_id': user_ids[1],
                'disease': 'Heart Disease',
                'result': 'Low Risk',
                'risk_percentage': 22.1,
                'age': 32,
                'gender': 'Female',
                'bp': 115,
                'bmi': 22.5,
                'glucose': 88,
                'heartbeat': 68,
                'smoking': 'No',
                'exercise': 'Yes'
            },
            {
                'user_id': user_ids[2],
                'disease': 'Liver Disease',
                'result': 'Low Risk',
                'risk_percentage': 35.6,
                'age': 48,
                'gender': 'Male',
                'bp': 138,
                'bmi': 27.8,
                'glucose': 125,
                'heartbeat': 88,
                'smoking': 'No',
                'exercise': 'No'
            },
        ]
        
        prediction_count = 0
        for pred in sample_predictions:
            try:
                cursor.execute('''
                    INSERT INTO prediction_logs 
                    (user_id, disease, result, risk_percentage, age, gender, bp, bmi, glucose, heartbeat, smoking, exercise)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ''', (
                    pred['user_id'],
                    pred['disease'],
                    pred['result'],
                    pred['risk_percentage'],
                    pred['age'],
                    pred['gender'],
                    pred['bp'],
                    pred['bmi'],
                    pred['glucose'],
                    pred['heartbeat'],
                    pred['smoking'],
                    pred['exercise']
                ))
                prediction_count += 1
                print(f"  ✅ Created prediction for User {pred['user_id']}: {pred['disease']} - {pred['result']}")
            except Exception as e:
                print(f"  ⚠️ Error creating prediction: {e}")
        
        connection.commit()
        
        # Summary
        print("\n" + "="*70)
        print("✅ Test Data Created Successfully!")
        print("="*70)
        print(f"👥 Users created/verified: {len(user_ids)}")
        print(f"📊 Predictions created: {prediction_count}")
        print("\n🔐 Test User Credentials (for login):")
        print("  Email: john@test.com, Password: password123")
        print("  Email: jane@test.com, Password: password123")
        print("  Email: mike@test.com, Password: password123")
        print("\n🎯 Next Steps:")
        print("  1. Login to your application")
        print("  2. Make at least one prediction for your account")
        print("  3. Go to: http://127.0.0.1:5000/similar-profiles")
        print("  4. Click 'Find Similar Health Profiles'")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        connection.rollback()
    finally:
        cursor.close()
        close_connection(connection)

if __name__ == "__main__":
    create_test_users_and_predictions()