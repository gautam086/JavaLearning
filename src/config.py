"""
Settings from .env - host/port and all secrets, nothing in code.
Mirrors Credentials.qfl / the UFT per-user .env.<EmployeeID> model.
"""
import os

import pyotp
from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    val = os.environ.get(name, "").strip()
    if not val:
        raise RuntimeError(
            f"Required environment variable {name} is not set. "
            f"Copy .env.example to .env and fill it in (never commit .env)."
        )
    return val


class Settings:
    def __init__(self) -> None:
        self.host = _require("FISERV_HOST")
        self.port = os.environ.get("FISERV_PORT", "23").strip() or "23"
        self.env = os.environ.get("UFT_ENV", "UAT").strip() or "UAT"
        # Credentials are OPTIONAL - signon is kept out of the harness for now.
        # They stay here only so a separate signon helper can use them later.
        self.username = os.environ.get("UFT_TEST_USERNAME", "").strip()
        self.password = os.environ.get("UFT_TEST_PASSWORD", "").strip()
        self._totp_secret = os.environ.get("UFT_TOTP_SECRET", "").strip()

    @property
    def host_port(self) -> str:
        return f"{self.host}:{self.port}"

    def totp_now(self) -> str:
        if not self._totp_secret:
            raise RuntimeError("UFT_TOTP_SECRET not set")
        return pyotp.TOTP(self._totp_secret).now()
