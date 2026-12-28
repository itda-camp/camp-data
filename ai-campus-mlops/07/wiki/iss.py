"""우주정거장의 위치를 30초마다 받아 지표로 8002 포트의 /metrics 에 낸다."""
import time

from iss_api import fetch
from prometheus_client import Counter, Gauge, Histogram, start_http_server

FETCHES = Counter("iss_fetches_total", "받아 온 횟수", ["result"])
SECONDS = Histogram("iss_fetch_seconds", "한 번 받아 오는 데 걸린 시간(초)")
LATITUDE = Gauge("iss_latitude_degrees", "위도(도)")
LONGITUDE = Gauge("iss_longitude_degrees", "경도(도)")
ALTITUDE = Gauge("iss_altitude_kilometers", "고도(km)")
DAYLIGHT = Gauge("iss_daylight", "햇빛을 받으면 1, 지구의 그림자 안이면 0")

start_http_server(8002)
while True:
    try:
        with SECONDS.time():
            iss = fetch()
        LATITUDE.set(iss["latitude"])
        LONGITUDE.set(iss["longitude"])
        ALTITUDE.set(iss["altitude"])
        DAYLIGHT.set(iss["visibility"] == "daylight")
        FETCHES.labels("ok").inc()
    except OSError:
        FETCHES.labels("error").inc()
        for gauge in (LATITUDE, LONGITUDE, ALTITUDE, DAYLIGHT):
            gauge.set(float("nan"))
    time.sleep(30)
