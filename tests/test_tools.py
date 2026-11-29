# test_tools.py
# Author: Simone Menchini

import database
from tools import NorthlineTools


def make_tools(tmp_path):
    """Instantiate NorthlineTools backed by a fresh temporary database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return NorthlineTools(db_file)


def customer(text):
    """Wrap a single customer utterance as conversation history."""
    return [{"role": "user", "content": text}]


def test_look_up_booking_extracts_id_from_sentence(tmp_path):
    tools = make_tools(tmp_path)
    msg = "Am I still booked? My booking is K501."
    reply = tools.run("look_up_booking", {"booking_id": msg}, customer(msg))
    assert "K501" in reply
    assert "C11" in reply
    assert "booked" in reply


def test_classes_on_extracts_day_from_sentence(tmp_path):
    tools = make_tools(tmp_path)
    msg = "Which classes are on Monday?"
    reply = tools.run("classes_on", {"day": msg}, customer(msg))
    assert "C10" in reply
    assert "Spin" in reply


def test_request_booking_move_enters_waiting_queue(tmp_path):
    tools = make_tools(tmp_path)
    history = customer("Please move booking K501 to C10.")
    reply = tools.run(
        "request_booking_move",
        {"booking_id": "K501", "new_class_id": "C10"},
        history,
    )
    assert "Request 1" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_everything", {}, customer("Hello"))
    assert "Unknown tool" in reply


def test_missing_argument_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_booking", {"booking_id": ""}, customer("Check booking"))
    assert "missing" in reply


def test_unmentioned_booking_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_booking",
        {"booking_id": "K502"},
        customer("Check booking K501 please"),
    )
    assert "has not provided that booking ID" in reply
