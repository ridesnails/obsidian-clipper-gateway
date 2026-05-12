from __future__ import annotations

import base64
import json
import time
from hashlib import md5

import httpx
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


class CookieCloudClient:
    def __init__(self, host: str, uuid: str, password: str):
        self.host = (host or "").rstrip("/")
        self.uuid = uuid
        self.password = password
        self._cache = None
        self._cache_ts = 0.0

    async def get_cookies_for_domain(self, domain: str) -> list[dict]:
        data = await self._fetch_decrypted()
        cookies = []
        for site_cookies in (data.get("cookie_data") or {}).values():
            for c in site_cookies:
                if self._domain_match(str(c.get("domain", "")), domain):
                    cookies.append(self._normalize(dict(c)))
        return cookies

    async def get_localstorage(self, domain: str) -> dict:
        data = await self._fetch_decrypted()
        return (data.get("local_storage_data") or {}).get(domain, {})

    async def _fetch_decrypted(self) -> dict:
        if self._cache and time.time() - self._cache_ts < 300:
            return self._cache
        if not self.host or not self.uuid or not self.password:
            return {}
        async with httpx.AsyncClient(timeout=20) as cli:
            resp = await cli.get(f"{self.host}/get/{self.uuid}")
            resp.raise_for_status()
            encrypted = resp.json()["encrypted"]
        self._cache = json.loads(self._decrypt(encrypted))
        self._cache_ts = time.time()
        return self._cache

    def _decrypt(self, ciphertext_b64: str) -> str:
        key_pwd = md5(f"{self.uuid}-{self.password}".encode()).hexdigest()[:16]
        raw = base64.b64decode(ciphertext_b64)
        if raw[:8] != b"Salted__":
            raise ValueError("Unsupported CookieCloud ciphertext")
        salt = raw[8:16]
        ct = raw[16:]
        key, iv = self._evp_bytes_to_key(key_pwd.encode(), salt, 32, 16)
        decryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
        plain_padded = decryptor.update(ct) + decryptor.finalize()
        pad = plain_padded[-1]
        return plain_padded[:-pad].decode()

    @staticmethod
    def _evp_bytes_to_key(password: bytes, salt: bytes, key_len: int, iv_len: int):
        d = b""
        last = b""
        while len(d) < key_len + iv_len:
            last = md5(last + password + salt).digest()
            d += last
        return d[:key_len], d[key_len:key_len + iv_len]

    @staticmethod
    def _domain_match(cookie_domain: str, target: str) -> bool:
        cd = cookie_domain.lstrip(".").lower()
        target = target.lower()
        return target == cd or target.endswith("." + cd)

    @staticmethod
    def _normalize(c: dict) -> dict:
        if c.get("sameSite") == "unspecified":
            c["sameSite"] = "Lax"
        return c
