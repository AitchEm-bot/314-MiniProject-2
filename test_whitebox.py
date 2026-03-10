import unittest
from datetime import date
from hotel_system import Room, Guest, Booking, Invoice, InvalidOperationError


class TestWB01_BookingCancelBooking(unittest.TestCase):

    def setUp(self):
        self.room = Room("R101", "Double", 150.0)
        self.guest = Guest("G001", "Alice Smith", "alice@email.com", "555-0101")
        self.check_in = date(2025, 6, 1)
        self.check_out = date(2025, 6, 4)

    def _create_booking(self):
        return self.guest.make_booking(self.room, self.check_in, self.check_out)

    def test_cancel_pending_booking(self):
        booking = self._create_booking()
        self.assertEqual(booking.status, "Pending")
        self.assertEqual(self.room.status, "Available")

        booking.cancel_booking()

        self.assertEqual(booking.status, "Cancelled")
        self.assertEqual(self.room.status, "Available")

    def test_cancel_confirmed_booking(self):
        booking = self._create_booking()
        booking.confirm_booking()
        self.assertEqual(booking.status, "Confirmed")
        self.assertEqual(self.room.status, "Occupied")

        booking.cancel_booking()

        self.assertEqual(booking.status, "Cancelled")
        self.assertEqual(self.room.status, "Available")

    def test_cancel_completed_booking_raises_error(self):
        booking = self._create_booking()
        booking.confirm_booking()
        booking.complete_stay()
        self.assertEqual(booking.status, "Completed")

        with self.assertRaises(InvalidOperationError) as context:
            booking.cancel_booking()

        self.assertIn("Cannot cancel a completed booking", str(context.exception))
        self.assertEqual(booking.status, "Completed")

    def test_cancel_already_cancelled_booking_raises_error(self):
        booking = self._create_booking()
        booking.cancel_booking()
        self.assertEqual(booking.status, "Cancelled")

        with self.assertRaises(InvalidOperationError) as context:
            booking.cancel_booking()

        self.assertIn("already cancelled", str(context.exception))
        self.assertEqual(booking.status, "Cancelled")


class TestWB02_InvoiceGenerateInvoice(unittest.TestCase):

    def setUp(self):
        self.room = Room("R202", "Suite", 200.0)
        self.guest = Guest("G002", "Bob Jones", "bob@email.com", "555-0202")

    def _create_confirmed_booking(self, check_in, check_out):
        if self.room.status == "Occupied":
            self.room.mark_available()
        booking = self.guest.make_booking(self.room, check_in, check_out)
        booking.confirm_booking()
        return booking

    def test_generate_invoice_success(self):
        check_in = date(2025, 7, 1)
        check_out = date(2025, 7, 4)
        booking = self._create_confirmed_booking(check_in, check_out)
        invoice = Invoice("INV-001", booking)

        total = invoice.generate_invoice()

        self.assertEqual(total, 600.0)
        self.assertEqual(invoice.total_amount, 600.0)
        self.assertEqual(invoice.payment_status, "Unpaid")
        self.assertIs(booking.invoice, invoice)

    def test_generate_invoice_unconfirmed_booking(self):
        check_in = date(2025, 7, 1)
        check_out = date(2025, 7, 4)
        booking = self.guest.make_booking(self.room, check_in, check_out)
        invoice = Invoice("INV-002", booking)

        with self.assertRaises(InvalidOperationError) as context:
            invoice.generate_invoice()

        self.assertIn("Booking status is 'Pending'", str(context.exception))
        self.assertEqual(invoice.total_amount, 0.0)

    def test_generate_invoice_invalid_dates(self):
        check_in = date(2025, 7, 1)
        check_out = date(2025, 7, 4)
        booking = self._create_confirmed_booking(check_in, check_out)

        booking.check_out_date = booking.check_in_date
        invoice = Invoice("INV-003", booking)

        with self.assertRaises(InvalidOperationError) as context:
            invoice.generate_invoice()

        self.assertIn("Invalid booking dates", str(context.exception))
        self.assertEqual(invoice.total_amount, 0.0)

    def test_generate_invoice_duplicate_raises_error(self):
        check_in = date(2025, 7, 10)
        check_out = date(2025, 7, 12)
        booking = self._create_confirmed_booking(check_in, check_out)
        invoice = Invoice("INV-004", booking)

        total = invoice.generate_invoice()
        self.assertEqual(total, 400.0)

        with self.assertRaises(InvalidOperationError) as context:
            invoice.generate_invoice()

        self.assertIn("already been generated", str(context.exception))
        self.assertEqual(invoice.total_amount, 400.0)

    def test_generate_invoice_single_night(self):
        check_in = date(2025, 8, 1)
        check_out = date(2025, 8, 2)
        booking = self._create_confirmed_booking(check_in, check_out)
        invoice = Invoice("INV-005", booking)

        total = invoice.generate_invoice()

        self.assertEqual(total, 200.0)

    def test_generate_invoice_cancelled_booking(self):
        check_in = date(2025, 8, 5)
        check_out = date(2025, 8, 8)
        booking = self._create_confirmed_booking(check_in, check_out)
        booking.cancel_booking()
        invoice = Invoice("INV-006", booking)

        with self.assertRaises(InvalidOperationError) as context:
            invoice.generate_invoice()

        self.assertIn("Booking status is 'Cancelled'", str(context.exception))


if __name__ == "__main__":
    unittest.main(verbosity=2)
