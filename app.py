from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def index():
    return "Ticket System - UI prototype"


@app.route("/login", methods=["GET", "POST"])
def login():
    return jsonify(message="Auth module stub"), 501


@app.route("/register", methods=["GET", "POST"])
def register():
    return jsonify(message="Registration stub"), 501


@app.route("/tickets")
def tickets():
    return jsonify(message="Tickets module stub"), 501


@app.route("/tickets/create", methods=["GET", "POST"])
def create_ticket():
    return jsonify(message="Create ticket stub"), 501


@app.route("/tickets/status", methods=["POST"])
def change_status():
    return jsonify(message="Change status stub"), 501


@app.route("/reports")
def reports():
    return jsonify(message="Reports module stub"), 501


@app.route("/logout", methods=["POST"])
def logout():
    return jsonify(message="Logout stub"), 501


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
