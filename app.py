"""Task API with a small web page. Tasks are kept in memory and reset on restart."""
from itertools import count
from threading import Lock

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException


def validate(data, partial=False):
    """Return an error message, or None if the task data is valid."""
    if not isinstance(data, dict):
        return "Request body must be a JSON object"
    if partial and not ({"title", "done"} & data.keys()):
        return "Provide 'title' or 'done'"
    if not partial or "title" in data:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            return "'title' must be a non-empty string"
    if "done" in data and not isinstance(data["done"], bool):
        return "'done' must be true or false"
    return None


def create_app():
    app = Flask(__name__)
    tasks = {}
    ids = count(1)
    lock = Lock()

    @app.errorhandler(HTTPException)
    def http_error(err):
        return jsonify(error=err.description), err.code

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/api/tasks")
    def list_tasks():
        with lock:
            return jsonify(list(tasks.values()))

    @app.post("/api/tasks")
    def create_task():
        data = request.get_json()
        if error := validate(data):
            return jsonify(error=error), 400
        with lock:
            task = {
                "id": next(ids),
                "title": data["title"].strip(),
                "done": data.get("done", False),
            }
            tasks[task["id"]] = task
            return jsonify(task), 201

    @app.get("/api/tasks/<int:task_id>")
    def get_task(task_id):
        with lock:
            if task_id not in tasks:
                return jsonify(error="Task not found"), 404
            return jsonify(tasks[task_id])

    @app.patch("/api/tasks/<int:task_id>")
    def update_task(task_id):
        data = request.get_json()
        if error := validate(data, partial=True):
            return jsonify(error=error), 400
        with lock:
            if task_id not in tasks:
                return jsonify(error="Task not found"), 404
            task = tasks[task_id]
            if "title" in data:
                task["title"] = data["title"].strip()
            if "done" in data:
                task["done"] = data["done"]
            return jsonify(task)

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        with lock:
            if tasks.pop(task_id, None) is None:
                return jsonify(error="Task not found"), 404
        return "", 204

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
