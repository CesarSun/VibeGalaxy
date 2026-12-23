"""Public API of the `integrations` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).
"""

from apps.integrations.fetch import FetchRefused, Page, fetch
from apps.integrations.github import GitHubRefused, Repository
from apps.integrations.github import list_public as list_github
from apps.integrations.github import read as read_github
from apps.integrations.github import refresh as refresh_github
from apps.integrations.models import SourceSnapshot

__all__ = [
    "FetchRefused",
    "GitHubRefused",
    "Page",
    "Repository",
    "SourceSnapshot",
    "fetch",
    "list_github",
    "read_github",
    "refresh_github",
]
