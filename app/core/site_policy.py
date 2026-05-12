from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

from config import CONFIG


@dataclass
class SitePolicy:
    domain: str = "defaults"
    needs_login: bool = False
    cookie_domains: list[str] = field(default_factory=list)
    needs_localstorage: bool = False
    image_storage: str = "tg-imgbed"
    publish_telegraph: bool = True
    notify_telegram: bool = True
    llm_provider: str = "openai"
    fns_folder: str = "Clippings"
    scroll_to_bottom: bool = False
    wait_until: str = "load"
    delay_ms: int = 1000
    remove_scripts: bool = True
    max_image_width: int = 1600
    tags_prepend: list[str] = field(default_factory=list)
    headless: bool = True
    skip_stages: list[str] = field(default_factory=list)

    def should_run(self, stage: str) -> bool:
        if stage in self.skip_stages:
            return False
        if stage == "publish_telegraph" and not self.publish_telegraph:
            return False
        if stage == "notify" and not self.notify_telegram:
            return False
        return True


class SitePolicyRegistry:
    def __init__(self, path: str | None = None):
        self.path = Path(path or CONFIG.get("sites_config_path") or "sites.yaml")
        self.defaults: dict[str, Any] = {}
        self.sites: dict[str, dict[str, Any]] = {}
        self.reload()

    def reload(self) -> None:
        if not self.path.exists():
            self.defaults = {}
            self.sites = {}
            return
        data = yaml.safe_load(self.path.read_text(encoding="utf-8")) or {}
        self.defaults = data.get("defaults") or {}
        self.sites = {str(k).lower(): (v or {}) for k, v in (data.get("sites") or {}).items()}

    def match(self, url_or_domain: str) -> SitePolicy:
        host = urlparse(url_or_domain).hostname if "://" in url_or_domain else url_or_domain
        host = (host or "").lower().strip(".")
        selected_domain = "defaults"
        selected: dict[str, Any] = {}
        if host in self.sites:
            selected_domain = host
            selected = self.sites[host]
        else:
            parts = host.split(".")
            for i in range(1, max(len(parts) - 1, 1)):
                parent = ".".join(parts[i:])
                if parent in self.sites:
                    selected_domain = parent
                    selected = self.sites[parent]
                    break
        merged = {**self.defaults, **selected, "domain": selected_domain}
        valid = SitePolicy.__dataclass_fields__.keys()
        return SitePolicy(**{k: v for k, v in merged.items() if k in valid})


site_policy = SitePolicyRegistry()
