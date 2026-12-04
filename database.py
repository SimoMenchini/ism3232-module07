# database.py
# Author: Simone Menchini

import sqlite3


def query_all(db_file, sql, values=()):
    """Execute a SELECT statement and return all matching rows as dicts."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Execute a SELECT statement and return the first row as a dict, or None."""
    rows = query_all(db_file, sql, values)
    return rows[0] if rows else None


def change(db_file, sql, values=()):
    """Execute an INSERT or UPDATE, commit it, and return the last row ID."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Initialize all tables and seed rows from schema.sql."""
    with open("schema.sql", encoding="utf-8") as file:
        script = file.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_booking(db_file, booking_id):
    """Fetch a single booking by exact booking_id, or None."""
    return query_one(
        db_file,
        "SELECT * FROM bookings WHERE booking_id = ?",
        (booking_id,),
    )


def find_class(db_file, class_id):
    """Fetch a single class by exact class_id, or None."""
    return query_one(
        db_file,
        "SELECT * FROM classes WHERE class_id = ?",
        (class_id,),
    )


def find_classes_by_day(db_file, day):
    """Return all classes scheduled on the given day of the week."""
    return query_all(
        db_file,
        "SELECT * FROM classes WHERE LOWER(day) = LOWER(?)",
        (day,),
    )


def all_bookings(db_file):
    """Return every row in the bookings table."""
    return query_all(db_file, "SELECT * FROM bookings")


def all_classes(db_file):
    """Return every row in the classes table."""
    return query_all(db_file, "SELECT * FROM classes")


def add_change_request(db_file, booking_id, new_class_id):
    """Record a pending booking move request and return its request number."""
    return change(
        db_file,
        "INSERT INTO change_requests (booking_id, new_class_id) VALUES (?, ?)",
        (booking_id, new_class_id),
    )


def find_request(db_file, number):
    """Fetch a single change request by its numeric ID, or None."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    """Return all change requests currently waiting for staff action."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting'",
    )


def approve_request(db_file, number):
    """Apply a waiting class move to bookings and mark the request approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE bookings SET class_id = ? WHERE booking_id = ?",
        (request["new_class_id"], request["booking_id"]),
    )
    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Mark a waiting change request rejected without altering bookings."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


def bookings_by_status(db_file):
    """Return how many bookings have each status."""
    sql = (
        "SELECT status, COUNT(*) AS bookings "
        "FROM bookings GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_class_spots(db_file, class_id, spots_left):
    """Set how many spots are left in one class."""
    change(
        db_file,
        "UPDATE classes SET spots_left = ? WHERE class_id = ?",
        (spots_left, class_id),
    )


def class_ids(db_file):
    """Return all class IDs in order for dropdown choices."""
    rows = query_all(
        db_file,
        "SELECT class_id FROM classes ORDER BY class_id",
    )
    return [row["class_id"] for row in rows]


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS bookings")
    conn.execute("DROP TABLE IF EXISTS classes")
    conn.commit()
    conn.close()
    create_tables(db_file)
