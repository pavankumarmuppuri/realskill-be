"""CLI entrypoint: python -m app.seed"""

from app.config import get_settings
from app.firebase import get_firestore_client
from app.services.seed import seed_demo_data


def main() -> None:
    settings = get_settings()
    db = get_firestore_client()
    counts = seed_demo_data(db, settings.default_org_id)
    print(f"Seeded org '{settings.default_org_id}': {counts}")


if __name__ == "__main__":
    main()
