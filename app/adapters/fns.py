from __future__ import annotations

import httpx

from config import CONFIG


class FNSClient:
    def __init__(self, base_url: str | None = None, token: str | None = None, vault: str | None = None):
        self.base_url = (base_url or CONFIG.get("fns_url") or "").rstrip("/")
        self.token = token or CONFIG.get("fns_token") or ""
        self.vault = vault or CONFIG.get("fns_vault") or "Inbox"

    async def write_note(self, path: str, content: str) -> str:
        if not self.base_url or not self.token:
            raise RuntimeError("FNS is not configured")
        headers = {"Authorization": f"Bearer {self.token}"}
        async with httpx.AsyncClient(headers=headers, timeout=30) as client:
            resp = await client.post(f"{self.base_url}/api/note", json={"vault": self.vault, "path": path, "content": content})
            resp.raise_for_status()
        return f"obsidian://open?vault={self.vault}&file={path}"

    async def search(self, query: str, limit: int = 10) -> list[dict]:
        # FNS search APIs differ by version; return empty fallback for now.
        return []
