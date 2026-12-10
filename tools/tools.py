import sqlite3
import uuid
import random
import time

def check_warranty(appliance_id):

    conn = sqlite3.connect("g116_servicemate.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT warranty_expiry FROM g116_spra_appliances WHERE appliance_id=?",
        (appliance_id,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return f"Warranty expires on {result[0]}"

    return "Appliance not found"

def book_visit(customer_id, appliance_id, visit_date):

    conn = sqlite3.connect("g116_servicemate.db")
    cursor = conn.cursor()

    visit_id = str(uuid.uuid4())[:8]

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

    return f"Visit booked successfully. Visit ID: {visit_id}"

def cancel_visit(visit_id):
    return execute_with_retry(_cancel_visit, visit_id)

def _cancel_visit(visit_id):
    simulate_backend_failure()

    conn = sqlite3.connect("g116_servicemate.db")
    cursor = conn.cursor()

    # Check if visit exists
    cursor.execute(
        """
        SELECT status
        FROM g116_spra_visits
        WHERE visit_id = ?
        """,
        (visit_id,)
    )

    result = cursor.fetchone()

    if not result:
        conn.close()
        return "Visit not found"

    status = result[0]

    if status.lower() == "cancelled":
        conn.close()
        return "Visit is already cancelled"

    cursor.execute(
        """
        UPDATE g116_spra_visits
        SET status = 'Cancelled'
        WHERE visit_id = ?
        """,
        (visit_id,)
    )

    conn.commit()
    conn.close()

    return f"Visit {visit_id} cancelled successfully"


def simulate_backend_failure():
    if random.random() < 0.20:
        raise Exception("Backend unavailable")

def execute_with_retry(tool_function, *args):
    failures = 0

    while failures < 3:
        try:
            return tool_function(*args)

        except Exception as e:
            failures += 1

            print(f"Attempt {failures} failed: {e}")

            if failures < 3:
                time.sleep(1)

    return (
        "I tried several times but our service system "
        "is currently unavailable. Please try again later."
    )
