import time


def retry(operation, delays, exceptions=Exception, on_retry=None):
    for attempt, delay in enumerate(delays, start=1):
        try:
            return operation()
        except exceptions as e:
            if on_retry:
                on_retry(attempt, e)
            time.sleep(delay)

    return operation()
