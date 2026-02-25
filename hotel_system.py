"""
Hotel Room Booking System - Core Classes
System F: Baseline Design Implementation

CSIT314 - Software Development Methodologies
Mini Project 2 - White-Box Testing Component

Classes: Room, Guest, Booking, Invoice
"""

from datetime import date


class InvalidOperationError(Exception):
    """Raised when an operation is not permitted given the current state."""
    pass


class Room:
    """
    Represents a hotel room with type, pricing, and availability status.
    
    Attributes:
        room_id (str): Unique identifier for the room.
        room_type (str): Type of room (e.g., Single, Double, Suite).
        price_per_night (float): Nightly rate for the room.
        status (str): Current status - 'Available' or 'Occupied'.
    """

    VALID_STATUSES = ("Available", "Occupied")

    def __init__(self, room_id: str, room_type: str, price_per_night: float):
        if price_per_night <= 0:
            raise ValueError("Price per night must be a positive value.")
        self.room_id = room_id
        self.room_type = room_type
        self.price_per_night = price_per_night
        self.status = "Available"

    def mark_available(self) -> None:
        """Set room status to Available."""
        if self.status == "Available":
            raise InvalidOperationError("Room is already Available.")
        self.status = "Available"

    def mark_occupied(self) -> None:
        """Set room status to Occupied."""
        if self.status == "Occupied":
            raise InvalidOperationError("Room is already Occupied.")
        self.status = "Occupied"

    def update_price(self, new_price: float) -> None:
        """
        Update the nightly rate for this room.
        
        Args:
            new_price: New price per night. Must be positive.
            
        Raises:
            ValueError: If new_price is zero or negative.
        """
        if new_price <= 0:
            raise ValueError("Price must be a positive value.")
        self.price_per_night = new_price

    def __repr__(self) -> str:
        return f"Room({self.room_id}, {self.room_type}, ${self.price_per_night}/night, {self.status})"


class Guest:
    """
    Represents a hotel guest.
    
    Attributes:
        guest_id (str): Unique identifier for the guest.
        name (str): Full name of the guest.
        email (str): Email address.
        phone (str): Phone number.
    """

    def __init__(self, guest_id: str, name: str, email: str, phone: str):
        self.guest_id = guest_id
        self.name = name
        self.email = email
        self.phone = phone
        self.bookings: list = []

    def make_booking(self, room: Room, check_in: date, check_out: date) -> "Booking":
        """
        Create a new booking for this guest.
        
        Args:
            room: The room to book.
            check_in: Check-in date.
            check_out: Check-out date.
            
        Returns:
            A new Booking instance with status 'Pending'.
            
        Raises:
            InvalidOperationError: If the room is not Available.
            ValueError: If check_out is not after check_in.
        """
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
        """
        Cancel an existing booking.
        
        Args:
            booking: The booking to cancel.
        """
        booking.cancel_booking()

    def __repr__(self) -> str:
        return f"Guest({self.guest_id}, {self.name})"


class Booking:
    """
    Represents a room booking linking a Guest to a Room.
    
    Attributes:
        booking_id (str): Unique booking identifier.
        guest (Guest): The guest who made the booking.
        room (Room): The booked room.
        check_in_date (date): Check-in date.
        check_out_date (date): Check-out date.
        status (str): Current status - 'Pending', 'Confirmed', 'Cancelled', 'Completed'.
        invoice (Invoice | None): Associated invoice, if generated.
    """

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
        """
        Confirm a pending booking.
        
        Raises:
            InvalidOperationError: If booking is not in Pending status.
        """
        if self.status != "Pending":
            raise InvalidOperationError(
                f"Cannot confirm booking. Current status is '{self.status}'. "
                f"Only Pending bookings can be confirmed."
            )
        self.status = "Confirmed"
        self.room.mark_occupied()

    def cancel_booking(self) -> None:
        """
        Cancel a booking. Only Pending or Confirmed bookings can be cancelled.
        
        Logic flow:
        1. Check if status is 'Cancelled' -> raise error (already cancelled)
        2. Check if status is 'Completed' -> raise error (cannot cancel completed stay)
        3. If status is 'Pending' or 'Confirmed' -> set status to 'Cancelled'
           - If room was occupied (Confirmed booking), release the room
        
        Raises:
            InvalidOperationError: If booking is Completed or already Cancelled.
        """
        if self.status == "Cancelled":
            raise InvalidOperationError(
                "Booking is already cancelled."
            )
        if self.status == "Completed":
            raise InvalidOperationError(
                "Cannot cancel a completed booking."
            )
        
        # Status is either 'Pending' or 'Confirmed'
        previous_status = self.status
        self.status = "Cancelled"
        
        # If the booking was confirmed, the room was occupied - release it
        if previous_status == "Confirmed":
            self.room.mark_available()

    def complete_stay(self) -> None:
        """
        Mark a booking as completed (guest has checked out).
        
        Raises:
            InvalidOperationError: If booking is not in Confirmed status.
        """
        if self.status != "Confirmed":
            raise InvalidOperationError(
                f"Cannot complete stay. Current status is '{self.status}'. "
                f"Only Confirmed bookings can be completed."
            )
        self.status = "Completed"
        self.room.mark_available()

    def get_num_nights(self) -> int:
        """Calculate the number of nights for this booking."""
        return (self.check_out_date - self.check_in_date).days

    def __repr__(self) -> str:
        return (f"Booking({self.booking_id}, {self.guest.name}, "
                f"Room {self.room.room_id}, {self.status})")


class Invoice:
    """
    Represents an invoice generated for a confirmed booking.
    
    Attributes:
        invoice_id (str): Unique invoice identifier.
        booking (Booking): The associated booking.
        total_amount (float): Total charge calculated from nights * rate.
        payment_status (str): 'Unpaid', 'Paid', or 'Refunded'.
    """

    VALID_PAYMENT_STATUSES = ("Unpaid", "Paid", "Refunded")

    def __init__(self, invoice_id: str, booking: Booking):
        self.invoice_id = invoice_id
        self.booking = booking
        self.total_amount = 0.0
        self.payment_status = "Unpaid"

    def generate_invoice(self) -> float:
        """
        Calculate and set the total amount for this invoice.
        
        Logic flow:
        1. Check if booking is Confirmed -> if not, raise error
        2. Check if check_out > check_in -> if not, raise error (invalid dates)
        3. Check if invoice already generated (total > 0) -> if so, raise error
        4. Calculate total = num_nights * price_per_night
        5. Set total_amount and link invoice to booking
        
        Returns:
            The calculated total amount.
            
        Raises:
            InvalidOperationError: If booking is not confirmed, dates are invalid,
                                   or invoice was already generated.
        """
        # Branch 1: Check booking status
        if self.booking.status != "Confirmed":
            raise InvalidOperationError(
                f"Cannot generate invoice. Booking status is '{self.booking.status}'. "
                f"Invoice requires a Confirmed booking."
            )
        
        # Branch 2: Validate dates
        num_nights = self.booking.get_num_nights()
        if num_nights <= 0:
            raise InvalidOperationError(
                "Invalid booking dates. Check-out must be after check-in."
            )
        
        # Branch 3: Check for duplicate invoice
        if self.total_amount > 0:
            raise InvalidOperationError(
                f"Invoice {self.invoice_id} has already been generated."
            )
        
        # Path: All checks passed - calculate total
        self.total_amount = num_nights * self.booking.room.price_per_night
        self.booking.invoice = self
        return self.total_amount

    def record_payment(self) -> None:
        """
        Record payment for this invoice.
        
        Raises:
            InvalidOperationError: If invoice has no amount or is already paid.
        """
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
