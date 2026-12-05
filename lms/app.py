import os
import re
import mysql.connector
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
from flask import Flask, jsonify, request
from database import get_connection

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

app = Flask(__name__)
API_KEY = os.environ["LMS_API_KEY"]
SIMULATE_DOWN = False

def success(data, status=200):
    return jsonify({
        "ok": True,
        "data": data
    }), status


def error(code, message, status):
    return jsonify({
        "ok": False,
        "error": {
            "code": code,
            "message": message
        }
    }), status


@app.route("/", methods=["GET"])
def home():
    return success({
        "system": "LMS",
        "status": "running"
    })


@app.route("/users/<mssv>", methods=["GET"])
def get_user(mssv):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM lms_users WHERE mssv = %s",
            (mssv,)
        )

        student = cursor.fetchone()

        if student is None:
            return error(
                "NOT_FOUND",
                "Khong tim thay sinh vien",
                404
            )

        student["updated_at"] = student["updated_at"].isoformat()

        return success(student)

    finally:
        cursor.close()
        conn.close()


@app.route("/users/<mssv>", methods=["PUT"])
def upsert_user(mssv):

    if not API_KEY or request.headers.get("X-API-Key") != API_KEY:
        return error(
            "UNAUTHORIZED",
            "API Key khong hop le",
            401
        )

    data = request.get_json(silent=True)

    fields = {
        "mssv": 20,
        "full_name": 100,
        "email": 255,
        "class": 50,
        "status": 8,
        "updated_at": 19
    }

    if not isinstance(data, dict):
        return error(
            "VALIDATION_ERROR", "JSON khong hop le", 400
        )

    for field, limit in fields.items():
        value = data.get(field)

        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value) > limit
        ):
            return error(
                "VALIDATION_ERROR",
                f"Truong {field} khong hop le",
                400
            )

    if data["mssv"] != mssv:
        return error(
            "VALIDATION_ERROR",
            "MSSV URL khong khop JSON",
            400
        )

    if data["status"] not in ("ACTIVE", "INACTIVE"):
        return error(
            "VALIDATION_ERROR",
            "Status khong hop le",
            400
        )

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]
    ):
        return error(
            "VALIDATION_ERROR",
            "Email khong hop le",
            400
        )

    try:
        updated_at = datetime.strptime(
            data["updated_at"], "%Y-%m-%dT%H:%M:%S"
        )

        if updated_at.isoformat() != data["updated_at"]:
            raise ValueError

    except ValueError:
        return error(
            "VALIDATION_ERROR",
            "updated_at khong hop le",
            400
        )

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT mssv FROM lms_users
            WHERE mssv = %s FOR UPDATE
        """, (mssv,))

        existed = cursor.fetchone() is not None

        cursor.execute("""
            INSERT INTO lms_users
            (mssv, full_name, email, class,
             status, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s)
            AS new
            ON DUPLICATE KEY UPDATE
                full_name = new.full_name,
                email = new.email,
                class = new.class,
                status = new.status,
                updated_at = new.updated_at
        """, (
            mssv,
            data["full_name"],
            data["email"],
            data["class"],
            data["status"],
            updated_at
        ))

        cursor.execute(
            "SELECT * FROM lms_users WHERE mssv = %s",
            (mssv,)
        )

        student = cursor.fetchone()
        student["updated_at"] = student["updated_at"].isoformat()

        conn.commit()

        return success(student, 200 if existed else 201)

    except mysql.connector.Error:
        conn.rollback()
        return error(
            "INTERNAL_ERROR",
            "Khong the luu du lieu",
            500
        )

    finally:
        cursor.close()
        conn.close()
@app.route("/admin/simulate_down", methods=["POST"])
def simulate_down():
    global SIMULATE_DOWN

    if not API_KEY or request.headers.get("X-API-Key") != API_KEY:
        return error(
            "UNAUTHORIZED",
            "API Key khong hop le",
            401
        )

    data = request.get_json(silent=True)

    if (
        not isinstance(data, dict)
        or not isinstance(data.get("down"), bool)
    ):
        return error(
            "VALIDATION_ERROR",
            "Truong down phai la boolean",
            400
        )

    SIMULATE_DOWN = data["down"]

    return success({
        "down": SIMULATE_DOWN
    })


@app.before_request
def check_system_status():
    if SIMULATE_DOWN and request.endpoint in (
        "get_user", "upsert_user"
    ):
        return error(
            "SERVICE_UNAVAILABLE",
            "LMS unavailable",
            503
        )

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("LMS_PORT", "5002")),
        debug=False
    )