"""
Settings from the environment / .env.

Reads the SAME variable names you already `set` in cmd for the Robot POC
(MF_HOST, MF_CERTNAME), with FISERV_* kept as a fallback. Host/port/cert and
any secrets live only in the environment, never in code.

  MF_HOST      / FISERV_HOST      tn3270 host              (required)
  MF_PORT      / FISERV_PORT      tn3270 port              (default 992)
  MF_CERTNAME  / FISERV_CERTNAME  cert CN for -accepthostname (optional)
  MF_CODEPAGE                     code page                (default cp1146)
  MF_TLS       / FISERV_TLS       "0"/"false" to disable TLS (default on)
  UFT_ENV                         environment label        (optional)

If you `set MF_HOST=...` and `set MF_CERTNAME=...` in a cmd window and run
pytest in that same window, these are picked up directly - no .env needed.
"""
import os

import pyotp
from dotenv import load_dotenv

load_dotenv()


def _first(*names, default=""):
    for n in names:
        v = os.environ.get(n, "").strip()
        if v:
            return v
    return default


def _require(*names):
    v = _first(*names)
    if not v:
        raise RuntimeError(
            f"Set one of {', '.join(names)} (e.g. `set {names[0]}=...` in cmd, "
            f"or in .env). Host/port/cert never go in code."
        )
    return v


class Settings:
    def __init__(self) -> None:
        self.host = _require("MF_HOST", "FISERV_HOST")
        self.port = _first("MF_PORT", "FISERV_PORT", default="992")
        self.certname = _first("MF_CERTNAME", "FISERV_CERTNAME")
        self.codepage = _first("MF_CODEPAGE", default="cp1146")
        self.tls = _first("MF_TLS", "FISERV_TLS", default="1").lower() not in ("0", "false", "no")
        self.env = _first("UFT_ENV", default="UAT")
        # credentials optional - signon is kept out of the harness for now
        self.username = _first("UFT_TEST_USERNAME")
        self.password = _first("UFT_TEST_PASSWORD")
        self._totp_secret = _first("UFT_TOTP_SECRET")

    @property
    def connect_host(self) -> str:
        """x3270 host string, e.g. L:host:992  (L: = TLS), matching the Robot POC."""
        prefix = "L:" if self.tls else ""
        return f"{prefix}{self.host}:{self.port}"

    @property
    def emulator_args(self) -> list:
        """Extra ws3270/wc3270 args = the Robot EMU_ARGS: -codepage ... [-accepthostname ...]."""
        args = ["-codepage", self.codepage]
        if self.certname:
            args += ["-accepthostname", self.certname]
        return args

    def totp_now(self) -> str:
        if not self._totp_secret:
            raise RuntimeError("UFT_TOTP_SECRET not set")
        return pyotp.TOTP(self._totp_secret).now()
