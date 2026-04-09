import base64
import json

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    PublicFormat,
)

from app.core.config import settings


def _get_private_key() -> Ed25519PrivateKey:
    seed = settings.secret_key[:32].encode().ljust(32, b"0")
    return Ed25519PrivateKey.from_private_bytes(seed)


def get_public_key_bytes() -> bytes:
    return _get_private_key().public_key().public_bytes(
        Encoding.Raw, PublicFormat.Raw
    )


def sign_artifact(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    signature = _get_private_key().sign(canonical.encode())
    return base64.b64encode(signature).decode()


def verify_signature(payload: dict, signature_b64: str) -> bool:
    try:
        public_key: Ed25519PublicKey = _get_private_key().public_key()
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        sig_bytes = base64.b64decode(signature_b64)
        public_key.verify(sig_bytes, canonical.encode())
        return True
    except Exception:
        return False