# Storage.py
import json
import os

MEDIA_FILE = "media.json"


def load_media():
    """Load media dictionary from JSON file."""
    if not os.path.exists(MEDIA_FILE):
        return {}

    try:
        with open(MEDIA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Ensure keys are strings
            return {str(k): v for k, v in data.items()}
    except (json.JSONDecodeError, OSError):
        # If file is broken, start empty
        return {}


def save_media(media):
    """Save media dictionary to JSON file."""
    with open(MEDIA_FILE, "w", encoding="utf-8") as f:
        json.dump(media, f, indent=2, ensure_ascii=False)


def next_id(media):
    """Return next free numeric ID as string."""
    if not media:
        return "1"
    # existing keys may be strings, convert to int
    ids = [int(k) for k in media.keys()]
    return str(max(ids) + 1)