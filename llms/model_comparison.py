import time
from llm_parser import parse_request
from collections import defaultdict


TEST_CASES = [

    # Warranty
    {
        "request": "Check warranty on A101",
        "expected": "check_warranty"
    },
    {
        "request": "Is A101 under warranty",
        "expected": "check_warranty"
    },
    {
        "request": "Warranty status for A205",
        "expected": "check_warranty"
    },
    {
        "request": "Check warranty",
        "expected": "check_warranty"
    },

    # Booking
    {
        "request": "Book A101 on 2026-12-20",
        "expected": "book_visit"
    },
    {
        "request": "Schedule service for A101 on 2026-12-20",
        "expected": "book_visit"
    },
    {
        "request": "Need technician visit for A101 on 2026-12-20",
        "expected": "book_visit"
    },
    {
        "request": "Book service",
        "expected": "book_visit"
    },

    # Warranty + Booking
    {
        "request": "Check warranty and book for A101 on 2026-12-20",
        "expected": "book_visit"
    },
    {
        "request": "Verify warranty and schedule visit for A205 on 2026-12-25",
        "expected": "book_visit"
    },

    # Cancellation
    {
        "request": "Cancel A101",
        "expected": "cancel_visit"
    },
    {
        "request": "Cancel my booking for A205",
        "expected": "cancel_visit"
    },
    {
        "request": "I want to cancel technician visit",
        "expected": "cancel_visit"
    },

    # Booking Retrieval
    {
        "request": "Show bookings",
        "expected": "show_bookings"
    },
    {
        "request": "Show my future bookings",
        "expected": "show_bookings"
    },
    {
        "request": "Do I have any appointments",
        "expected": "show_bookings"
    },

    # Memory SMS
    {
        "request": "Remember contact SMS",
        "expected": "remember_sms"
    },
    {
        "request": "Save SMS as preferred contact",
        "expected": "remember_sms"
    },
    {
        "request": "Use SMS notifications",
        "expected": "remember_sms"
    },

    # Memory Email
    {
        "request": "Remember contact email",
        "expected": "remember_email"
    },
    {
        "request": "Save email as preferred contact",
        "expected": "remember_email"
    },
    {
        "request": "Use email notifications",
        "expected": "remember_email"
    },

    # Preferred Contact
    {
        "request": "Show preferred contact",
        "expected": "show_preferred_contact"
    },
    {
        "request": "What is my preferred contact method",
        "expected": "show_preferred_contact"
    },

    # Forget Contact
    {
        "request": "Forget preferred contact",
        "expected": "forget_preferred_contact"
    },
    {
        "request": "Clear contact preference",
        "expected": "forget_preferred_contact"
    },
    {
        "request": "Remove contact preference",
        "expected": "forget_preferred_contact"
    },

    # Memory
    {
        "request": "What do you remember about me",
        "expected": "memory_query"
    },
    {
        "request": "Tell me my saved preferences",
        "expected": "memory_query"
    },

    # Memory Statistics
    {
        "request": "Memory stats",
        "expected": "memory_stats"
    },
    {
        "request": "Show memory statistics",
        "expected": "memory_stats"
    },

    # Short-term Memory
    {
        "request": "Show recent requests",
        "expected": "show_recent_requests"
    },
    {
        "request": "Recent conversation history",
        "expected": "show_recent_requests"
    },

    # Token Budget
    {
        "request": "Token budget",
        "expected": "token_budget"
    },
    {
        "request": "Show token usage",
        "expected": "token_budget"
    },

    # Logout
    {
        "request": "Logout",
        "expected": "logout"
    },

    # Unknown
    {
        "request": "What is the weather today",
        "expected": "unknown"
    },
    {
        "request": "Tell me a joke",
        "expected": "unknown"
    }
]


MODELS = [
    "llama3.2:3b",
    "gemma2:2b"
]


def evaluate_model(model):
    intent_metrics = defaultdict(
        lambda: {
            "total": 0,
            "correct": 0
        }
    )
    print("\n" + "=" * 80)
    print(f"MODEL: {model}")
    print("=" * 80)

    correct = 0
    total_time = 0

    results = []

    for test in TEST_CASES:

        start_time = time.time()

        response = parse_request(
            test["request"],
            model=model
        )

        elapsed = (
            time.time() - start_time
        )

        total_time += elapsed

        predicted = response.get(
            "intent",
            "unknown"
        )

        is_correct = (
            predicted ==
            test["expected"]
        )

        expected = test["expected"]

        intent_metrics[
            expected
        ]["total"] += 1

        if is_correct:

            intent_metrics[
                expected
            ]["correct"] += 1

        if is_correct:
            correct += 1

        results.append(
            {
                "request": test["request"],
                "expected": test["expected"],
                "predicted": predicted,
                "correct": is_correct,
                "time": round(
                    elapsed,
                    2
                )
            }
        )

    accuracy = (
        correct / len(TEST_CASES)
    ) * 100

    avg_time = (
        total_time /
        len(TEST_CASES)
    )

    print(
        "\nPER-INTENT ACCURACY"
    )

    print("-" * 60)

    for intent, stats in (
        intent_metrics.items()
    ):

        intent_accuracy = (
            stats["correct"]
            / stats["total"]
        ) * 100

        print(
            f"{intent:25}"
            f"{intent_accuracy:6.2f}% "
            f"({stats['correct']}"
            f"/{stats['total']})"
        )
        
    print(
        f"\nAccuracy: "
        f"{accuracy:.2f}%"
    )

    print(
        f"Average Response Time: "
        f"{avg_time:.2f}s"
    )

    print("\nDetailed Results:\n")

    for result in results:

        status = (
            "PASS"
            if result["correct"]
            else "FAIL"
        )

        print(
            f"[{status}] "
            f"{result['request']}"
        )

        print(
            f"Expected : "
            f"{result['expected']}"
        )

        print(
            f"Predicted: "
            f"{result['predicted']}"
        )

        print(
            f"Time     : "
            f"{result['time']}s"
        )

        print("-" * 60)

    return {
        "model": model,
        "accuracy": round(
            accuracy,
            2
        ),
        "avg_time": round(
            avg_time,
            2
        ),
        "intent_metrics":
            dict(intent_metrics)
    }



if __name__ == "__main__":

    summary = []

    for model in MODELS:

        results = evaluate_model(
            model
        )

        summary.append(
            results
        )

    print("\n")
    print("=" * 80)
    print("FINAL COMPARISON")
    print("=" * 80)

    for result in summary:

        print(
            f"{result['model']}"
        )

        print(
            f"Accuracy : "
            f"{result['accuracy']}%"
        )

        print(
            f"Avg Time : "
            f"{result['avg_time']}s"
        )

        print("-" * 40)