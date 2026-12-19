SEVERITIES = ["info", "low", "medium", "high", "critical"]

PROFILES = {
    "basic_web_audit": {
        "label": "Basic Web Audit",
        "description": (
            "Базова перевірка веб-застосунку: відомі CVE, типові "
            "неправильні конфігурації та визначення технологій."
        ),
        "tags": ["cve", "exposure", "misconfiguration", "tech"],
        "default_severity": ["medium", "high", "critical"],
    },
    "full_cve_scan": {
        "label": "Full CVE Scan",
        "description": "Повне сканування за всіма шаблонами категорії cves.",
        "tags": ["cve"],
        "default_severity": ["low", "medium", "high", "critical"],
    },
    "exposed_panels": {
        "label": "Exposed Panels & Secrets",
        "description": (
            "Пошук відкритих адмін-панелей, дефолтних облікових даних "
            "і витоків токенів/ключів."
        ),
        "tags": ["panel", "default-login", "exposure", "token"],
        "default_severity": ["info", "low", "medium", "high", "critical"],
    },
    "custom": {
        "label": "Custom (власні шаблони)",
        "description": (
            "Без вбудованих тегів — для власного набору шаблонів через "
            "параметр templates_dir у config/settings.json."
        ),
        "tags": [],
        "default_severity": ["medium", "high", "critical"],
    },
}


def get_profile(profile_id: str) -> dict:
    return PROFILES.get(profile_id, PROFILES["basic_web_audit"])


def profile_choices():
    return [(pid, data["label"]) for pid, data in PROFILES.items()]
