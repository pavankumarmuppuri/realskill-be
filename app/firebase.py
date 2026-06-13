import json
from functools import lru_cache

import firebase_admin
from firebase_admin import auth, credentials, firestore

from app.config import get_settings


@lru_cache
def init_firebase() -> None:
    if firebase_admin._apps:
        return

    settings = get_settings()

    if settings.firebase_service_account_json:
        service_account = json.loads(settings.firebase_service_account_json)
        cred = credentials.Certificate(service_account)
    elif settings.google_application_credentials:
        cred = credentials.Certificate(settings.google_application_credentials)
    else:
        cred = credentials.ApplicationDefault()

    firebase_admin.initialize_app(
        cred,
        {"projectId": settings.firebase_project_id},
    )


def get_firestore_client() -> firestore.Client:
    init_firebase()
    return firestore.client()


def get_auth_client():
    init_firebase()
    return auth
