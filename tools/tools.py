import sqlite3
import uuid
from logger import log_event
from validators.validations import (
    validate_visit_date,
    customer_exists,
    appliance_exists,
    check_existing_booking
)

def check_warranty(customer_id,appliance_id):
    log_event(
        "tool_call",
        {
            "tool": "check_warranty",
            "customer_id":customer_id,
            "appliance_id": appliance_id
        }
    )
    try:
        conn = sqlite3.connect("g116_servicemate.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT warranty_expiry FROM g116_spra_appliances WHERE appliance_id=? AND customer_id=?",
            (appliance_id,customer_id,)
        )

        result = cursor.fetchone()

        conn.close()

        if result:
            log_event(
                "tool_success",
                {
                    "tool": "check_warranty",
                    "appliance_id": appliance_id
                }
            )
            return f"Warranty expires on {result[0]}"

        log_event(
            "tool_failure",
            {
                "tool": "check_warranty",
                "error": "Appliance not found"
            }
        )
        return "Appliance not found"
    except Exception as e:
            log_event(
                "tool_failure",
                {
                    "tool": "check_warranty",
                    "error": str(e)
                }
            )
            return "Unable to process the request. Please try again"
    finally:
        if 'conn' in locals():
            conn.close()

def book_visit(customer_id, appliance_id, visit_date):

    log_event(
        "tool_call",
        {
            "tool": "book_visit",
            "customer_id": customer_id,
            "appliance_id": appliance_id,
            "visit_date": visit_date
        }
    )
  
    try:
        errors = []
        if not customer_exists(customer_id):
            errors.append(
                "Customer not found."
            )
        if not appliance_exists(appliance_id):
            errors.append(
                "Appliance not found."
            )
        is_valid, error = validate_visit_date(
            visit_date
        )

        if not is_valid:
            errors.append(error)

        if errors:
            log_event(
                "validation_failure",
                {
                    "tool": "book_visit",
                    "errors": errors
                }
            )

            return "\n".join(errors)
        conn = sqlite3.connect("g116_servicemate.db")
        cursor = conn.cursor()

        visit_id = str(uuid.uuid4())[:8]

        if check_existing_booking(
            appliance_id,
            visit_date):

            log_event(
                "validation_failure",
                {
                    "tool": "book_visit",
                    "reason": "Duplicate booking",
                    "appliance_id": appliance_id,
                    "visit_date": visit_date
                }
            )

            return (
                "A scheduled booking already exists "
                "for this appliance on that date."
            )
        log_event(
            "validation_success",
            {
                "field": "visit_date",
                "value": visit_date
            }
        )
        cursor.execute(
            """
            INSERT INTO g116_spra_visits
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                visit_id,
                customer_id,
                appliance_id,
                visit_date,
                "Scheduled"
            )
        )

        conn.commit()
        conn.close()

        log_event(
            "tool_success",
            {
                "tool": "book_visit",
                "appliance_id": appliance_id,
                "status": "Scheduled"
            }
        )

        return f"Visit booked successfully. Visit ID: {visit_id} for {appliance_id} on {visit_date}"
    
    except Exception as e:
            log_event(
                "tool_failure",
                {
                    "tool": "book_visit",
                    "error": str(e)
                }
            )
            return "Unable to process the request. Please try again"
    finally:
        if 'conn' in locals():
            conn.close()

def cancel_visit(customer_id,visit_id):
    log_event(
        "tool_call",
        {
            "tool": "cancel_visit",
            "customer_id":customer_id,
            "visit_id": visit_id
        }
    )

    try:
        conn = sqlite3.connect("g116_servicemate.db")
        cursor = conn.cursor()

        # Check if visit exists
        cursor.execute(
            """
            SELECT status
            FROM g116_spra_visits
            WHERE visit_id = ?
            AND customer_id = ?
            """,
            (visit_id,customer_id,)
        )

        result = cursor.fetchone()

        if not result:
            conn.close()
            log_event(
                "tool_failure",
                {
                    "tool": "cancel_visit",
                    "customer_id":customer_id,
                    "visit_id": visit_id,
                    "reason": "Visit not found"
                }
            )
            return "Visit not found"

        status = result[0]

        if status.lower() == "cancelled":
            conn.close()
            log_event(
                "tool_failure",
                {
                    "tool": "cancel_visit",
                    "customer_id": customer_id,
                    "visit_id": visit_id,
                    "reason": "Already cancelled"
                }
            )
            return "Visit is already cancelled"

        cursor.execute(
            """
            UPDATE g116_spra_visits
            SET status = 'Cancelled'
            WHERE visit_id = ?
            AND customer_id = ?
            """,
            (visit_id,customer_id,)
        )

        conn.commit()
        conn.close()

        log_event(
            "tool_success",
            {
                "tool": "cancel_visit",
                "visit_id": visit_id,
                "status": "Cancelled"
            }
        )
        return f"Visit  {visit_id} cancelled successfully"
    except Exception as e:
            log_event(
                "tool_failure",
                {
                    "tool": "cancel_visit",
                    "error": str(e)
                }
            )
            return "Unable to process the request. Please try again"
    finally:
        if 'conn' in locals():
            conn.close()


def get_visit_details(customer_id, visit_id):

    log_event(
        "tool_call",
        {
            "tool": "get_visit_details",
            "visit_id": visit_id
        }
    )

    try:
        conn = sqlite3.connect("g116_servicemate.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT visit_id,
                   customer_id,
                   appliance_id,
                   visit_date,
                   status
            FROM g116_spra_visits
            WHERE visit_id = ?
            AND customer_id = ?
            """,
            (visit_id,customer_id,)
        )

        result = cursor.fetchone()

        if not result:

            log_event(
                "tool_failure",
                {
                    "tool": "get_visit_details",
                    "visit_id": visit_id,
                    "reason": "Visit not found"
                }
            )

            return None

        visit_details = {
            "visit_id": result[0],
            "customer_id": result[1],
            "appliance_id": result[2],
            "visit_date": result[3],
            "status": result[4]
        }

        log_event(
            "tool_success",
            {
                "tool": "get_visit_details",
                "visit_id": visit_id
            }
        )

        return visit_details

    except Exception as e:

        log_event(
            "tool_failure",
            {
                "tool": "get_visit_details",
                "visit_id": visit_id,
                "error": str(e)
            }
        )

        return None

    finally:

        if 'conn' in locals():
            conn.close()

