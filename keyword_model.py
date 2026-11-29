# keyword_model.py
# Author: Simone Menchini

DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


class KeywordModel:
    """Rule-based backup model that routes simple lookup requests without Ollama."""

    def decide(self, instructions, history, tools):
        """Pick a tool call or static response from the latest message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "booking" in text or "booked" in text:
            return {
                "tool": "look_up_booking",
                "arguments": {"booking_id": last["content"]},
            }
        if "class" in text or "schedule" in text or any(d in text for d in DAYS):
            return {
                "tool": "classes_on",
                "arguments": {"day": last["content"]},
            }
        if "hello" in text or "hi" in text:
            return {
                "text": "Hello! How can I help with Northline Fitness Studio today?"
            }
        return {
            "text": (
                "I'm not sure how to help with that. "
                "I can check a class schedule or look up a booking."
            )
        }
