from __future__ import annotations

import time

from core.models import ClipJob, ProcessedArticle
from core.site_policy import site_policy
from db.schema import log_stage, save_article, update_job
from worker.tasks.commit_github import commit_to_github
from worker.tasks.extract_images import extract_and_rehost
from worker.tasks.fetch import fetch_html
from worker.tasks.html_to_md import convert_to_md
from worker.tasks.llm_enhance import llm_enhance
from worker.tasks.notify_telegram import notify_telegram
from worker.tasks.publish_fns import publish_to_obsidian
from worker.tasks.publish_telegraph import publish_telegraph
from worker.tasks.store_snapshot import store_snapshot

PIPELINE_STAGES = [
    ("fetch", fetch_html),
    ("snapshot", store_snapshot),
    ("extract_images", extract_and_rehost),
    ("html_to_md", convert_to_md),
    ("llm_enhance", llm_enhance),
    ("publish_fns", publish_to_obsidian),
    ("publish_telegraph", publish_telegraph),
    ("notify", notify_telegram),
    ("commit_github", commit_to_github),
]


async def process(job: ClipJob) -> ProcessedArticle:
    article = ProcessedArticle.from_job(job)
    policy = site_policy.match(job.url)
    update_job(job.id, status="running", current_stage="start", attempts=job.attempts)
    for stage_name, fn in PIPELINE_STAGES:
        if not policy.should_run(stage_name):
            log_stage(job.id, stage_name, "skip")
            continue
        started = time.perf_counter()
        update_job(job.id, current_stage=stage_name)
        try:
            article = await fn(article, policy)
            log_stage(job.id, stage_name, "ok", int((time.perf_counter() - started) * 1000))
        except Exception as exc:
            log_stage(job.id, stage_name, "fail", int((time.perf_counter() - started) * 1000), str(exc))
            update_job(job.id, status="failed", current_stage=stage_name, last_error=str(exc), attempts=job.attempts + 1)
            raise
    save_article(article)
    return article
