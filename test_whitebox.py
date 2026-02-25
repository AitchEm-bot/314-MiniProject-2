"""
White-Box Test Cases for Hotel Room Booking System
CSIT314 - Mini Project 2 - System F

Test Case WB-01: Booking.cancel_booking()
Test Case WB-02: Invoice.generate_invoice()

Each test case demonstrates ALL white-box testing techniques:
- Statement Coverage
- Branch Coverage
- Path Coverage
- Condition Coverage
"""

import unittest
from datetime import date
from hotel_system import Room, Guest, Booking, Invoice, InvalidOperationError


class TestWB01_BookingCancelBooking(unittest.TestCase):
    """
    WB-01: White-Box Test Case for Booking.cancel_booking()
    
    Method Under Test: Booking.cancel_booking()
    
    Justification:
        This method was selected because it contains multiple conditional
        branches based on the current booking status. A booking can only be
        cancelled if it is in 'Pending' or 'Confirmed' state. Attempts to
        cancel a 'Completed' or already 'Cancelled' booking must be rejected.
        This provides rich branching logic to demonstrate all white-box techniques.
    
    Control Flow:
        1. if status == "Cancelled" → raise InvalidOperationError
        2. if status == "Completed" → raise InvalidOperationError
        3. (status is "Pending" or "Confirmed") → set status to "Cancelled"
           3a. if previous_status == "Confirmed" → release room (mark_available)
    
    Coverage Analysis:
    ┌──────────────────────┬──────────────────────────────────────────────────┐
    │ Technique            │ How It Is Achieved                              │
    ├──────────────────────┼──────────────────────────────────────────────────┤
    │ Statement Coverage   │ Every line in cancel_booking() is executed      │
    │                      │ across the four test methods below.             │
    ├──────────────────────┼──────────────────────────────────────────────────┤
    │ Branch Coverage      │ Each conditional branch (status == Cancelled,   │
    │                      │ status == Completed, else) is tested for both   │
    │                      │ true and false outcomes.                        │
    ├──────────────────────┼──────────────────────────────────────────────────┤
    │ Path Coverage        │ All four distinct paths through the method:     │
    │                      │ Path 1: Pending → Cancelled (no room release)   │
    │                      │ Path 2: Confirmed → Cancelled (room released)   │
    │                      │ Path 3: Completed → error                       │
    │                      │ Path 4: Cancelled → error                       │
    ├──────────────────────┼──────────────────────────────────────────────────┤
    │ Condition Coverage   │ Each condition (status == "Cancelled",          │
    │                      │ status == "Completed", previous == "Confirmed") │
    │                      │ is evaluated to both True and False.            │
    └──────────────────────┴──────────────────────────────────────────────────┘
    """

    def setUp(self):
        """Set up test fixtures used by all test methods."""
        self.room = Room("R101", "Double", 150.0)
        self.guest = Guest("G001", "Alice Smith", "alice@email.com", "555-0101")
        self.check_in = date(2025, 6, 1)
        self.check_out = date(2025, 6, 4)

    def _create_booking(self):
        """Helper to create a fresh booking."""
        return self.guest.make_booking(self.room, self.check_in, self.check_out)

    # ── Path 1: Cancel a PENDING booking ──
    def test_cancel_pending_booking(self):
        """
        Path 1 - Statement & Branch: status is 'Pending'
        - Condition (status == "Cancelled") evaluates to False
        - Condition (status == "Completed") evaluates to False
        - Cancellation succeeds without room release (room was never occupied)
        """
        booking = self._create_booking()
        self.assertEqual(booking.status, "Pending")
        self.assertEqual(self.room.status, "Available")  # Room stays available for pending

        booking.cancel_booking()

        self.assertEqual(booking.status, "Cancelled")
        # Room should still be Available (was never set to Occupied for pending)
        self.assertEqual(self.room.status, "Available")

    # ── Path 2: Cancel a CONFIRMED booking ──
    def test_cancel_confirmed_booking(self):
        """
        Path 2 - Statement & Branch: status is 'Confirmed'
        - Condition (status == "Cancelled") evaluates to False
        - Condition (status == "Completed") evaluates to False
        - Condition (previous_status == "Confirmed") evaluates to True → room released
        """
        booking = self._create_booking()
        booking.confirm_booking()
        self.assertEqual(booking.status, "Confirmed")
        self.assertEqual(self.room.status, "Occupied")  # Room occupied after confirmation

        booking.cancel_booking()

        self.assertEqual(booking.status, "Cancelled")
        # Room should be released back to Available
        self.assertEqual(self.room.status, "Available")

    # ── Path 3: Attempt to cancel a COMPLETED booking ──
    def test_cancel_completed_booking_raises_error(self):
        """
        Path 3 - Branch: status is 'Completed'
        - Condition (status == "Cancelled") evaluates to False
        - Condition (status == "Completed") evaluates to True → error raised
        """
        booking = self._create_booking()
        booking.confirm_booking()
        booking.complete_stay()
        self.assertEqual(booking.status, "Completed")

        with self.assertRaises(InvalidOperationError) as context:
            booking.cancel_booking()

        self.assertIn("Cannot cancel a completed booking", str(context.exception))
        self.assertEqual(booking.status, "Completed")  # Status unchanged

    # ── Path 4: Attempt to cancel an ALREADY CANCELLED booking ──
    def test_cancel_already_cancelled_booking_raises_error(self):
        """
        Path 4 - Branch: status is 'Cancelled'
        - Condition (status == "Cancelled") evaluates to True → error raised
        """
        booking = self._create_booking()
        booking.cancel_booking()  # First cancellation succeeds
        self.assertEqual(booking.status, "Cancelled")

        with self.assertRaises(InvalidOperationError) as context:
            booking.cancel_booking()  # Second attempt should fail

        self.assertIn("already cancelled", str(context.exception))
        self.assertEqual(booking.status, "Cancelled")  # Status unchanged


