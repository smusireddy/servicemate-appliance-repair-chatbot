# short_term_memory.py

from logger import log_event

WINDOW_SIZE = 5
MAX_TOKENS = 1500

# Customer-specific conversation history
conversation_history = {}


def estimate_tokens(text):

    return max(
        1,
        len(str(text)) // 4
    )


def get_token_usage(customer_id):

    customer_history = (
        conversation_history.get(
            customer_id,
            []
        )
    )

    total_tokens = 0

    for turn in customer_history:

        total_tokens += estimate_tokens(
            turn["message"]
        )

    return total_tokens


def get_budget_status(customer_id):

    used = get_token_usage(
        customer_id
    )

    return {
        "budget": MAX_TOKENS,
        "used": used,
        "remaining": max(
            0,
            MAX_TOKENS - used
        )
    }


def add_turn(
    customer_id,
    role,
    message
):

    global conversation_history

    if customer_id not in conversation_history:

        conversation_history[
            customer_id
        ] = []

    customer_history = (
        conversation_history[
            customer_id
        ]
    )

    customer_history.append(
        {
            "role": role,
            "message": message
        }
    )

    #
    # Window-size enforcement
    #
    while len(customer_history) > WINDOW_SIZE:

        forgotten_turn = (
            customer_history.pop(0)
        )

        log_event(
            "short_term_memory_eviction",
            {
                "customer_id": customer_id,
                "reason": "window_limit",
                "forgotten_role":
                forgotten_turn["role"]
            }
        )

    #
    # Token-budget enforcement
    #
    while True:

        total_tokens = 0

        for turn in customer_history:

            total_tokens += (
                estimate_tokens(
                    turn["message"]
                )
            )

        if total_tokens <= MAX_TOKENS:
            break

        forgotten_turn = (
            customer_history.pop(0)
        )

        log_event(
            "token_budget_eviction",
            {
                "customer_id": customer_id,
                "reason": "token_limit",
                "forgotten_role":
                forgotten_turn["role"]
            }
        )

    log_event(
        "short_term_memory_add",
        {
            "customer_id": customer_id,
            "current_size":
            len(customer_history),
            "estimated_tokens":
            total_tokens
        }
    )


def get_recent_context(customer_id):
    """
    Returns retained turns
    for the specified customer.
    """

    return conversation_history.get(
        customer_id,
        []
    )


def clear_short_term_memory(customer_id):
    """
    Clears memory for a single customer.
    """

    global conversation_history

    conversation_history.pop(
        customer_id,
        None
    )

    log_event(
        "short_term_memory_clear",
        {
            "customer_id": customer_id
        }
    )


def get_memory_statistics(customer_id):
    """
    Returns customer-specific
    memory statistics.
    """

    return {
        "customer_id": customer_id,
        "window_size": WINDOW_SIZE,
        "stored_turns": len(
            conversation_history.get(
                customer_id,
                []
            )
        ),
        "token_usage":
        get_token_usage(
            customer_id
        )
    }


def print_memory(customer_id):
    """
    Helper method for testing.
    """

    customer_history = (
        conversation_history.get(
            customer_id,
            []
        )
    )

    print(
        f"\n=== SHORT TERM MEMORY ({customer_id}) ==="
    )

    for idx, turn in enumerate(
        customer_history,
        start=1
    ):

        print(
            f"{idx}. "
            f"{turn['role']}: "
            f"{turn['message']}"
        )

    print(
        "=====================================\n"
    )