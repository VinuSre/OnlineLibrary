# backend.py
from flask import Flask, jsonify, request, render_template
from storage import load_media, save_media, next_id

app = Flask(__name__)

# Load data at startup
media_db = load_media()


@app.route("/")
def index():
    """Serve the web frontend."""
    return render_template("index.html")


@app.get("/media")
def list_media():
    """List all media, optionally filter by category."""
    category = request.args.get("category", "").strip()
    result = []

    for mid, item in media_db.items():
        # include ID explicitly in result objects
        obj = {
            "id": mid,
            "name": item.get("name", ""),
            "author": item.get("author", ""),
            "publication_date": item.get("publication_date", ""),
            "category": item.get("category", "")
        }
        if category:
            if obj["category"] == category:
                result.append(obj)
        else:
            result.append(obj)

    return jsonify(result)


@app.get("/media/search")
def search_media():
    """Search by exact name."""
    name = request.args.get("name", "").strip()
    if not name:
        return jsonify([])

    result = []
    for mid, item in media_db.items():
        if item.get("name", "") == name:
            result.append({
                "id": mid,
                "name": item.get("name", ""),
                "author": item.get("author", ""),
                "publication_date": item.get("publication_date", ""),
                "category": item.get("category", "")
            })

    return jsonify(result)


@app.get("/media/<id>")
def get_media(id):
    """Get metadata of a specific media item."""
    item = media_db.get(str(id))
    if item is None:
        return jsonify({"error": "Media not found"}), 404

    obj = {
        "id": str(id),
        "name": item.get("name", ""),
        "author": item.get("author", ""),
        "publication_date": item.get("publication_date", ""),
        "category": item.get("category", "")
    }
    return jsonify(obj)


@app.post("/media")
def create_media():
    """Create a new media item."""
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    author = data.get("author", "").strip()
    publication_date = data.get("publication_date", "").strip()
    category = data.get("category", "").strip()

    if not name or not author or not publication_date or not category:
        return jsonify({"error": "Missing fields"}), 400

    new_id = next_id(media_db)
    media_db[new_id] = {
        "name": name,
        "author": author,
        "publication_date": publication_date,
        "category": category
    }
    save_media(media_db)

    obj = {
        "id": new_id,
        "name": name,
        "author": author,
        "publication_date": publication_date,
        "category": category
    }
    return jsonify(obj), 201


@app.delete("/media/<id>")
def delete_media(id):
    """Delete a media item."""
    mid = str(id)
    if mid not in media_db:
        return jsonify({"error": "Media not found"}), 404

    del media_db[mid]
    save_media(media_db)
    return jsonify({"status": "deleted", "id": mid})


if __name__ == "__main__":
    # debug=True only for development
    app.run(host="127.0.0.1", port=5000, debug=True)