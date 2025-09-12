from __future__ import annotations
import os
from flask import Flask, render_template, request, jsonify, send_file
from io import BytesIO
from datetime import datetime

from parser import extract_any, split_into_paragraphs, SUPPORTED_EXTS

app = Flask(__name__)
app.config.update(
    MAX_CONTENT_LENGTH=25 * 1024 * 1024,  # 25MB
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret"),
)

@app.get("/")
def index():
    return render_template("index.html", supported=sorted(SUPPORTED_EXTS))

@app.post("/extract")
def extract():
    file = request.files.get("file")
    if not file or not file.filename:
        return render_template("index.html", error="No file uploaded.", text="", supported=sorted(SUPPORTED_EXTS)), 400
    try:
        ext, text = extract_any(file.filename, file.read())
    except ValueError as ve:
        return render_template("index.html", error=str(ve), text="", supported=sorted(SUPPORTED_EXTS)), 400
    except Exception as e:
        return render_template("index.html", error=f"Extraction error: {e}", text="", supported=sorted(SUPPORTED_EXTS)), 500

    paragraphs = split_into_paragraphs(text)
    return render_template("index.html", text=text, ext=ext, filename=file.filename, paragraphs=paragraphs, supported=sorted(SUPPORTED_EXTS))

@app.post("/download-txt")
def download_txt():
    text = request.form.get("text", "")
    name = request.form.get("filename", "extracted.txt")
    if not name.lower().endswith(".txt"):
        name = os.path.splitext(name)[0] + ".txt"
    buf = BytesIO(text.encode("utf-8"))
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name=name, mimetype="text/plain; charset=utf-8")

@app.get("/translate")
@app.post("/translate")
def translate_view():
    source = request.values.get("source", "")
    paragraphs = split_into_paragraphs(source)
    return render_template("translate.html", source=source, paragraphs=paragraphs)

# ---- JSON API ----
@app.post("/api/extract")
def api_extract():
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"error": "No file uploaded"}), 400
    try:
        ext, text = extract_any(file.filename, file.read())
        paragraphs = split_into_paragraphs(text)
        return jsonify({
            "filename": file.filename,
            "ext": ext,
            "text": text,
            "paragraphs": paragraphs,
        })
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        return jsonify({"error": f"Extraction error: {e}"}), 500

@app.post("/api/translate")
def api_translate():
    data = request.get_json(silent=True) or {}
    items = data.get("paragraphs", [])
    if not isinstance(items, list):
        return jsonify({"error": "paragraphs must be a list"}), 400
    resp = {
        "received": len(items),
        "done_count": sum(1 for it in items if it.get("done")),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    return jsonify(resp)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
