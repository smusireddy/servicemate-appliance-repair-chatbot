import sqlite3
from datetime import datetime
from validators.validations import customer_exists
from logger import log_event

DB_NAME = "g116_servicemate.db"


def remember_fact(
        customer_id,
        memory_key,
        memory_value):
    log_event(
        "memory_call",
        {
            "tool": "remember_fact",
            "customer_id": customer_id,
            "memory_key": memory_key
        }
    )
    try:
        if not customer_exists(customer_id):
            log_event(
                "memory_validation_failure",
                {
                    "tool": "remember_fact",
                    "customer_id": customer_id,
                    "reason": "Customer not found"
                }
            )

            return "Customer not found."
        existing_value = retrieve_fact(
            customer_id,
            memory_key
        )

        if existing_value:

            return update_fact(
                customer_id,
                memory_key,
                memory_value
            )
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO g116_spra_memory
            (
                customer_id,
                memory_key,
                memory_value,
                updated_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                customer_id,
                memory_key,
                memory_value,
                datetime.now().isoformat()
            )
        )

        conn.commit()

        log_event(
            "memory_write",
            {
                "tool": "remember_fact",
                "customer_id": customer_id,
                "memory_key": memory_key                
            }
        )

        return "Memory stored successfully."

    except Exception as e:

        log_event(
            "memory_write_failure",
            {
                "tool": "remember_fact",
                "error": str(e)
            }
        )

        return "Unable to store memory."

    finally:

        if 'conn' in locals():
            conn.close()


def retrieve_fact(
        customer_id,
        memory_key):
    log_event(
        "memory_call",
        {
            "tool": "retrieve_fact",
            "customer_id": customer_id,
            "memory_key": memory_key
        }
    )
    try:
        if not customer_exists(customer_id):

            log_event(
                "memory_validation_failure",
                {
                    "tool": "retrieve_fact",
                    "customer_id": customer_id,
                    "reason": "Customer not found"
                }
            )

            return "Customer not found."
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT memory_value
            FROM g116_spra_memory
            WHERE customer_id = ?
            AND memory_key = ?
            """,
            (
                customer_id,
                memory_key
            )
        )

        result = cursor.fetchone()

        if not result:
            return None

        log_event(
            "memory_read",
            {
                "tool": "retrieve_fact",
                "customer_id": customer_id,
                "memory_key": memory_key
            }
        )

        return result[0]

    except Exception as e:

        log_event(
            "memory_read_failure",
            {
                "tool": "retrieve_fact",
                "error": str(e)
            }
        )

        return "Memory not found."

    finally:

        if 'conn' in locals():
            conn.close()


def update_fact(
        customer_id,
        memory_key,
        memory_value):
    log_event(
        "memory_call",
        {
            "tool": "update_fact",
            "customer_id": customer_id,
            "memory_key": memory_key
        }
    )
    try:
        if not customer_exists(customer_id):
            log_event(
                "memory_validation_failure",
                {
                    "tool": "update_fact",
                    "customer_id": customer_id,
                    "reason": "Customer not found"
                }
            )

            return "Customer not found."
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE g116_spra_memory
            SET memory_value = ?,
                updated_at = ?
            WHERE customer_id = ?
            AND memory_key = ?
            """,
            (
                memory_value,
                datetime.now().isoformat(),
                customer_id,
                memory_key
            )
        )

        conn.commit()
        if cursor.rowcount == 0:
            return "Memory not found."
        log_event(
            "memory_update",
            {
                "tool": "update_fact",
                "customer_id": customer_id,
                "memory_key": memory_key,
                "memory_update": cursor.rowcount

            }
        )

        return "Memory updated successfully."

    except Exception as e:

        log_event(
            "memory_update_failure",
            {
                "tool": "update_fact",
                "error": str(e)
            }
        )

        return "Unable to update memory."

    finally:

        if 'conn' in locals():
            conn.close()


def forget_fact(
        customer_id,
        memory_key):
    log_event(
        "memory_call",
        {
            "tool": "forget_fact",
            "customer_id": customer_id,
            "memory_key": memory_key
        }
    )
    try:
        if not customer_exists(customer_id):
            log_event(
                "memory_validation_failure",
                {
                    "tool": "forget_fact",
                    "customer_id": customer_id,
                    "reason": "Customer not found"
                }
            )

            return "Customer not found."
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            DELETE
            FROM g116_spra_memory
            WHERE customer_id = ?
            AND memory_key = ?
            """,
            (
                customer_id,
                memory_key
            )
        )

        conn.commit()
        if cursor.rowcount == 0:

            return "Memory not found."
        log_event(
            "memory_delete",
            {
                "tool": "forget_fact",
                "customer_id": customer_id,
                "memory_key": memory_key,
                "memory_update": cursor.rowcount
            }
        )

        return "Memory forgotten successfully." 

    except Exception as e:

        log_event(
            "memory_delete_failure",
            {
                "tool": "forget_fact",
                "error": str(e)
            }
        )

        return "Unable to delete memory."

    finally:

        if 'conn' in locals():
            conn.close()


def get_customer_memories(
        customer_id):
    log_event(
        "memory_call",
        {
            "tool": "get_customer_memories",
            "customer_id": customer_id
        }
    )
    try:
        if not customer_exists(customer_id):
            log_event(
                "memory_validation_failure",
                {
                    "tool": "get_customer_memories",
                    "customer_id": customer_id,
                    "reason": "Customer not found"
                }
            )

            return "Customer not found."
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT memory_key,
                   memory_value
            FROM g116_spra_memory
            WHERE customer_id = ?
            """,
            (customer_id,)
        )

        rows = cursor.fetchall()

        memories = {}

        for row in rows:

            memories[row[0]] = row[1]

        return memories

    except Exception as e:

        log_event(
            "memory_read_failure",
            {
                "tool": "get_customer_memories",
                "error": str(e)
            }
        )

        return {}

    finally:

        if 'conn' in locals():
            conn.close()