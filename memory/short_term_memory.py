# short_term_memory.py

from logger import log_event

WINDOW_SIZE = 5
MAX_TOKENS = 1500
conversation_history = []

def estimate_tokens(text):

    return max(
        1,
        len(str(text)) // 4
    )

def get_token_usage():

    total_tokens = 0

    for turn in conversation_history:

        total_tokens += estimate_tokens(
            turn["message"]
        )

    return total_tokens

def get_budget_status():

    used = get_token_usage()

    return {
        "budget": MAX_TOKENS,
        "used": used,
        "remaining":
        max(
            0,
            MAX_TOKENS - used
        )
    }

def add_turn(role, message):

    global conversation_history

    conversation_history.append(
        {
            "role": role,
            "message": message
        }
    )

    #
    # Window-size enforcement
    #
    while len(conversation_history) > WINDOW_SIZE:

        forgotten_turn = (
            conversation_history.pop(0)
        )

        log_event(
            "short_term_memory_eviction",
            {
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

        for turn in conversation_history:

            total_tokens += (
                estimate_tokens(
                    turn["message"]
                )
            )

        if total_tokens <= MAX_TOKENS:
            break

        forgotten_turn = (
            conversation_history.pop(0)
        )

        log_event(
            "token_budget_eviction",
            {
                "reason": "token_limit",
                "forgotten_role":
                forgotten_turn["role"]
            }
        )

    log_event(
        "short_term_memory_add",
        {
            "current_size":
            len(conversation_history),

            "estimated_tokens":
            total_tokens
        }
    )


def get_recent_context():
    """
    Returns all currently retained turns.
    """

    return conversation_history


def clear_short_term_memory():
    """
    Clears conversation history.
    """

    global conversation_history

    conversation_history = []

    log_event(
        "short_term_memory_clear",
        {}
    )


def get_memory_statistics():
    """
    Returns basic statistics useful for the report.
    """

    return {
        "window_size": WINDOW_SIZE,
        "stored_turns": len(conversation_history)
    }


def print_memory():
    """
    Helper method for testing.
    """

    print("\n=== SHORT TERM MEMORY ===")

    for idx, turn in enumerate(
        conversation_history,
        start=1
    ):

        print(
            f"{idx}. "
            f"{turn['role']}: "
            f"{turn['message']}"
        )

    print("=========================\n")
