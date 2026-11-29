"""User-provided session for the read-only Xueqiu stock quote adapter."""

import os
import re
import sys

from agent_reach.config import Config

_TARGET = "MyAgentSearch/stock-card/xueqiu"
_NOT_FOUND = 1168
_NO_LOGON_SESSION = 1312


def _windows_token() -> str | None:
    from win32ctypes.pywin32 import pywintypes, win32cred

    try:
        entry = win32cred.CredRead(_TARGET, win32cred.CRED_TYPE_GENERIC)
        return entry["CredentialBlob"].decode("utf-16-le")
    except pywintypes.error as exc:
        if exc.winerror in {_NOT_FOUND, _NO_LOGON_SESSION}:
            return None
        raise OSError("无法读取 Windows 凭据管理器中的雪球会话") from None
    except UnicodeError:
        raise OSError("Windows 凭据管理器中的雪球会话格式无效") from None


def cookie_header() -> str | None:
    temporary = os.environ.get("XUEQIU_COOKIE")
    if temporary:
        return temporary
    if sys.platform == "win32":
        token = _windows_token()
        if token:
            return f"xq_a_token={token}"
    legacy = Config(read_only=True).get("xueqiu_cookie")
    return legacy if isinstance(legacy, str) else None


def session_configured() -> bool:
    """Check local configuration without contacting Xueqiu or printing secrets."""
    return bool(cookie_header())


def save_windows_token(token: str) -> None:
    from win32ctypes.pywin32 import pywintypes, win32cred

    # RFC 6265 cookie-octet; WinCred accepts at most 2560 bytes per blob.
    if not re.fullmatch(r"[\x21\x23-\x2b\x2d-\x3a\x3c-\x5b\x5d-\x7e]{1,1280}", token):
        raise ValueError("请输入单个 xq_a_token 的值")
    if token.startswith("xq_a_token="):
        raise ValueError("仅输入 xq_a_token 等号右侧的值")
    try:
        win32cred.CredWrite({
            "Type": win32cred.CRED_TYPE_GENERIC,
            "TargetName": _TARGET,
            "UserName": "xq_a_token",
            "CredentialBlob": token,
            "Persist": win32cred.CRED_PERSIST_LOCAL_MACHINE,
        })
    except pywintypes.error:
        raise OSError("Windows 凭据管理器未能保存雪球会话") from None


def clear_windows_token() -> bool:
    from win32ctypes.pywin32 import pywintypes, win32cred

    try:
        win32cred.CredDelete(_TARGET, win32cred.CRED_TYPE_GENERIC)
    except pywintypes.error as exc:
        if exc.winerror == _NOT_FOUND:
            return False
        raise OSError("Windows 凭据管理器未能移除雪球会话") from None
    return True
