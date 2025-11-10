import os
import json
from datetime import datetime
from typing import Dict, List, Optional
import firebase_admin
from firebase_admin import credentials, firestore
from dotenv import load_dotenv

load_dotenv()


class FirebaseService:
    """Service for interacting with Firebase Firestore"""

    def __init__(self):
        self.db = None
        self.initialize_firebase()

    def initialize_firebase(self):
        """Initialize Firebase Admin SDK"""
        try:
            # Check if Firebase is already initialized
            if not firebase_admin._apps:
                # Option 1: Use service account key file
                firebase_creds_path = os.getenv("FIREBASE_CREDENTIALS_PATH")

                # Option 2: Use service account JSON from environment variable
                firebase_creds_json = os.getenv("FIREBASE_CREDENTIALS_JSON")

                if firebase_creds_path and os.path.exists(firebase_creds_path):
                    cred = credentials.Certificate(firebase_creds_path)
                    firebase_admin.initialize_app(cred)
                elif firebase_creds_json:
                    cred_dict = json.loads(firebase_creds_json)
                    cred = credentials.Certificate(cred_dict)
                    firebase_admin.initialize_app(cred)
                else:
                    print("Warning: Firebase credentials not found. Running without Firebase.")
                    return

            self.db = firestore.client()
            print("Firebase initialized successfully")
        except Exception as e:
            print(f"Error initializing Firebase: {e}")
            self.db = None

    def log_request(self, client_info: Dict) -> Optional[str]:
        """
        Log client request information to Firestore

        Args:
            client_info: Dictionary containing client information

        Returns:
            Document ID if successful, None otherwise
        """
        if not self.db:
            print("Firebase not initialized, skipping log")
            return None

        try:
            # Add to requests collection
            doc_ref = self.db.collection("image_requests").add(client_info)
            print(f"Logged request with ID: {doc_ref[1].id}")
            return doc_ref[1].id
        except Exception as e:
            print(f"Error logging request to Firebase: {e}")
            return None

    def get_stats(self, limit: int = 10) -> Dict:
        """
        Get statistics about tracked requests

        Args:
            limit: Number of recent requests to return

        Returns:
            Dictionary containing statistics
        """
        if not self.db:
            return {
                "total_requests": 0,
                "recent_requests": [],
                "unique_ips": 0,
                "error": "Firebase not initialized"
            }

        try:
            # Get all requests
            requests_ref = self.db.collection("image_requests")
            docs = requests_ref.order_by(
                "timestamp", direction=firestore.Query.DESCENDING
            ).limit(limit).stream()

            recent_requests = []
            unique_ips = set()

            for doc in docs:
                data = doc.to_dict()
                recent_requests.append({
                    "id": doc.id,
                    "ip": data.get("ip_address"),
                    "browser": data.get("browser"),
                    "os": data.get("os"),
                    "device": data.get("device"),
                    "timestamp": data.get("timestamp"),
                    "is_mobile": data.get("is_mobile"),
                    "is_bot": data.get("is_bot")
                })
                unique_ips.add(data.get("ip_address"))

            # Get total count
            total_count = len(list(requests_ref.stream()))

            return {
                "total_requests": total_count,
                "recent_requests": recent_requests,
                "unique_ips": len(unique_ips)
            }
        except Exception as e:
            print(f"Error getting stats from Firebase: {e}")
            return {
                "total_requests": 0,
                "recent_requests": [],
                "unique_ips": 0,
                "error": str(e)
            }

    def get_requests_by_ip(self, ip_address: str) -> List[Dict]:
        """
        Get all requests from a specific IP address

        Args:
            ip_address: IP address to search for

        Returns:
            List of request documents
        """
        if not self.db:
            return []

        try:
            requests_ref = self.db.collection("image_requests")
            docs = requests_ref.where("ip_address", "==", ip_address).stream()

            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"Error getting requests by IP: {e}")
            return []
