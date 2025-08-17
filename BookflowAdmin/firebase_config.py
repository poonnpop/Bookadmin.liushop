import firebase_admin
from firebase_admin import credentials, firestore
import os
import json

# Initialize Firebase Admin SDK
def initialize_firebase():
    if not firebase_admin._apps:
        try:
            # Set environment variable for project ID
            os.environ['GOOGLE_CLOUD_PROJECT'] = 'bookstore-liu'
            # Initialize Firebase with project ID
            firebase_admin.initialize_app(options={
                'projectId': 'bookstore-liu'
            })
            print("Firebase initialized successfully")
        except Exception as e:
            print(f"Firebase initialization error: {e}")
            return None
    
    try:
        return firestore.client()
    except Exception as e:
        print(f"Error getting Firestore client: {e}")
        return None

# Firebase configuration from your project
FIREBASE_CONFIG = {
    "apiKey": "AIzaSyC7fTjK2aPqEIwaWc8G8iNpy19oZPNtCGE",
    "authDomain": "bookstore-liu.firebaseapp.com", 
    "projectId": "bookstore-liu",
    "storageBucket": "bookstore-liu.firebasestorage.app",
    "messagingSenderId": "357664897861",
    "appId": "1:357664897861:web:5ed86346aea867284e9c2c",
    "measurementId": "G-F9TZBKTSZC"
}

# Get Firestore client
def get_db():
    return initialize_firebase()