"""New password for an account of this computer, used by the owner's panel (scripts/painel.py).

Local development only. The password comes through standard input, so it never shows up in the
list of running programs nor in a log. Texts in Portuguese: only the owner reads them.
"""

from __future__ import annotations

import sys
from typing import Any

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.utils import translation

from apps.identity.models import User


class Command(BaseCommand):
    help = "Set a new password for a local account (reads it from standard input)."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("email")

    def handle(self, *args: Any, **options: Any) -> None:
        if settings.ENV != "dev":
            raise CommandError("Só funciona no banco deste computador.")
        user = User.objects.filter(email__iexact=options["email"].strip(), is_active=True).first()
        if user is None:
            raise CommandError("Não há conta com este e-mail neste computador.")
        password = sys.stdin.readline().rstrip("\r\n")
        with translation.override("pt-br"):
            try:
                validate_password(password, user)
            except ValidationError as error:
                raise CommandError(" ".join(error.messages)) from error
        user.set_password(password)
        user.save(update_fields=["password"])
        self.stdout.write(f"Senha nova guardada para {user.email}.")
