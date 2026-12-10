from logger import log_event
import json
import os
from tools.tools import (
    check_warranty,
    book_visit,
    cancel_visit,
    get_visit_details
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
@@ -11,13 +33,6 @@
"state",
"g116_spra_session_state.json"
)
from tools.tools import (
    check_warranty,
    book_visit,
    cancel_visit,
    get_visit_details
)


# Stores pending actions that require confirmation
conversation_state = {
@@ -42,7 +57,10 @@ def react_agent(
try:

request = user_request.lower()

        add_turn(
            "user",
            user_request
        )
log_event(
"agent_request",
{
@@ -134,7 +152,10 @@ def react_agent(
"response": response
}
)

            add_turn(
                "assistant",
                response
            )
return response

# ----------------------------------
@@ -180,9 +201,91 @@ def react_agent(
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

        elif "remember contact sms" in request:

            result = remember_fact(
                customer_id,
                "preferred_contact",
                "SMS"
            )

            return result
        elif "remember contact email" in request:
    
            result = remember_fact(
                customer_id,
                "preferred_contact",
                "EMAIL"
            )

            return result
        # ----------------------------------
        # Retrieve Fact
        # ----------------------------------

        elif "preferred contact" in request:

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

        elif "forget" in request:

            return forget_fact(
                customer_id,
                "preferred_contact"
            )
        elif "show short memory" in request:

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
               
# ----------------------------------
# Unsupported Request
# ----------------------------------