class TestWB02_InvoiceGenerateInvoice(unittest.TestCase):
    """
    WB-02: White-Box Test Case for Invoice.generate_invoice()
    
    Method Under Test: Invoice.generate_invoice()
    
    Justification:
        This method contains arithmetic logic and multiple validation checks.
        It must calculate the total amount based on nights and room rate,
        validate that the booking is confirmed, check date validity, and
        prevent duplicate invoice generation. This complexity provides
        excellent coverage for all white-box techniques.
    
    Control Flow:
        1. if booking.status != "Confirmed" → raise error
        2. if num_nights <= 0 → raise error (invalid dates)
        3. if total_amount > 0 → raise error (duplicate)
        4. Calculate total = num_nights * price_per_night → return total
    
    Coverage Analysis:
    ┌──────────────────────┬──────────────────────────────────────────────────┐
    │ Technique            │ How It Is Achieved                              │
    ├──────────────────────┼──────────────────────────────────────────────────┤
    │ Statement Coverage   │ Every line in generate_invoice() is executed    │
    │                      │ across the test methods below.                  │
    ├──────────────────────┼──────────────────────────────────────────────────┤
    │ Branch Coverage      │ Each conditional (status check, date check,     │
    │                      │ duplicate check) is tested for True and False.  │
    ├──────────────────────┼──────────────────────────────────────────────────┤
    │ Path Coverage        │ All four paths: successful generation,          │
    │                      │ unconfirmed booking, invalid dates, duplicate.  │
    ├──────────────────────┼──────────────────────────────────────────────────┤
    │ Condition Coverage   │ Each condition is independently toggled:        │
    │                      │ status != Confirmed (T/F), nights <= 0 (T/F),  │
    │                      │ total > 0 (T/F).                               │
    └──────────────────────┴──────────────────────────────────────────────────┘
    """

    def setUp(self):
        """Set up test fixtures."""
        self.room = Room("R202", "Suite", 200.0)
        self.guest = Guest("G002", "Bob Jones", "bob@email.com", "555-0202")

    def _create_confirmed_booking(self, check_in, check_out):
        """Helper to create and confirm a booking."""
        # Reset room for fresh booking
        if self.room.status == "Occupied":
            self.room.mark_available()
        booking = self.guest.make_booking(self.room, check_in, check_out)
        booking.confirm_booking()
        return booking

    # ── Path 1: Successful invoice generation ──
    def test_generate_invoice_success(self):
        """
        Path 1 - All conditions pass, invoice generated correctly.
        - Condition (status != "Confirmed") evaluates to False → passes
        - Condition (num_nights <= 0) evaluates to False → passes
        - Condition (total_amount > 0) evaluates to False → passes
        - Calculation: 3 nights × $200/night = $600
        """
        check_in = date(2025, 7, 1)
        check_out = date(2025, 7, 4)  # 3 nights
        booking = self._create_confirmed_booking(check_in, check_out)
        invoice = Invoice("INV-001", booking)

        total = invoice.generate_invoice()

        self.assertEqual(total, 600.0)  # 3 × $200
        self.assertEqual(invoice.total_amount, 600.0)
        self.assertEqual(invoice.payment_status, "Unpaid")
        self.assertIs(booking.invoice, invoice)  # Invoice linked to booking

    # ── Path 2: Booking not confirmed ──
    def test_generate_invoice_unconfirmed_booking(self):
        """
        Path 2 - Booking status is 'Pending' (not Confirmed).
        - Condition (status != "Confirmed") evaluates to True → error raised
        """
        check_in = date(2025, 7, 1)
        check_out = date(2025, 7, 4)
        booking = self.guest.make_booking(self.room, check_in, check_out)
        # Do NOT confirm - status remains "Pending"
        invoice = Invoice("INV-002", booking)

        with self.assertRaises(InvalidOperationError) as context:
            invoice.generate_invoice()

        self.assertIn("Booking status is 'Pending'", str(context.exception))
        self.assertEqual(invoice.total_amount, 0.0)  # No amount set

    # ── Path 3: Invalid dates (check-out same as check-in → 0 nights) ──
    def test_generate_invoice_invalid_dates(self):
        """
        Path 3 - Dates produce zero or negative nights.
        - Condition (status != "Confirmed") evaluates to False → passes
        - Condition (num_nights <= 0) evaluates to True → error raised
        
        Note: We manually set dates to simulate this edge case since
        Guest.make_booking() normally prevents this. This tests the
        invoice's own validation as a defence-in-depth measure.
        """
        check_in = date(2025, 7, 1)
        check_out = date(2025, 7, 4)
        booking = self._create_confirmed_booking(check_in, check_out)
        
        # Manually override dates to simulate invalid state
        booking.check_out_date = booking.check_in_date  # 0 nights
        invoice = Invoice("INV-003", booking)

        with self.assertRaises(InvalidOperationError) as context:
            invoice.generate_invoice()

        self.assertIn("Invalid booking dates", str(context.exception))
        self.assertEqual(invoice.total_amount, 0.0)

    # ── Path 4: Duplicate invoice generation ──
    def test_generate_invoice_duplicate_raises_error(self):
        """
        Path 4 - Invoice already generated (total_amount > 0).
        - Condition (status != "Confirmed") evaluates to False → passes
        - Condition (num_nights <= 0) evaluates to False → passes
        - Condition (total_amount > 0) evaluates to True → error raised
        """
        check_in = date(2025, 7, 10)
        check_out = date(2025, 7, 12)  # 2 nights
        booking = self._create_confirmed_booking(check_in, check_out)
        invoice = Invoice("INV-004", booking)

        # First generation succeeds
        total = invoice.generate_invoice()
        self.assertEqual(total, 400.0)  # 2 × $200

        # Second attempt should fail
        with self.assertRaises(InvalidOperationError) as context:
            invoice.generate_invoice()

        self.assertIn("already been generated", str(context.exception))
        self.assertEqual(invoice.total_amount, 400.0)  # Amount unchanged

    # ── Additional: Verify correct calculation for different durations ──
    def test_generate_invoice_single_night(self):
        """
        Additional statement coverage - verify calculation with 1 night.
        Tests minimum valid booking duration.
        """
        check_in = date(2025, 8, 1)
        check_out = date(2025, 8, 2)  # 1 night
        booking = self._create_confirmed_booking(check_in, check_out)
        invoice = Invoice("INV-005", booking)

        total = invoice.generate_invoice()

        self.assertEqual(total, 200.0)  # 1 × $200

    # ── Additional: Cancelled booking cannot generate invoice ──
    def test_generate_invoice_cancelled_booking(self):
        """
        Condition coverage - test with 'Cancelled' status.
        - Condition (status != "Confirmed") evaluates to True for "Cancelled"
        """
        check_in = date(2025, 8, 5)
        check_out = date(2025, 8, 8)
        booking = self._create_confirmed_booking(check_in, check_out)
        booking.cancel_booking()  # Cancel the booking
        invoice = Invoice("INV-006", booking)

        with self.assertRaises(InvalidOperationError) as context:
            invoice.generate_invoice()

        self.assertIn("Booking status is 'Cancelled'", str(context.exception))


if __name__ == "__main__":
    unittest.main(verbosity=2)
