import json
from datetime import datetime, timezone
from pathlib import Path

DB_FILE = Path("db/drafts.json")


def save_user_draft(
    user_id: str,
    raw_email: str,
    ai_draft: str,
    user_draft: str
):
    record = {
        "user_id": user_id,
        "raw_email": raw_email,
        "ai_draft": ai_draft,
        "user_draft": user_draft,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    print(
    "[Personalization] Saving user draft:",
    {
        "user_id": user_id,
        "raw_email": raw_email,   
        "draft":ai_draft,
        "user_edit": user_draft
    }
    )
    try:
        with DB_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = []

    data.append(record)

    with DB_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


