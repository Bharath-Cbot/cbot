import os
import tempfile

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from config import Config
from utils.loader import process_document
from utils.chatbot import get_answer
# from utils.helper import ensure_directories

# ensure_directories()
app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = Config.UPLOAD_FOLDER

# Create folders if they don't exist
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.VECTOR_DB_PATH, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------------------------------------
# LOAD DOCUMENT
# ---------------------------------------------------------

@app.route("/load-document", methods=["POST"])
def load_document():

    try:

        # -------------------------
        # Option 1 : Upload File
        # -------------------------

        if "file" in request.files:

            file = request.files["file"]

            if file.filename == "":
                return jsonify({
                    "status": "error",
                    "message": "No file selected."
                }), 400

            filename = secure_filename(file.filename)

            save_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            file.save(save_path)

            message = process_document(save_path)

            return jsonify({
                "status": "success",
                "message": message
            })

        # -------------------------
        # JSON DATA
        # -------------------------

        data = request.get_json()

        if not data:
            return jsonify({
                "status": "error",
                "message": "No input received."
            }), 400

        # -------------------------
        # Option 2 : Absolute Path
        # -------------------------

        if "path" in data:

            path = data["path"]

            if not os.path.exists(path):

                return jsonify({
                    "status": "error",
                    "message": "Absolute path not found."
                }), 400

            message = process_document(path)

            return jsonify({
                "status": "success",
                "message": message
            })

        # -------------------------
        # Option 3 : Google Drive URL
        # -------------------------

        if "url" in data:

            url = data["url"]

            if "drive.google.com" not in url:

                return jsonify({
                    "status": "error",
                    "message": "Invalid Google Drive URL."
                }), 400

            import requests

            try:

                # file_id = url.split("/d/")[1].split("/")[0]
                if "url" in data and data["url"].strip():
                    url = data["url"]

                    if "/d/" not in url:
                        return jsonify({"status":"error","message":"Invalid Google Drive URL"})

                    file_id = url.split("/d/")[1].split("/")[0]

                download_url = (
                    f"https://drive.google.com/uc?id={file_id}"
                )

                response = requests.get(download_url)

                if response.status_code != 200:

                    return jsonify({
                        "status": "error",
                        "message": "The given URL is restricted."
                    }), 400

                temp = tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".pdf"
                )

                temp.write(response.content)
                temp.close()

                message = process_document(temp.name)

                return jsonify({
                    "status": "success",
                    "message": message
                })

            except Exception:

                return jsonify({
                    "status": "error",
                    "message": "Unable to access Google Drive file."
                }), 400

        return jsonify({
            "status": "error",
            "message": "Please provide Upload / URL / Path."
        }), 400

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# ---------------------------------------------------------
# CHAT
# ---------------------------------------------------------

@app.route("/chat", methods=["POST"])
def chat():

    try:

        data = request.get_json()

        if not data:

            return jsonify({
                "status": "error",
                "message": "Question is required."
            }), 400

        question = data.get("question")

        if not question:

            return jsonify({
                "status": "error",
                "message": "Question cannot be empty."
            }), 400

        answer = get_answer(question)

        return jsonify({
            "status": "success",
            "answer": answer
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# ---------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------

@app.route("/health")
def health():

    return jsonify({
        "status": "running"
    })


# ---------------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )