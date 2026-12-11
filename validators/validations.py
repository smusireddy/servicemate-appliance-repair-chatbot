import sqlite3
from logger import log_event
from datetime import datetime

def check_existing_booking(
        appliance_id,
        visit_date):

    log_event(
        "tool_call",
        {
            "tool": "check_existing_booking",
            "appliance_id": appliance_id,
            "visit_date": visit_date
        }
    )

    try:

        conn = sqlite3.connect(
            "g116_servicemate.db"
        )

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT visit_id
            FROM g116_spra_visits
            WHERE appliance_id = ?
            AND visit_date = ?
            AND status = 'Scheduled'
            """,
            (
                appliance_id,
                visit_date
            )
        )

        result = cursor.fetchone()

        booking_exists = (
            result is not None
        )

        log_event(
            "tool_success",
            {
                "tool": "check_existing_booking",
                "booking_exists": booking_exists
            }
        )

        return booking_exists

    except Exception as e:

        log_event(
            "tool_failure",
            {
                "tool": "check_existing_booking",
                "error": str(e)
            }
        )

        return False

    finally:

        if 'conn' in locals():
            conn.close()

def validate_visit_date(visit_date):

    try:

        booking_date = datetime.strptime(
            visit_date,
            "%Y-%m-%d"
        ).date()

        today = datetime.today().date()

        if booking_date < today:

            return (
                False,
                "Past dates are not allowed."
            )

        return (
            True,
            None
        )

    except ValueError:

        return (
            False,
            "Invalid date format. Use YYYY-MM-DD."
        )

def customer_exists(customer_id):

    try:

        conn = sqlite3.connect(
            "g116_servicemate.db"
        )

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT customer_id
            FROM g116_spra_customers
            WHERE customer_id = ?
            """,
            (customer_id,)
        )

        result = cursor.fetchone()

        exists = result is not None

        log_event(
            "tool_success",
            {
                "tool": "customer_exists",
                "customer_id": customer_id,
                "exists": exists
            }
        )

        return exists

    except Exception as e:

        log_event(
            "tool_failure",
            {
                "tool": "customer_exists",
                "error": str(e)
            }
        )

        return False

    finally:

        if 'conn' in locals():
            conn.close()

def appliance_exists(appliance_id):

    try:

        conn = sqlite3.connect(
            "g116_servicemate.db"
        )

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT appliance_id
            FROM g116_spra_appliances
            WHERE appliance_id = ?
            """,
            (appliance_id,)
        )

        result = cursor.fetchone()

        exists = result is not None

        log_event(
            "tool_success",
            {
                "tool": "appliance_exists",
                "appliance_id": appliance_id,
                "exists": exists
            }
        )

        return exists

    except Exception as e:

        log_event(
            "tool_failure",
            {
                "tool": "appliance_exists",
                "error": str(e)
            }
        )

        return False

    finally:

        if 'conn' in locals():
            conn.close()

def validate_customer_login(
        customer_id,
        phone_number):

    try:

        conn = sqlite3.connect(
            "g116_servicemate.db"
        )

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT customer_id
            FROM g116_spra_customers
            WHERE customer_id = ?
            AND phone = ?
            """,
            (
                customer_id,
                phone_number
            )
        )

        result = cursor.fetchone()

        return result is not None

    except Exception:

        return False

    finally:

        if 'conn' in locals():
            conn.close()