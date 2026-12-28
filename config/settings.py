"""Django settings for VibeGalaxy.

Configuration comes from environment variables and is validated at startup
(docs/08-operacao.md §2). `DJANGO_ENV` is one of: dev, test, prod.
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Minimal .env reader (KEY=VALUE lines). Real environment variables always win."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


if os.environ.get("DJANGO_ENV", "dev") != "prod":
    _load_dotenv(BASE_DIR / ".env")

ENV = os.environ.get("DJANGO_ENV", "dev")
if ENV not in {"dev", "test", "prod"}:
    raise ImproperlyConfigured(f"DJANGO_ENV must be dev, test or prod (got {ENV!r})")


def env_str(name: str, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if value is None or value == "":
        raise ImproperlyConfigured(f"Missing required environment variable {name}")
    return value


def env_list(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


DEBUG = ENV == "dev" and os.environ.get("DJANGO_DEBUG", "1") == "1"

# Outside prod a fixed, clearly-insecure key is allowed so the project boots locally.
SECRET_KEY = (
    env_str("DJANGO_SECRET_KEY")
    if ENV == "prod"
    else os.environ.get("DJANGO_SECRET_KEY", "insecure-local-only-key-do-not-use-in-production")
)

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1" if ENV != "prod" else "")
if ENV == "prod" and not ALLOWED_HOSTS:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS is required in prod")

PROJECT_APPS = [
    "apps.core",
    "apps.identity",
    "apps.creators",
    "apps.integrations",
    "apps.catalog",
    "apps.claims",
    "apps.collections",
    "apps.engagement",
    "apps.messaging",
    "apps.moderation",
    "apps.events",
    "apps.discovery",
    "apps.notifications",
    "apps.audit",
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",  # unaccent and trigram lookups for search (E-F4.5)
    "django.contrib.sitemaps",  # site map, off in the beta (E-F4.5)
    "procrastinate.contrib.django",  # task queue in PostgreSQL (D-078); before the apps using it
    *PROJECT_APPS,  # before allauth so project templates override its defaults
    "allauth",
    "allauth.account",
    "allauth.usersessions",
]

# MFA (authenticator app) for role holders is out of the beta and returns before the public
# launch (D-072). The code is ready: it switches on when allauth.mfa's dependency (`fido2`) is
# installed after approval.
MFA_ENABLED = importlib.util.find_spec("fido2") is not None
if MFA_ENABLED:
    INSTALLED_APPS.append("allauth.mfa")

MIDDLEWARE = [
    "apps.core.request_id.RequestIdMiddleware",
    # Listed before session/CSRF/messages so it sees the cookies they set (cache rule).
    "apps.core.http.PublicCacheGuardMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "apps.identity.middleware.PrivilegedMfaMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# PostgreSQL from VG_DB_* (local: project-only server, scripts/db/localpg.py). SQLite only as a
# last-resort fallback outside prod when no database is configured.
if os.environ.get("VG_DB_NAME"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env_str("VG_DB_NAME"),
            "USER": env_str("VG_DB_USER"),
            "PASSWORD": env_str("VG_DB_PASSWORD"),
            "HOST": env_str("VG_DB_HOST", "localhost"),
            "PORT": env_str("VG_DB_PORT", "5432"),
            "CONN_MAX_AGE": 60,
            "TEST": {"NAME": "test_vibegalaxy"},
        }
    }
elif ENV == "prod":
    raise ImproperlyConfigured("VG_DB_NAME is required in prod")
else:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "local.sqlite3"}}

AUTH_USER_MODEL = "identity.User"
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization (docs/04-arquitetura.md §7). Public URLs carry /en/, /pt-br/ or /es/.
# Catalogs: scripts/i18n.py (extract | check | compile), built with Babel, no GNU gettext needed.
LANGUAGE_CODE = "en"
PUBLIC_LANGUAGES = [("en", "English"), ("pt-br", "Português (Brasil)"), ("es", "Español")]
# Pseudo-locale (/en-xa/): accented, ~35% longer text to catch layout breaks. Never in prod.
PSEUDO_LANGUAGE = "en-xa"
LANGUAGES = [*PUBLIC_LANGUAGES, *([(PSEUDO_LANGUAGE, "Pseudo")] if ENV != "prod" else [])]
LOCALE_PATHS = [BASE_DIR / "locale"]
# Beta: site visible but not indexed (D-066).
SITE_INDEXABLE = os.environ.get("VG_SITE_INDEXABLE", "0") == "1"
USE_I18N = True
USE_TZ = True
TIME_ZONE = "America/Sao_Paulo"  # how dates are shown; the database keeps UTC (USE_TZ)

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Uploaded files (covers, avatars). Local disk until a cloud provider is chosen with the
# hosting (D-005, D-078); switching is a STORAGES change, code only uses default_storage.
MEDIA_URL = "media/"
MEDIA_ROOT = Path(os.environ.get("VG_MEDIA_ROOT", str(BASE_DIR / ".media")))
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# Background tasks (E-F3.5, D-078): Procrastinate keeps the queue in PostgreSQL; the worker is
# `python manage.py procrastinate worker`. Locally tasks run right after the transaction
# commits, in the same process, so sign-in codes still show up in the server terminal.
TASKS_EAGER = os.environ.get("VG_TASKS_EAGER", "0" if ENV == "prod" else "1") == "1"
PROCRASTINATE_WORKER_DEFAULTS = {"delete_jobs": "successful"}  # failures stay for inspection
if ENV == "prod" and TASKS_EAGER:
    raise ImproperlyConfigured("VG_TASKS_EAGER must be 0 in prod (run the worker process)")

# Accounts (E-F3.3, docs/06-seguranca.md §3): allauth with e-mail + password or a one-time
# code sent by e-mail ("magic link" as a code). Google/GitHub sign-in comes later (needs keys).
LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "identity:account"
ACCOUNT_SIGNUP_REDIRECT_URL = "creators:welcome"  # welcome step after sign-up (D-079)
ACCOUNT_ADAPTER = "apps.identity.adapters.AccountAdapter"
ACCOUNT_FORMS = {"signup": "apps.identity.forms.SignupForm"}
ACCOUNT_USER_MODEL_USERNAME_FIELD = None
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_PREVENT_ENUMERATION = True
ACCOUNT_EMAIL_VERIFICATION = "mandatory"
ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED = True
ACCOUNT_USER_DISPLAY = "apps.identity.adapters.user_display"  # e-mail on screen, not "User 64"
ACCOUNT_EMAIL_VERIFICATION_SUPPORTS_RESEND = 2  # up to 2 new codes per sign-up; a code lasts 15 minutes
ACCOUNT_LOGIN_BY_CODE_ENABLED = True
ACCOUNT_LOGIN_BY_CODE_TIMEOUT = 10 * 60  # single use, <= 15 min
ACCOUNT_LOGOUT_ON_PASSWORD_CHANGE = False
ACCOUNT_EMAIL_SUBJECT_PREFIX = "VibeGalaxy · "
MFA_ADAPTER = "apps.identity.adapters.MFAAdapter"
MFA_SUPPORTED_TYPES = ["totp", "recovery_codes"]
MFA_TOTP_ISSUER = "VibeGalaxy"
USERSESSIONS_TRACK_ACTIVITY = False  # tracking would touch the session on public pages
# Beta: signing up needs an invite (D-066). Default of the `signup_invite_only` feature flag;
# the team switches it in the administration area (E-F3.5).
SIGNUP_INVITE_ONLY = os.environ.get("VG_SIGNUP_INVITE_ONLY", "1") == "1"

# Who runs the site and how to reach them, shown on the legal pages and in the footer (E-F4.7, D-091).
# Empty shows "(to be filled in)": the owner fills them in the .env before inviting people.
OPERATOR_NAME = os.environ.get("VG_OPERATOR_NAME", "")
CONTACT_EMAIL = os.environ.get("VG_CONTACT_EMAIL", "")

# "Connect with GitHub" (D-086): the site's GitHub App. Empty = the option does not appear.
GITHUB_APP_SLUG = os.environ.get("VG_GITHUB_APP_SLUG", "")
GITHUB_APP_CLIENT_ID = os.environ.get("VG_GITHUB_APP_CLIENT_ID", "")
GITHUB_APP_CLIENT_SECRET = os.environ.get("VG_GITHUB_APP_CLIENT_SECRET", "")

# E-mail: printed to the terminal outside prod. No paid provider yet (D-078): prod uses SMTP,
# the standard any provider accepts, once one is chosen. Messages go through the task queue.
MAILERS = {
    "default": {
        "BACKEND": os.environ.get(
            "DJANGO_EMAIL_BACKEND",
            "django.core.mail.backends.smtp.EmailBackend"
            if ENV == "prod"
            else "django.core.mail.backends.console.EmailBackend",
        )
    }
}
# Absolute links in e-mails sent from the worker (no request there), e.g. invite links.
SITE_URL = (
    env_str("VG_SITE_URL") if ENV == "prod" else os.environ.get("VG_SITE_URL", "http://127.0.0.1:8000")
).rstrip("/")
DEFAULT_FROM_EMAIL = os.environ.get("DJANGO_DEFAULT_FROM_EMAIL", "VibeGalaxy <no-reply@localhost>")

# Security baseline (docs/06-seguranca.md §3). CSP with nonce arrives with the first templates.
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 14 * 24 * 3600
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
if ENV == "prod":
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Structured logs with request id and no personal data (docs/04-arquitetura.md, observability).
LOG_FORMAT = os.environ.get("VG_LOG_FORMAT", "json" if ENV == "prod" else "text")
if LOG_FORMAT not in {"json", "text"}:
    raise ImproperlyConfigured(f"VG_LOG_FORMAT must be json or text (got {LOG_FORMAT!r})")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"request_id": {"()": "apps.core.request_id.RequestIdFilter"}},
    "formatters": {
        "json": {"()": "apps.core.log_format.JsonFormatter"},
        "text": {"format": "%(asctime)s %(levelname)s %(name)s [%(request_id)s] %(message)s"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "filters": ["request_id"], "formatter": LOG_FORMAT}
    },
    "root": {"handlers": ["console"], "level": "INFO" if ENV == "prod" else "WARNING"},
}
