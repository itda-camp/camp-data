"""app.py 와 같다. /metrics 에서 모든 프로세스의 값을 합친다."""
import os

from prometheus_client import CollectorRegistry, Counter, make_wsgi_app
from prometheus_client.multiprocess import MultiProcessCollector

VISITS = Counter("visits_total", "받은 요청 수")
registry = CollectorRegistry()
MultiProcessCollector(registry)
metrics = make_wsgi_app(registry)


def app(environ, start_response):
    """/metrics 면 지표를, 아니면 답한 프로세스의 번호를 돌려준다."""
    if environ["PATH_INFO"] == "/metrics":
        return metrics(environ, start_response)
    VISITS.inc()
    start_response("200 OK", [("Content-Type", "text/plain")])
    return [f"process {os.getpid()}".encode()]
