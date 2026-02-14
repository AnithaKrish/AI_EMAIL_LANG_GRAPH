import json
from pathlib import Path

PROFILE_DB = Path("db/user_profiles.json")

def update_user_profile(user_id, pattern):
    PROFILE_DB.parent.mkdir(parents=True, exist_ok=True)
    print("Update User Profile:", {"user_id": user_id, "pattern": pattern})
    try:
        data = json.loads(PROFILE_DB.read_text())
    except Exception:
        data = {}

    existing = data.get(user_id, {})
    existing.update(pattern)

    data[user_id] = existing
    PROFILE_DB.write_text(json.dumps(data, indent=2))


def get_user_profile(user_id):
    if not PROFILE_DB.exists():
        return {}

    try:
        data = json.loads(PROFILE_DB.read_text())
    except Exception:
        return {}

    return data.get(user_id, {})
