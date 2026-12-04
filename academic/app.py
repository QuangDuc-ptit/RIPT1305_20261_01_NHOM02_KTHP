import os
from datetime import datetime, timezone

import pymysql
from pymysql.cursors import DictCursor
from dotenv import load_dotenv
from flask import Flask, jsonify, request

load_dotenv()

app = Flask(__name__)


def get_db():
    """Open a TLS-verified connection to the Academic TiDB database."""
    required = ("TIDB_HOST", "TIDB_PORT", "TIDB_USER", "TIDB_PASSWORD", "TIDB_CA")
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError("Missing TiDB configuration: " + ", ".join(missing))

    try:
        port = int(os.environ["TIDB_PORT"])
    except ValueError as error:
        raise RuntimeError("TIDB_PORT must be an integer") from error

    return pymysql.connect(
        host=os.environ["TIDB_HOST"],
        port=port,
        user=os.environ["TIDB_USER"],
        password=os.environ["TIDB_PASSWORD"],
        database="academic_db",
        charset="utf8mb4",
        cursorclass=DictCursor,
        ssl_ca=os.environ["TIDB_CA"],
        ssl_verify_cert=True,
        ssl_verify_identity=True,
        connect_timeout=20,
        autocommit=False,
    )


def parse_timestamp(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).replace(tzinfo=None)


def student_to_dict(student):
    updated_at = student["updated_at"]
    if isinstance(updated_at, datetime):
        if updated_at.tzinfo is None:
            updated_at = updated_at.replace(tzinfo=timezone.utc)
        updated_at = updated_at.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

    return {
        "mssv": student["mssv"],
        "full_name": student["full_name"],
        "email": student["email"],
        "class": student["class"],
        "status": student["status"],
        "updated_at": updated_at,
    }


def database_error_response(message="Database operation failed"):
    app.logger.exception("Academic database operation failed")
    return jsonify({"error": message}), 500


@app.route("/students", methods=["GET"])
def get_students():
    updated_after = request.args.get("updated_after")
    if updated_after is not None:
        try:
            timestamp = parse_timestamp(updated_after)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid updated_after timestamp"}), 400

    try:
        connection = get_db()
    except Exception:
        return database_error_response("Database connection failed")

    try:
        with connection.cursor() as cursor:
            if updated_after is not None:
                cursor.execute(
                    "SELECT * FROM students WHERE updated_at > %s ORDER BY updated_at, mssv",
                    (timestamp,),
                )
            else:
                cursor.execute("SELECT * FROM students ORDER BY mssv")
            students = cursor.fetchall()
        return jsonify([student_to_dict(student) for student in students]), 200
    except Exception:
        connection.rollback()
        return database_error_response()
    finally:
        connection.close()


@app.route("/students/<mssv>", methods=["GET"])
def get_student(mssv):
    try:
        connection = get_db()
    except Exception:
        return database_error_response("Database connection failed")

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM students WHERE mssv = %s", (mssv,))
            student = cursor.fetchone()
        if student is None:
            return jsonify({"error": "Student not found"}), 404
        return jsonify(student_to_dict(student)), 200
    except Exception:
        connection.rollback()
        return database_error_response()
    finally:
        connection.close()


@app.route("/students/<mssv>", methods=["PUT"])
def update_student(mssv):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    allowed_fields = ("full_name", "email", "class", "status")
    updates = {field: data[field].strip() for field in allowed_fields if field in data and isinstance(data[field], str)}
    if len(updates) != sum(field in data for field in allowed_fields):
        return jsonify({"error": "Updatable fields must be strings"}), 400
    if not updates:
        return jsonify({"error": "No valid fields to update"}), 400
    if any(not value for value in updates.values()):
        return jsonify({"error": "Updatable fields must be non-empty strings"}), 400

    try:
        connection = get_db()
    except Exception:
        return database_error_response("Database connection failed")

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT mssv FROM students WHERE mssv = %s", (mssv,))
            if cursor.fetchone() is None:
                return jsonify({"error": "Student not found"}), 404

            updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            set_clause = ", ".join(f"`{field}` = %s" for field in updates)
            values = [*updates.values(), updated_at, mssv]
            cursor.execute(
                f"UPDATE students SET {set_clause}, updated_at = %s WHERE mssv = %s",
                values,
            )
            cursor.execute("SELECT * FROM students WHERE mssv = %s", (mssv,))
            updated_student = cursor.fetchone()
        connection.commit()
        return jsonify(student_to_dict(updated_student)), 200
    except pymysql.err.IntegrityError:
        connection.rollback()
        return jsonify({"error": "Email already exists"}), 400
    except Exception:
        connection.rollback()
        return database_error_response()
    finally:
        connection.close()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
