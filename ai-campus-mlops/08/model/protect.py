# /// script
# requires-python = ">=3.11"
# dependencies = ["cryptography"]
# ///
"""모델 파일을 지킨다: uv run --script protect.py keys | hash | sign | encrypt"""
import hashlib
import sys
from pathlib import Path

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

MODEL = Path("model.joblib")


def keys():
    """서명할 key 한 쌍과 암호화 key 를 만든다."""
    private = Ed25519PrivateKey.generate()
    Path("private.pem").write_bytes(private.private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()))
    Path("public.pem").write_bytes(private.public_key().public_bytes(ser.Encoding.PEM, ser.PublicFormat.SubjectPublicKeyInfo))
    Path("model.key").write_bytes(Fernet.generate_key())


def hash():
    """모델 파일의 sha256 을 적는다."""
    Path("model.sha256").write_text(hashlib.sha256(MODEL.read_bytes()).hexdigest())


def sign():
    """private key 로 모델 파일에 서명한다."""
    private = ser.load_pem_private_key(Path("private.pem").read_bytes(), None)
    Path("model.sig").write_bytes(private.sign(MODEL.read_bytes()))


def encrypt():
    """모델 파일을 암호화한 model.enc 를 만든다."""
    Path("model.enc").write_bytes(Fernet(Path("model.key").read_bytes()).encrypt(MODEL.read_bytes()))


{"keys": keys, "hash": hash, "sign": sign, "encrypt": encrypt}[sys.argv[1]]()
print(sys.argv[1], "끝")
