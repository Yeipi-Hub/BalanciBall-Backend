import json
import os
import firebase_admin
from firebase_admin import credentials, firestore


def get_firestore_client():
    if not firebase_admin._apps:
        raw_json = os.getenv("FIREBASE_CREDENTIALS_JSON")
        if raw_json:
            cred = credentials.Certificate(json.loads(raw_json))
        else:
            cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH", "serviceAccountKey.json")
            cred = credentials.Certificate(cred_path)
        firebase_admin.initialize_app(cred)
    return firestore.client()