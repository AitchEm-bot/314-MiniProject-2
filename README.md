# Hotel Room Booking System - White-Box Testing

**CSIT314 - Software Development Methodologies**  
**Mini Project 2 - System F: Hotel Room Booking System**

## Overview

This repository contains the Python implementation of the Hotel Room Booking System baseline design and the white-box test cases developed for Mini Project 2.

## Structure

```
hotel_booking_system/
├── hotel_system.py      # Core classes: Room, Guest, Booking, Invoice
├── test_whitebox.py     # White-box unit tests (WB-01 and WB-02)
└── README.md
```

## Classes Implemented

| Class   | Attributes                                              | Key Methods                                      |
|---------|---------------------------------------------------------|--------------------------------------------------|
| Room    | room_id, room_type, price_per_night, status             | mark_available(), mark_occupied(), update_price() |
| Guest   | guest_id, name, email, phone, bookings                  | make_booking(), cancel_booking()                 |
| Booking | booking_id, guest, room, check_in_date, check_out_date, status, invoice | confirm_booking(), cancel_booking(), complete_stay() |
| Invoice | invoice_id, booking, total_amount, payment_status       | generate_invoice(), record_payment()             |

## White-Box Test Cases

### WB-01: Booking.cancel_booking()
Tests all paths through the cancellation logic:
- Cancel a **Pending** booking (no room release)
- Cancel a **Confirmed** booking (room released)
- Attempt to cancel a **Completed** booking (error)
- Attempt to cancel an **already Cancelled** booking (error)

### WB-02: Invoice.generate_invoice()
Tests all paths through the invoice generation logic:
- Successful generation with correct calculation
- Unconfirmed booking (error)
- Invalid dates / zero nights (error)
- Duplicate invoice attempt (error)

Both test cases demonstrate **all white-box techniques**: statement coverage, branch coverage, path coverage, and condition coverage.

## Running the Tests

```bash
# Run all tests with verbose output
python -m pytest test_whitebox.py -v

# Or using unittest
python -m unittest test_whitebox -v
```

## Requirements

- Python 3.8+
- No external dependencies required (uses unittest from standard library)

## Team Members

- Hani
- Amine
- Adam
- Omar
- Safwan
