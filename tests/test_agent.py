# test_agent.py
# Author: Simone Menchini

import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import NorthlineTools


class SilentModel:
    """Stub model that always returns None to simulate an offline LLM."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a SupportChatbot wired to NorthlineTools on a fresh test DB."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Northline", "Be helpful.", NorthlineTools(db_file), model)


def ask_for_tool(name, arguments):
    """Helper to construct a model tool-call decision dict."""
    return {"tool": name, "arguments": arguments}


def test_model_lookup_reads_from_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_booking", {"booking_id": "K501"}),
            {"text": "Your booking K501 is confirmed for class C11."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Can you check my booking K501?")
    assert "K501" in bot.history[1]["content"]
    assert "C11" in bot.history[1]["content"]


def test_hallucinated_booking_id_never_creates_request(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_booking_move",
                {"booking_id": "K501", "new_class_id": "C10"},
            ),
            {"text": "Could you share your booking ID first?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please move my booking to class C10")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_fallback_uses_keyword_model_when_primary_is_silent(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Check my booking K500")
    assert "K500" in reply
    assert "Sam Ortiz" in reply
