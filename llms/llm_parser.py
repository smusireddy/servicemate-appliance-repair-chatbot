import json
import re
from pathlib import Path
import time
import ollama


PROMPT_FILE = (
    Path(__file__).parent
    / "prompts"
    / "system_prompt_v2.txt"
)


DEFAULT_RESPONSE = {
    "intent": "unknown",
    "visit_id": None,
    "appliance_id": None,
    "visit_date": None,
    "requires_confirmation": False,
    "confidence": 0.0
}


VALID_INTENTS = [
    "check_warranty",
    "book_visit",
    "cancel_visit",
    "show_bookings",
    "remember_sms",
    "remember_email",
    "show_preferred_contact",
    "forget_preferred_contact",
    "memory_query",
    "memory_stats",
    "show_recent_requests",
    "token_budget",
    "logout",
    "unknown"
]


def load_prompt():

    with open(
        PROMPT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return file.read()


def extract_json(raw_text):
    """
    Extract JSON object even if model
    wraps it inside markdown.
    """

    match = re.search(
        r"\{.*\}",
        raw_text,
        re.DOTALL
    )

    if not match:
        raise ValueError(
            "No JSON found"
        )

    return match.group(0)


def validate_result(result):
    """
    Business validation of model output.
    """

    if not isinstance(
        result,
        dict
    ):
        return DEFAULT_RESPONSE

    intent = result.get(
        "intent",
        "unknown"
    )

    if intent not in VALID_INTENTS:
        print(
            f"Invalid intent: {intent}"
        )

        return DEFAULT_RESPONSE

    result.setdefault(
        "appliance_id",
        None
    )

    result.setdefault(
        "visit_date",
        None
    )

    result.setdefault(
        "requires_confirmation",
        False
    )

    result.setdefault(
        "confidence",
        0.0
    )

    return result


def parse_request(
    user_request,
    model="llama3.2:3b"
):
    """
    Convert user request into
    structured JSON.
    """

    try:
        start = time.time()
        response = ollama.chat(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": load_prompt()
                },
                {
                    "role": "user",
                    "content": user_request
                }
            ]
        )
        elapsed = time.time() - start

        print(
            f"\nResponse Time: {elapsed:.2f}s"
        )
        raw_content = (
            response["message"]["content"]
            .strip()
        )

        print(
            "\nRAW LLM RESPONSE:\n"
        )
        print(
            raw_content
        )

        json_text = extract_json(
            raw_content
        )

        parsed = json.loads(
            json_text
        )

        validated = validate_result(
            parsed
        )

        return validated

    except Exception as e:

        print(
            "\nLLM PARSE ERROR:"
        )
        print(e)

        return DEFAULT_RESPONSE


if __name__ == "__main__":

    while True:

        request = input(
            "\nRequest: "
        )

        if request.lower() in [
            "quit",
            "exit"
        ]:
            break

        result = parse_request(
            request
        )

        print(
            "\nPARSED OUTPUT:"
        )

        print(
            json.dumps(
                result,
                indent=4
            )
        )

