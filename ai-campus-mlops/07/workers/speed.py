"""기다리는 일과 계산하는 일을 네 번씩, 세 가지 방법으로 시키고 걸린 시간을 잰다."""
import time
from multiprocessing import Process
from threading import Thread


def wait():
    """1초 동안 기다린다. DB 나 다른 서버의 답을 기다리는 것과 같다."""
    time.sleep(1)


def compute():
    """숫자를 3천만 번 더한다. 걸리는 시간은 PC 마다 다르다."""
    total = 0
    for number in range(30_000_000):
        total += number


def one_by_one(job):
    """하나가 끝나면 다음 것을 한다."""
    for _ in range(4):
        job()


def together(Worker, job):
    """넷을 동시에 실행하고 모두 끝날 때까지 기다린다."""
    workers = [Worker(target=job) for _ in range(4)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()


if __name__ == "__main__":
    for job in [wait, compute]:
        start = time.time()
        one_by_one(job)
        print(f"{job.__name__} 차례로     {time.time() - start:.1f}초")
        for Worker in [Thread, Process]:
            start = time.time()
            together(Worker, job)
            print(f"{job.__name__} {Worker.__name__} 넷  {time.time() - start:.1f}초")
