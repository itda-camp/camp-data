"""요청을 받을 때마다 VISITS 를 1 올리고, /metrics 로 지표를 제공하는 웹 서버."""
import os

from prometheus_client import Counter, make_wsgi_app

VISITS = Counter("visits_total", "받은 요청 수")
metrics = make_wsgi_app()


def app(environ, start_response):
    """/metrics 면 지표를, 아니면 답한 프로세스의 번호를 돌려준다."""
    if environ["PATH_INFO"] == "/metrics":
        return metrics(environ, start_response)
    VISITS.inc()
    start_response("200 OK", [("Content-Type", "text/plain")])
    return [f"process {os.getpid()}".encode()]
