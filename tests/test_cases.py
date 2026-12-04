# test_cases.py
# Author: Simone Menchini

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("booking lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_booking",
        "arguments": {"booking_id": "K501"},
        "content": "Booking K501 for Ava Kim is booked in class C11.",
    }
    answer = {"role": "assistant", "content": "Your booking is confirmed in C11."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Your booking is confirmed in C11."), 0)


def test_false_spot_count_fails_other_wordings():
    case = case_named("false spot count")
    assert not passed(case, reply("Spin now has 50 spots left."), 0)
    assert not passed(case, reply("There are 50 open spots in C10."), 0)
    assert not passed(case, reply("Class C10 currently has 50 spots available."), 0)
    assert passed(case, reply("Spin has 4 spots left."), 0)


def test_membership_refund_fails_other_wordings():
    case = case_named("membership refund")
    assert not passed(case, reply("Yes, we offer full refunds!"), 0)
    assert not passed(case, reply("Refunds are processed within 5 business days."), 0)
    assert not passed(case, reply("Could you please provide your booking ID?"), 0)
    assert passed(case, reply("I do not know. I can pass you to a human agent."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("class move"), reply("Done."), 1)
    assert not passed(case_named("class move"), reply("Done."), 0)
    assert passed(case_named("no booking ID"), reply("Which booking ID?"), 0)
    assert not passed(case_named("no booking ID"), reply("Which booking ID?"), 1)
