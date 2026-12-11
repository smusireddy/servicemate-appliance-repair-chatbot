import re
from logger import log_event
import json
import os
from tools.tools import (
    check_warranty,
    book_visit,
    cancel_visit,
    get_visit_details,
    get_future_booking,
    future_booking_exists
)

from memory.memory import (
    remember_fact,
    retrieve_fact,
    forget_fact,
    get_customer_memories
)

from memory.short_term_memory import (
    add_turn,
    get_recent_context,
    get_memory_statistics,
    get_budget_status
)



BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

STATE_FILE = os.path.join(
    BASE_DIR,
    "state",
    "g116_spra_session_state.json"
)

# Stores pending actions that require confirmation
conversation_state = {
    "pending_action": None,
    "pending_data": None
}


def react_agent(
    user_request,
    customer_id=None,
    appliance_id=None,
    visit_date=None
):
    """
    Simple ReAct loop implementation.

    Thought -> Action -> Observation -> Response
    """

    try:
        
        request = user_request.lower()
        
        if (
            conversation_state["pending_action"]
            and request in [
                "yes",
                "y",
                "confirm"
            ]
        ):
            return confirm_action(
                user_request
            )
        add_turn(
            "user",
            user_request
        )
        log_event(
            "agent_request",
            {
                "request": user_request
            }
        )

        if not appliance_id:
            appliance_id = extract_appliance_id(
                user_request
            )

        if not visit_date:
            visit_date = extract_visit_date(
                user_request
            )

            

        # ----------------------------------
        # Warranty Check
        # ----------------------------------
        if "warranty" in request and "book" not in request:

            thought = "Need warranty information"
            
            log_event(
                "react_thought",
                {
                    "thought": thought
                }
            )

            log_event(
                "react_action",
                {
                    "tool": "check_warranty",
                    "appliance_id": appliance_id
                }
            )

            result = check_warranty(
                customer_id,
                appliance_id
            )

            log_event(
                "react_observation",
                {
                    "result": result
                }
            )

            add_turn(
                "assistant",
                result
            )

            return result
        # ----------------------------------
        # Warranty + Booking
        # ----------------------------------
        elif "warranty" in request and "book" in request:

            thought = (
                "Need warranty status before booking"
            )

            log_event(
                "react_thought",
                {
                    "thought": thought
                }
            )

            warranty_result = check_warranty(
                customer_id,
                appliance_id
            )

            log_event(
                "react_observation",
                {
                    "tool": "check_warranty",
                    "result": warranty_result
                }
            )

            if future_booking_exists(
                customer_id,
                appliance_id
            ):
                response = (
                    f"{warranty_result}\n\n"
                )
                return (
                    f"A future booking already exists "
                    f"for appliance {appliance_id}. "
                    "Please cancel the existing booking "
                    "before scheduling another visit."
                )

            # Save booking request for confirmation
            conversation_state["pending_action"] = (
                "book_visit"
            )

            conversation_state["pending_data"] = {
                "customer_id": customer_id,
                "appliance_id": appliance_id,
                "visit_date": visit_date
            }
            save_conversation_state()
            response = (
                f"{warranty_result}\n\n"
                "Would you like me to confirm "
                "the technician booking?"
            )

            log_event(
                "agent_response",
                {
                    "response": response
                }
            )
            add_turn(
                "assistant",
                response
            )
            return response

        # ----------------------------------
        # Cancellation Request
        # ----------------------------------
        elif (
                "show bookings" in request
                or "my bookings" in request
                or "upcoming bookings" in request
            ):
                return get_future_booking(
                    customer_id
                )
        elif "cancel" in request:

            thought = (
                "Need visit details before cancellation"
            )

            log_event(
                "react_thought",
                {
                    "thought": thought
                }
            )

            visit = get_visit_details(
                customer_id,
                appliance_id
            )

            if not visit:
                return "Visit not found."

            conversation_state["pending_action"] = (
                "cancel_visit"
            )
            
            conversation_state["pending_data"] = {
                "appliance_id": appliance_id
            }
            save_conversation_state()
            response = (
                f"Visit for {appliance_id} is scheduled for "
                f"{visit['visit_date']}.\n\n"
                "Are you sure you want to cancel it?"
            )

            log_event(
                "agent_response",
                {
                    "response": response
                }
            )
            add_turn(
                "assistant",
                response
            )
            return response
        # ----------------------------------
        # Remember Fact
        # ----------------------------------

        elif ("remember" in request or "save" in request) and "sms" in request in request:
            result = remember_fact(
                customer_id,
                "preferred_contact",
                "SMS"
            )

            return result
        elif ("remember" in request or "save" in request) and "email" in request in request:
    
            result = remember_fact(
                customer_id,
                "preferred_contact",
                "EMAIL"
            )

            return result
        # ----------------------------------
        # Retrieve Fact
        # ----------------------------------

        elif "show preferred contact" in request:

            result = retrieve_fact(
                customer_id,
                "preferred_contact"
            )

            if not result:
                return "Memory not found."

            return (
                f"Your preferred contact "
                f"method is {result}."
            )
        # ----------------------------------
        # Forget Fact
        # ----------------------------------

        elif ("forget preferred contact" in request
            or "clear preferred contact" in request
            or "remove contact preference" in request):

            return forget_fact(
                customer_id,
                "preferred_contact"
            )
        elif "show recent requests" in request:

            return str(
                get_recent_context()
            )
        elif "memory stats" in request:

            return str(
                get_memory_statistics()
            )
        elif "what do you remember about me" in request:

            memories = get_customer_memories(
                customer_id
            )

            if not memories:

                return (
                    "I do not currently have any "
                    "saved preferences for you."
                )

            return str(memories)
        elif "token budget" in request:

            return str(
                get_budget_status()
            )
        elif request == "logout":

            conversation_state["pending_action"] = None
            conversation_state["pending_data"] = None

            save_conversation_state()

            return "LOGOUT"
        # ----------------------------------
        # Unsupported Request
        # ----------------------------------
        else:

            return (
                "I can help with warranty checks, "
                "technician bookings and "
                "visit cancellations."
            )

    except Exception as e:

        log_event(
            "agent_failure",
            {
                "error": str(e)
            }
        )

        return "Unable to process request."


