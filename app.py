# app.py — site pages + video API

import os
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from video_downloader_backend import get_video_info, download_video

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)

os.makedirs("downloads", exist_ok=True)

# -------- Pages --------
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")

@app.route("/about", methods=["GET"])
def about():
    return render_template("about.html")

@app.route("/privacy", methods=["GET"])
def privacy():
    return render_template("privacy.html")

@app.route("/terms", methods=["GET"])
def terms():
    return render_template("terms.html")

@app.route("/dmca", methods=["GET"])
def dmca():
    return render_template("dmca.html")

@app.route("/disclaimer", methods=["GET"])
def disclaimer():
    return render_template("disclaimer.html")

@app.route("/cookies", methods=["GET"])
def cookies():
    return render_template("cookies.html")

@app.route("/tools", methods=["GET"])
def tools():
    if os.path.exists(os.path.join(app.template_folder, "tools.html")):
        return render_template("tools.html")
    return render_template("about.html")

# -------- APIs --------
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})

@app.route("/api/info", methods=["POST"])
def api_info():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not url.startswith(("http://", "https://")):
        return jsonify({"error": "Please provide a valid URL"}), 400
    try:
        info = get_video_info(url)
        return jsonify({"success": True, "info": info})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/download", methods=["POST"])
def api_download():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not url.startswith(("http://", "https://")):
        return jsonify({"error": "Please provide a valid URL"}), 400
    try:
        path, filename = download_video(url)
        return send_file(path, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# -------- Proper 404 --------
@app.errorhandler(404)
def not_found(_):
    if os.path.exists(os.path.join(app.template_folder, "404.html")):
        return render_template("404.html"), 404
    return "404 Not Found", 404

if __name__ == "__main__":
    print("🚀 Open http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
