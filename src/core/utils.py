import time
from typing import Callable, Iterable, TypeVar, Tuple, Type

T = TypeVar("T")


def retry(
    operation: Callable[[], T],
    delays: Iterable[float],
    exceptions: Type[BaseException] | Tuple[Type[BaseException], ...] = Exception,
    on_retry: Callable[[int, BaseException], None] | None = None,
) -> T:
    """
    Выполняет операцию с повторными попытками при возникновении исключений.

    Args:
        operation: Функция без аргументов, которую нужно выполнить.
        delays: Последовательность задержек (в секундах) между попытками.
                Количество попыток = len(delays) + 1.
        exceptions: Тип(ы) исключений, при которых делать retry.
        on_retry: Коллбэк, вызываемый перед ожиданием следующей попытки.
                  Получает номер попытки (начиная с 1) и само исключение.

    Returns:
        Результат выполнения operation.

    Raises:
        Последнее возникшее исключение, если все попытки исчерпаны.
    """

    last_exception: BaseException | None = None

    for attempt, delay in enumerate(delays, start=1):
        try:
            return operation()
        except exceptions as exc:
            last_exception = exc

            if on_retry:
                on_retry(attempt, exc)

            time.sleep(delay)

    # Последняя попытка без перехвата — если упадёт, пробросит исключение наружу
    return operation()
