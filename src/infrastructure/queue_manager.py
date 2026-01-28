from queue import Queue

# Очередь путей к файлам, ожидающих обработки worker'ом
file_queue: Queue[str] = Queue()
