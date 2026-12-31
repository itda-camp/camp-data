"""nginx 가 보낼 곳을 바꾼다.

    uv run python switch.py green   web-green 을 확인한 뒤 옮긴다
    uv run python switch.py blue    되돌린다
"""
import re
import subprocess
import sys
from pathlib import Path

CONF = Path("nginx/default.conf")
CHECK = "import httpx; httpx.get('http://localhost:8000/healthz').raise_for_status()"


def compose(*args):
    """docker compose 명령을 돌리고, 실패하면 여기서 멈춘다."""
    subprocess.run(["docker", "compose", *args], check=True)


color = sys.argv[1]
compose("exec", f"web-{color}", "python", "-c", CHECK)
text = CONF.read_text(encoding="utf-8")
CONF.write_text(re.sub(r"server web-\w+:8000;", f"server web-{color}:8000;", text), encoding="utf-8", newline="\n")
compose("exec", "nginx", "nginx", "-t")
compose("exec", "nginx", "nginx", "-s", "reload")
print(f"web-{color} 로 옮겼다")
