from pathlib import Path

from django.conf import settings
from django.core.files.storage import FileSystemStorage


private_expert_document_storage = FileSystemStorage(
    location=Path(settings.BASE_DIR) / 'private_uploads' / 'expert_documents',
)
