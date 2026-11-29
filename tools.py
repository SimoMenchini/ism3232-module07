# tools.py
# Author: Simone Menchini

import database

WEEKDAYS = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)


class NorthlineTools:
    """Database-backed tools for Northline Fitness Studio, gated through run()."""

    def __init__(self, db_file):
        """Store the path to the SQLite database file."""
        self.db_file = db_file

    def tool_list(self):
        """Return callable tool methods exposed to the model."""
        return [
            self.classes_on,
            self.look_up_booking,
            self.request_booking_move,
            self.check_request,
        ]

    def classes_on(self, day):
        """Look up which classes are offered on a given day, their times, and spots left.

        Args:
            day: The day of the week, like Monday.
        """
        lower_text = day.lower()
        for weekday in WEEKDAYS:
            if weekday.lower() in lower_text:
                matches = database.find_classes_by_day(self.db_file, weekday)
                if not matches:
                    return f"There are no classes scheduled on {weekday}."
                parts = [
                    f"{c['class_id']} {c['name']} at {c['time']} "
                    f"({c['spots_left']} spots left)"
                    for c in matches
                ]
                return f"Classes on {weekday}: {'; '.join(parts)}."
        return "No matching day was found. Please name a day of the week, like Monday."

    def look_up_booking(self, booking_id):
        """Check the status and assigned class of one booking.

        Args:
            booking_id: The booking ID, like K501.
        """
        for token in booking_id.upper().split():
            booking = database.find_booking(self.db_file, token.strip("?.!,#"))
            if booking is not None:
                return (
                    f"Booking {booking['booking_id']} for {booking['member']} "
                    f"is {booking['status']} in class {booking['class_id']}."
                )
        return "No booking with that ID was found. Booking IDs look like K501."

    def request_booking_move(self, booking_id, new_class_id):
        """Ask staff to move an existing booking to a different class. Staff must approve it.

        Args:
            booking_id: The booking ID, like K501.
            new_class_id: The target class ID, like C10.
        """
        booking_id = booking_id.upper()
        new_class_id = new_class_id.upper()
        if database.find_booking(self.db_file, booking_id) is None:
            return "No booking with that ID was found. Booking IDs look like K501."
        if database.find_class(self.db_file, new_class_id) is None:
            return "No class with that ID was found. Class IDs look like C10."
        number = database.add_change_request(self.db_file, booking_id, new_class_id)
        return (
            f"Request {number} was sent to staff. "
            f"Booking {booking_id} has not moved to {new_class_id} yet."
        )

    def check_request(self, number):
        """Check what staff decided about one class move request.

        Args:
            number: The request number, like 1.
        """
        try:
            req = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 1."
        except OverflowError:
            return f"There is no request {number}."
        if req is None:
            return f"There is no request {number}."
        booking_id = req["booking_id"]
        if req["status"] == "waiting":
            return f"Request {number} for booking {booking_id} is waiting for staff."
        return f"Request {number} for booking {booking_id} was {req['status']}."

    def run(self, name, arguments, history):
        """Validate tool name, arguments, and user history before invoking a tool."""
        if name == "classes_on":
            day = self.clean(arguments, "day")
            if day == "":
                return "The day is missing. Ask the customer which day they want."
            return self.classes_on(day)
        if name == "look_up_booking":
            booking_id = self.clean(arguments, "booking_id")
            if booking_id == "":
                return "The booking ID is missing. Ask the customer for it."
            if not self.customer_said(history, booking_id):
                return "The customer has not provided that booking ID. Ask them for it."
            return self.look_up_booking(booking_id)
        if name == "request_booking_move":
            booking_id = self.clean(arguments, "booking_id")
            new_class_id = self.clean(arguments, "new_class_id")
            if booking_id == "" or new_class_id == "":
                return "Both the booking ID and new class ID are required."
            if not self.customer_said(history, booking_id):
                return "The customer has not provided that booking ID. Ask them for it."
            if not self.customer_said(history, new_class_id):
                return "The customer has not provided that class ID. Ask them for it."
            return self.request_booking_move(booking_id, new_class_id)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not provided that request number. "
                    "Ask them for it."
                )
            return self.check_request(number)
        return f"Unknown tool: {name}."

    def clean(self, arguments, key):
        """Extract one argument as a trimmed string, or empty string if absent."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Convert text to lowercase space-padded whole words without edge punctuation."""
        tokens = [word.strip("?.!,#") for word in text.lower().split()]
        return f" {' '.join(tokens)} "

    def customer_said(self, history, text):
        """Return True if the exact word sequence appears in a customer message."""
        wanted = self.words(text)
        return any(
            msg["role"] == "user" and wanted in self.words(msg["content"])
            for msg in history
        )
