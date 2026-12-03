# test_database.py
# Author: Simone Menchini

import database


def make_db(tmp_path):
    """Create a fresh temporary database populated from schema.sql."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_bookings(db_file)) == 5
    assert len(database.all_classes(db_file)) == 5


def test_find_booking_needs_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    booking = database.find_booking(db_file, "K500")
    assert booking["member"] == "Sam Ortiz"
    assert booking["class_id"] == "C10"
    assert database.find_booking(db_file, "K50") is None


def test_sql_injection_in_booking_id_is_treated_as_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_booking(db_file, "K500' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    req_num = database.add_change_request(db_file, "K501", "C10")
    assert req_num == 1
    saved = database.find_request(db_file, 1)
    assert saved["booking_id"] == "K501"
    assert saved["new_class_id"] == "C10"
    assert saved["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 1


def test_approve_updates_booking_class_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "K501", "C10")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_booking(db_file, "K501")["class_id"] == "C10"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_leaves_booking_unchanged_and_blocks_approval(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "K501", "C10")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_booking(db_file, "K501")["class_id"] == "C11"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."


def test_bookings_by_status_counts_bookings(tmp_path):
    db_file = make_db(tmp_path)
    report = database.bookings_by_status(db_file)
    assert report == [
        {"status": "booked", "bookings": 4},
        {"status": "cancelled", "bookings": 1},
    ]


def test_set_class_spots(tmp_path):
    db_file = make_db(tmp_path)
    database.set_class_spots(db_file, "C11", 8)
    assert database.find_class(db_file, "C11")["spots_left"] == 8


def test_set_class_spots_leaves_other_classes_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.set_class_spots(db_file, "C11", 8)
    assert database.find_class(db_file, "C10")["spots_left"] == 4
