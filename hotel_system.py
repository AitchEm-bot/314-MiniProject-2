from datetime import date


class InvalidOperationError(Exception):
    pass


class Room:

    VALID_STATUSES = ("Available", "Occupied")

    def __init__(self, room_id: str, room_type: str, price_per_night: float):
        if price_per_night <= 0:
            raise ValueError("Price per night must be a positive value.")
        self.room_id = room_id
        self.room_type = room_type
        self.price_per_night = price_per_night
        self.status = "Available"

    def mark_available(self) -> None:
        if self.status == "Available":
            raise InvalidOperationError("Room is already Available.")
        self.status = "Available"

    def mark_occupied(self) -> None:
        if self.status == "Occupied":
            raise InvalidOperationError("Room is already Occupied.")
        self.status = "Occupied"

    def update_price(self, new_price: float) -> None:
        if new_price <= 0:
            raise ValueError("Price must be a positive value.")
        self.price_per_night = new_price

    def __repr__(self) -> str:
        return f"Room({self.room_id}, {self.room_type}, ${self.price_per_night}/night, {self.status})"


class Guest:

    def __init__(self, guest_id: str, name: str, email: str, phone: str):
        self.guest_id = guest_id
        self.name = name
        self.email = email
        self.phone = phone
        self.bookings: list = []

    def make_booking(self, room: Room, check_in: date, check_out: date) -> "Booking":
        if room.status != "Available":
            raise InvalidOperationError(
                f"Room {room.room_id} is not available for booking."
            )
        if check_out <= check_in:
            raise ValueError("Check-out date must be after check-in date.")

        booking_id = f"BK-{self.guest_id}-{room.room_id}-{check_in.isoformat()}"
        booking = Booking(booking_id, self, room, check_in, check_out)
        self.bookings.append(booking)
        return booking

    def cancel_booking(self, booking: "Booking") -> None:
        booking.cancel_booking()

    def __repr__(self) -> str:
        return f"Guest({self.guest_id}, {self.name})"


class Booking:

    VALID_STATUSES = ("Pending", "Confirmed", "Cancelled", "Completed")

    def __init__(self, booking_id: str, guest: Guest, room: Room,
                 check_in_date: date, check_out_date: date):
        self.booking_id = booking_id
        self.guest = guest
        self.room = room
        self.check_in_date = check_in_date
        self.check_out_date = check_out_date
        self.status = "Pending"
        self.invoice = None

    def confirm_booking(self) -> None:
        if self.status != "Pending":
            raise InvalidOperationError(
                f"Cannot confirm booking. Current status is '{self.status}'. "
                f"Only Pending bookings can be confirmed."
            )
        self.status = "Confirmed"
        self.room.mark_occupied()

    def cancel_booking(self) -> None:
        if self.status == "Cancelled":
            raise InvalidOperationError(
                "Booking is already cancelled."
            )
        if self.status == "Completed":
            raise InvalidOperationError(
                "Cannot cancel a completed booking."
            )

        previous_status = self.status
        self.status = "Cancelled"

        if previous_status == "Confirmed":
            self.room.mark_available()

    def complete_stay(self) -> None:
        if self.status != "Confirmed":
            raise InvalidOperationError(
                f"Cannot complete stay. Current status is '{self.status}'. "
                f"Only Confirmed bookings can be completed."
            )
        self.status = "Completed"
        self.room.mark_available()

    def get_num_nights(self) -> int:
        return (self.check_out_date - self.check_in_date).days

    def __repr__(self) -> str:
        return (f"Booking({self.booking_id}, {self.guest.name}, "
                f"Room {self.room.room_id}, {self.status})")


class Invoice:

    VALID_PAYMENT_STATUSES = ("Unpaid", "Paid", "Refunded")

    def __init__(self, invoice_id: str, booking: Booking):
        self.invoice_id = invoice_id
        self.booking = booking
        self.total_amount = 0.0
        self.payment_status = "Unpaid"

    def generate_invoice(self) -> float:
        if self.booking.status != "Confirmed":
            raise InvalidOperationError(
                f"Cannot generate invoice. Booking status is '{self.booking.status}'. "
                f"Invoice requires a Confirmed booking."
            )

        num_nights = self.booking.get_num_nights()
        if num_nights <= 0:
            raise InvalidOperationError(
                "Invalid booking dates. Check-out must be after check-in."
            )

        if self.total_amount > 0:
            raise InvalidOperationError(
                f"Invoice {self.invoice_id} has already been generated."
            )

        self.total_amount = num_nights * self.booking.room.price_per_night
        self.booking.invoice = self
        return self.total_amount

    def record_payment(self) -> None:
        if self.total_amount <= 0:
            raise InvalidOperationError(
                "Cannot record payment. Invoice has not been generated."
            )
        if self.payment_status == "Paid":
            raise InvalidOperationError(
                "Payment has already been recorded for this invoice."
            )
        self.payment_status = "Paid"

    def __repr__(self) -> str:
        return (f"Invoice({self.invoice_id}, ${self.total_amount}, "
                f"{self.payment_status})")
