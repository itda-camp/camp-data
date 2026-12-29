"""같은 일을 스레드 둘에게, 다시 프로세스 둘에게 시키고 count 를 비교한다."""
import os
from multiprocessing import Process
from threading import Thread

count = 0


def work():
    """count 를 1 씩 100번 올린다."""
    global count
    for _ in range(100):
        count += 1
    print(f"  process {os.getpid()} : count = {count}")


if __name__ == "__main__":
    print("처음 process", os.getpid())
    for Worker in [Thread, Process]:
        count = 0
        first, second = Worker(target=work), Worker(target=work)
        first.start()
        second.start()
        first.join()
        second.join()
        print(f"{Worker.__name__} 둘이 끝난 뒤 count = {count}")
