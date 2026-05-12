from __future__ import annotations

import asyncio
import json
import shutil
import tempfile
from pathlib import Path

import httpx


async def fetch_html(url: str, policy, cookies: list[dict] | None = None, localstorage: dict | None = None) -> str:
    single_file = shutil.which("single-file")
    if not single_file:
        async with httpx.AsyncClient(timeout=60, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "obsidian-clipper-gateway/2.0"})
            resp.raise_for_status()
            return resp.text

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "output.html"
        cmd = [single_file, url, str(out), "--browser-headless", "true" if policy.headless else "false", "--browser-wait-until", policy.wait_until, "--browser-wait-delay", str(policy.delay_ms)]
        if cookies:
            cookie_file = Path(tmp) / "cookies.json"
            cookie_file.write_text(json.dumps(cookies), encoding="utf-8")
            cmd += ["--browser-cookies-file", str(cookie_file)]
        proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        _, err = await asyncio.wait_for(proc.communicate(), timeout=180)
        if proc.returncode != 0:
            raise RuntimeError(f"single-file failed: {err.decode(errors='ignore')[:1000]}")
        return out.read_text(encoding="utf-8", errors="ignore")