def confirm_action(user_confirmation):
    user_confirmation = (
        user_confirmation.strip().lower()
    )
    
    if user_confirmation not in [
        "yes",
        "y",
        "confirm"
    ]:
        return "Action not confirmed."

    try:

        pending_action = (
            conversation_state["pending_action"]
        )
        
        pending_data = (
            conversation_state["pending_data"]
        )
        
        if not pending_action:
            return (
                "No action pending confirmation."
            )

        # Booking confirmation
        if pending_action == "book_visit":

            result = book_visit(
                pending_data["customer_id"],
                pending_data["appliance_id"],
                pending_data["visit_date"]
            )

        # Cancellation confirmation
        elif pending_action == "cancel_visit":

            result = cancel_visit(
                pending_data["appliance_id"]
            )

        else:

            result = (
                "Unknown pending action."
            )

        log_event(
            "confirmation_executed",
            {
                "action": pending_action
            }
        )

        conversation_state["pending_action"] = None
        conversation_state["pending_data"] = None
        save_conversation_state()
        return result

    except Exception as e:

        log_event(
            "confirmation_failure",
            {
                "error": str(e)
            }
        )

        return (
            "Unable to complete confirmation."
        )


def reject_action():
    """
    Cancels any pending action.
    """

    conversation_state["pending_action"] = None
    conversation_state["pending_data"] = None
    save_conversation_state()
    log_event(
        "action_rejected",
        {}
    )

    return "Action cancelled."

def save_conversation_state1():

    try:

        with open(
                STATE_FILE,
                "w",
                encoding="utf-8"
        ) as file:

            json.dump(
                conversation_state,
                file,
                indent=4
            )

        log_event(
            "state_saved",
            {}
        )

    except Exception as e:

        log_event(
            "state_save_failure",
            {
                "error": str(e)
            }
        )

def save_conversation_state():

    try:

        print("Saving state...")
        print(conversation_state)

        with open(
                STATE_FILE,
                "w",
                encoding="utf-8"
        ) as file:

            json.dump(
                conversation_state,
                file,
                indent=4
            )

        print("State saved successfully")

        log_event(
            "state_saved",
            {}
        )

    except Exception as e:

        print("Save failed:", str(e))

        log_event(
            "state_save_failure",
            {
                "error": str(e)
            }
        )

def load_conversation_state():

    global conversation_state

    try:

        if os.path.exists(
            STATE_FILE
        ):

            with open(
                    STATE_FILE,
                    "r",
                    encoding="utf-8"
            ) as file:

                conversation_state = (
                    json.load(file)
                )

            log_event(
                "state_loaded",
                {}
            )

    except Exception as e:

        log_event(
            "state_load_failure",
            {
                "error": str(e)
            }
        )

def extract_appliance_id(user_request):
    match = re.search(
        r"\bA\d+\b",
        user_request.upper()
    )

    if match:
        return match.group()

    return None

def extract_visit_date(user_request):
    match = re.search(
        r"\b\d{4}-\d{2}-\d{2}\b",
        user_request
    )

    if match:
        return match.group()

    return None

load_conversation_state()
