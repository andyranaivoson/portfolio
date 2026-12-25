"""Validateurs réutilisables pour les fichiers uploadés."""
from django.conf import settings
from django.core.exceptions import ValidationError


def validate_file_size(file):
    """Refuse les fichiers plus lourds que MAX_UPLOAD_SIZE_MB."""
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file.size > max_bytes:
        raise ValidationError(
            f"Fichier trop lourd ({file.size / 1024 / 1024:.1f} Mo). "
            f"Maximum autorisé : {settings.MAX_UPLOAD_SIZE_MB} Mo."
        )
