from logger import log_event
import time


def retry_operation(
    operation,
    max_retries=3,
    delay_seconds=1,
    *args,
    **kwargs
):

    last_exception = None

    for attempt in range(
        1,
        max_retries + 1
    ):

        try:

            result = operation(
                *args,
                **kwargs
            )

            log_event(
                "retry_success",
                {
                    "attempt": attempt
                }
            )

            return result

        except Exception as e:

            last_exception = e

            log_event(
                "retry_attempt",
                {
                    "attempt": attempt,
                    "error": str(e)
                }
            )

            if attempt < max_retries:

                time.sleep(
                    delay_seconds
                )

    raise last_exception