from datetime import date
import sqlite3

def get_future_booking(customer_id):

    log_event(
        "tool_call",
        {
            "tool": "get_future_booking",
            "customer_id": customer_id
        }
    )

    try:

        conn = sqlite3.connect(
            "g116_servicemate.db"
        )

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT visit_id,
                   appliance_id,
                   visit_date,
                   status
            FROM g116_spra_visits
            WHERE customer_id = ?
              AND date(visit_date) >= date('now')
              AND status != 'Cancelled'
            ORDER BY visit_date
            """,
            (customer_id,)
        )

        bookings = cursor.fetchall()

        if not bookings:

            return (
                "You do not have any future bookings."
            )
        response = (
            "Your upcoming bookings:\n\n"
        )
        for booking in bookings:

            response += (
                f"Visit ID: {booking[0]}\n"
                f"Appliance ID: {booking[1]}\n"
                f"Visit Date: {booking[2]}\n"
                f"Status: {booking[3]}\n\n"
            )

        return response

    except Exception as e:

        log_event(
            "tool_failure",
            {
                "tool": "get_future_booking",
                "error": str(e)
            }
        )

        return (
            "Unable to retrieve booking details."
        )

    finally:

        if 'conn' in locals():
            conn.close()


def future_booking_exists(
    customer_id,
    appliance_id
):
    """
    Check whether a future booking already exists
    for the customer and appliance.
    """

    conn = sqlite3.connect(
        "g116_servicemate.db"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT visit_id
        FROM g116_spra_visits
        WHERE customer_id = ?
          AND appliance_id = ?
          AND date(visit_date) >= date('now')
          AND status != 'Cancelled'
        """,
        (
            customer_id,
            appliance_id
        )
    )

    result = cursor.fetchone()

    conn.close()

    return result is not None


retry_counter = 0


def simulate_backend_failure():

    global retry_counter

    retry_counter += 1

    print(
        f"ATTEMPT: {retry_counter}"
    )

    if retry_counter < 3:

        raise Exception(
            "Simulated database failure"
        )

    retry_counter = 0

    return (
        "Backend recovered successfully"
    )
def get_all_customers():

    conn = sqlite3.connect(
            "g116_servicemate.db"
        )

    cursor = conn.cursor()

    cursor.execute(
            """
            SELECT
                customer_id,
                name
            FROM g116_spra_customers
            ORDER BY customer_id
            """
        )
    customers = cursor.fetchall()


    conn.close()

    return customers