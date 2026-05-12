import os
from dotenv import load_dotenv

load_dotenv()

CONFIG = {
    # ---- Server ----
    'host': os.getenv('HOST', '0.0.0.0'),
    'port': int(os.getenv('PORT', 8000)),

    # ---- GitHub Pages（保留：浏览器扩展剪藏的 HTML 快照走这条） ----
    'github_repo':              os.getenv('GITHUB_REPO', ''),
    'github_token':             os.getenv('GITHUB_TOKEN', ''),
    'github_pages_domain':      os.getenv('GITHUB_PAGES_DOMAIN', ''),
    'github_pages_max_retries': int(os.getenv('GITHUB_PAGES_MAX_RETRIES', 60)),

    # ---- Telegram 通知 ----
    'telegram_token':   os.getenv('TELEGRAM_TOKEN', ''),
    'telegram_chat_id': os.getenv('TELEGRAM_CHAT_ID', ''),

    # ---- OpenAI（生成摘要 + 标签） ----
    'openai_api_key':     os.getenv('OPENAI_API_KEY', ''),
    'openai_base_url':    os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1'),
    'openai_model':       os.getenv('OPENAI_MODEL', 'gpt-4o-mini'),
    'openai_max_retries': int(os.getenv('OPENAI_MAX_RETRIES', 3)),

    # ---- fast-note-sync (Obsidian vault 后端) ----
    # 优先使用对外域名 FNS_HOST，未设置时回退到内部地址 FNS_URL
    'fns_url':    os.getenv('FNS_HOST') or os.getenv('FNS_URL', 'http://fast-note-sync-service:9000'),
    'fns_token':  os.getenv('FNS_TOKEN', ''),
    'fns_vault':  os.getenv('FNS_VAULT', 'Inbox'),
    'fns_folder': os.getenv('FNS_FOLDER', 'Clippings'),

    # ---- v2: queue / db / site policy ----
    'redis_url': os.getenv('REDIS_URL', 'redis://redis:6379/0'),
    'redis_stream': os.getenv('REDIS_STREAM', 'clip:queue'),
    'redis_group': os.getenv('REDIS_GROUP', 'clip-workers'),
    'redis_consumer': os.getenv('REDIS_CONSUMER', 'worker-1'),
    'database_url': os.getenv('DATABASE_URL', 'sqlite:///./data/app.db'),
    'sites_config_path': os.getenv('SITES_CONFIG_PATH', 'sites.yaml'),
    'max_job_attempts': int(os.getenv('MAX_JOB_ATTEMPTS', 3)),

    # ---- v2: CookieCloud ----
    'cookiecloud_host': os.getenv('COOKIECLOUD_HOST', ''),
    'cookiecloud_uuid': os.getenv('COOKIECLOUD_UUID', ''),
    'cookiecloud_password': os.getenv('COOKIECLOUD_PASSWORD', ''),

    # ---- v2: R2 / snapshots ----
    'r2_account_id': os.getenv('R2_ACCOUNT_ID', ''),
    'r2_access_key_id': os.getenv('R2_ACCESS_KEY_ID', ''),
    'r2_secret_access_key': os.getenv('R2_SECRET_ACCESS_KEY', ''),
    'r2_bucket_private': os.getenv('R2_BUCKET_PRIVATE', 'clipper-private'),
    'r2_bucket_public': os.getenv('R2_BUCKET_PUBLIC', 'clipper-public'),
    'r2_public_domain': os.getenv('R2_PUBLIC_DOMAIN', ''),
    'local_snapshot_dir': os.getenv('LOCAL_SNAPSHOT_DIR', 'data/snapshots'),
    'local_snapshot_base_url': os.getenv('LOCAL_SNAPSHOT_BASE_URL', ''),

    # ---- v2: Telegram / Telegraph ----
    'tg_notify_bot_token': os.getenv('TG_NOTIFY_BOT_TOKEN', os.getenv('TELEGRAM_TOKEN', '')),
    'tg_notify_chat_id': os.getenv('TG_NOTIFY_CHAT_ID', os.getenv('TELEGRAM_CHAT_ID', '')),
    'tg_bot_webhook_secret': os.getenv('TG_BOT_WEBHOOK_SECRET', ''),
    'allowed_user_ids': os.getenv('ALLOWED_USER_IDS', ''),
    'telegraph_token': os.getenv('TELEGRAPH_TOKEN', ''),
    'telegraph_author': os.getenv('TELEGRAPH_AUTHOR', ''),
    'telegraph_author_url': os.getenv('TELEGRAPH_AUTHOR_URL', ''),

    # ---- App ----
    'api_key':                  os.getenv('API_KEY', ''),
    'max_file_size':            int(os.getenv('MAX_FILE_SIZE', 30 * 1024 * 1024)),
    'allowed_extensions':       os.getenv('ALLOWED_EXTENSIONS', '.html,.htm').split(','),
}
