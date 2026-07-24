"""
Seeds MongoDB with:
  - one operator user (username: operator / password: operator123)
  - three cameras
  - a handful of sample violations for the dashboard to have data to show

Run from backend/ directory (so app.* imports resolve):
    cd backend && python ../database/seed_scripts/seed_mock_violations.py
"""

import asyncio
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from motor.motor_asyncio import AsyncIOMotorClient

from app.config.settings import get_settings
from app.services.auth_service.password_service import hash_password


async def seed() -> None:
    settings = get_settings()
    client = AsyncIOMotorClient(settings.MONGO_URI)
    db = client[settings.MONGO_DB_NAME]

    # --- Operator user ---
    await db.users.update_one(
        {"username": "operator"},
        {
            "$set": {
                "user_id": str(uuid.uuid4()),
                "username": "operator",
                "email": "operator@example.com",
                "hashed_password": hash_password("operator123"),
                "role": "operator",
                "is_active": True,
                "created_at": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )
    print("Seeded operator user (operator / operator123)")

    # --- Cameras ---
    cameras = [
        {"camera_id": "camera-01", "name": "Assembly Line - Entrance", "location": "Building A, Floor 1"},
        {"camera_id": "camera-02", "name": "Warehouse Loading Bay", "location": "Building B, Ground Floor"},
        {"camera_id": "camera-03", "name": "Welding Station", "location": "Building A, Floor 2"},
    ]
    for cam in cameras:
        await db.cameras.update_one(
            {"camera_id": cam["camera_id"]},
            {
                "$set": {
                    **cam,
                    "status": "online",
                    "last_heartbeat": datetime.now(timezone.utc),
                }
            },
            upsert=True,
        )
    print(f"Seeded {len(cameras)} cameras")

    # --- Sample violations (spread over the last 5 days) ---
    now = datetime.now(timezone.utc)
    sample_types = [
        ("No Hard Hat", "high"),
        ("No Vest", "medium"),
        ("No Gloves", "low"),
        ("Fall Detected", "high"),
    ]
    count = 0
    for day_offset in range(5):
        for i, (vtype, severity) in enumerate(sample_types):
            ts = now - timedelta(days=day_offset, hours=i * 2)
            doc = {
                "violation_id": str(uuid.uuid4()),
                "schema_version": "1.0",
                "camera_id": cameras[i % len(cameras)]["camera_id"],
                "camera_name": cameras[i % len(cameras)]["name"],
                "timestamp": ts,
                "violation_type": vtype,
                "detected_classes": ["Person", vtype],
                "confidence": 0.85 + (i * 0.03),
                "severity": severity,
                "bounding_boxes": [],
                "image_path": None,
                "status": "open" if day_offset == 0 else "resolved",
                "acknowledged_by": None,
                "acknowledged_at": None,
                "remarks": None,
                "created_at": ts,
                "updated_at": ts,
            }
            await db.violations.insert_one(doc)
            count += 1
    print(f"Seeded {count} sample violations")

    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
