import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    def handle(self, *args, **options):
        username = os.getenv("RENDER_ADMIN_USERNAME")
        email = os.getenv("RENDER_ADMIN_EMAIL")
        password = os.getenv("RENDER_ADMIN_PASSWORD")

        if not any((username, email, password)):
            self.stdout.write("Admin variables are not set; skipping.")
            return

        if not all((username, email, password)):
            raise CommandError(
                "Set RENDER_ADMIN_USERNAME, RENDER_ADMIN_EMAIL "
                "and RENDER_ADMIN_PASSWORD together."
            )

        User = get_user_model()
        user = User.objects.filter(username=username).first()

        if user:
            if not user.is_staff or not user.is_superuser:
                raise CommandError(f"{username!r} exists but is not a superuser.")
            self.stdout.write(f"Superuser {username!r} already exists.")
            return

        User.objects.create_superuser(username, email, password)
        self.stdout.write(self.style.SUCCESS(f"Created superuser {username!r}."))