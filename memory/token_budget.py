from memory.short_term_memory import (
    get_recent_context
)

# Approximation:
# 1 token ≈ 4 characters
TOKEN_BUDGET = 4000

CONTEXT_SHARE = {
    "system_prompt": 1000,
    "short_term_memory": 1500,
    "long_term_memory": 500,
    "tool_results": 500,
    "response": 500
}


def estimate_tokens(text):

    if not text:
        return 0

    return max(
        1,
        len(str(text)) // 4
    )


def get_context_token_usage():

    context = get_recent_context()

    total = 0

    for turn in context:

        total += estimate_tokens(
            turn["message"]
        )

    return total


def is_budget_exceeded():

    used_tokens = (
        get_context_token_usage()
    )

    return (
        used_tokens >
        CONTEXT_SHARE[
            "short_term_memory"
        ]
    )


def get_budget_status():

    used_tokens = (
        get_context_token_usage()
    )

    return {
        "budget":
        CONTEXT_SHARE[
            "short_term_memory"
        ],
        "used":
        used_tokens,
        "remaining":
        max(
            0,
            CONTEXT_SHARE[
                "short_term_memory"
            ] - used_tokens
        )
    }