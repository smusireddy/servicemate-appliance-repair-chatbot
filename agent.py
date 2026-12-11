import re
from llms.llm_parser import parse_request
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
    get_budget_status,
    clear_short_term_memory
)
from validators.retry_handler import (
    retry_operation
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

def get_intent_data(
    user_request,
    visit_id=None,
    appliance_id=None,
    visit_date=None
):

    parsed_request = parse_request(
        user_request
    )

    log_event(
        "llm_parse",
        parsed_request
    )

    intent = parsed_request.get(
        "intent",
        "unknown"
    )

    if not appliance_id:
        appliance_id = parsed_request.get(
            "appliance_id"
        )

    if not visit_date:
        visit_date = parsed_request.get(
            "visit_date"
        )
    if not visit_id:
        visit_id = parsed_request.get(
            "visit_id"
        )
    return (
        intent,
        visit_id,
        appliance_id,
        visit_date,
        parsed_request
    )

def react_agent(
    user_request,
    customer_id=None,
    appliance_id=None,
    visit_date=None,
    visit_id=None
):
    """
    Simple ReAct loop implementation.

    Thought -> Action -> Observation -> Response
    """

    try:
        request = user_request.lower()
        (
            intent,
            visit_id,
            appliance_id,
            visit_date,
            parsed_request
        ) = get_intent_data(
            user_request,
            visit_id,
            appliance_id,
            visit_date
        )
        if (
            conversation_state["pending_action"]
            and request in [
                "yes",
                "y",
                "confirm"
            ]
        ):
            return confirm_action(customer_id,
                user_request
            )
        if (
            conversation_state["pending_action"]
            and request in [
                "no",
                "n"
            ]
        ):
            return reject_action()
        add_turn(
            customer_id,
            "user",
            user_request
        )
        log_event(
            "agent_request",
            {
                "request": user_request
            }
        )
        
        # ----------------------------------
        # Warranty Check
        # ----------------------------------
        if (intent == "check_warranty"):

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
            if not appliance_id:
                return (
                    "Please provide an appliance ID "                        
                )
            result = retry_operation(
                    check_warranty,
                    3,
                    1,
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
                customer_id,
                "assistant",
                result
            )

            return result
        # ----------------------------------
        # Warranty + Booking
        # ----------------------------------
        elif (intent == "book_visit"):

            thought = (
                "Need warranty status before booking"
            )

            log_event(
                "react_thought",
                {
                    "thought": thought
                }
            )
            if not appliance_id:
                return (
                    "Please provide an appliance ID "
                )

            if not visit_date:
                return (
                    "Please provide a visit date "
                    "(YYYY-MM-DD)."
                )
            warranty_result = retry_operation(
                check_warranty,
                3,
                1,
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
                customer_id,
                "assistant",
                response
            )
            return response

        # ----------------------------------
        # Cancellation Request
        # ----------------------------------
        elif (intent == "show_bookings"):
                return get_future_booking(
                    customer_id
                )
        elif (intent == "cancel_visit"):

            thought = (
                "Need visit details before cancellation"
            )

            log_event(
                "react_thought",
                {
                    "thought": thought
                }
            )
            if not visit_id:
                return (
                    "Please provide an Visit ID "
                )
            visit = get_visit_details(
                customer_id,
                visit_id
            )

            if not visit:
                return "Visit not found."

            conversation_state["pending_action"] = (
                "cancel_visit"
            )
            
            conversation_state["pending_data"] = {
                "visit_id": visit_id
            }
            save_conversation_state()
            response = (
                f"Visit {visit_id} is scheduled for "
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
                customer_id,
                "assistant",
                response
            )
            return response
        # ----------------------------------
        # Remember Fact
        # ----------------------------------

        elif (intent == "remember_sms"):
            result = remember_fact(
                customer_id,
                "preferred_contact",
                "SMS"
            )
            add_turn(
                customer_id,
                "assistant",
                result
            )
            return result
        elif (intent == "remember_email"):
    
            result = remember_fact(
                customer_id,
                "preferred_contact",
                "EMAIL"
            )
            add_turn(
                customer_id,
                "assistant",
                result
            )
            return result
        # ----------------------------------
        # Retrieve Fact
        # ----------------------------------

        elif (intent == "show_preferred_contact"):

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

        elif (intent == "forget_preferred_contact"):

            return forget_fact(
                customer_id,
                "preferred_contact"
            )
        elif (intent == "show_recent_requests"):

            return str(
                get_recent_context(customer_id)
            )
        elif (intent == "memory_stats"):

            return str(
                get_memory_statistics(customer_id)
            )
        elif (intent == "memory_query"):

            memories = get_customer_memories(
                customer_id
            )

            if not memories:

                return (
                    "I do not currently have any "
                    "saved preferences for you."
                )

            return str(memories)
        elif (intent == "token_budget"):

            return str(
                get_budget_status(customer_id)
            )
        elif (intent == "logout"):
            clear_short_term_memory(
                    customer_id
                )
            conversation_state["pending_action"] = None
            conversation_state["pending_data"] = None

            save_conversation_state()

            return "LOGOUT"
        elif "test retry" in request:

            from tools.tools import (
                simulate_backend_failure
            )

            result = retry_operation(
                simulate_backend_failure,
                3,
                1
            )

            return result
        # ----------------------------------
        # Unsupported Request
        # ----------------------------------
        else:

            return ("""
                🤖 I couldn't understand that request.

                Here are some things you can try:

                🔹 Check warranty on A234

                🔹 Book service for A234 on 2026-12-20

                🔹 Show bookings

                🔹 Cancel visit 12345678

                🔹 Remember contact SMS

                💡 You can also ask:
                • Show preferred contact
                • What do you remember about me
                • Show recent requests
                • Memory stats
                """ )

    except Exception as e:

        log_event(
            "agent_failure",
            {
                "error": str(e)
            }
        )

        return "Unable to process request."


def confirm_action(customer_id,user_confirmation):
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

            result = retry_operation(
                book_visit,
                3,
                1,
                pending_data["customer_id"],
                pending_data["appliance_id"],
                pending_data["visit_date"]
            )

        # Cancellation confirmation
        elif pending_action == "cancel_visit":

            result = retry_operation(
                cancel_visit,
                3,
                1,
                customer_id,
                pending_data["visit_id"]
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
        add_turn(
            customer_id,
            "assistant",
            result
        )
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
