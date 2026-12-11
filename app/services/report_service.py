from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.report import Report
from app.services.analytics import track
from app.services.storage import get_storage

CONTENT_TYPES = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}


class ReportService:
    MAX_FILE_BYTES = int(settings.MAX_UPLOAD_MB * 1024 * 1024)

    @staticmethod
    def _size(uploaded_file: UploadFile) -> int:
        position = uploaded_file.file.tell()
        uploaded_file.file.seek(0, 2)
        size = uploaded_file.file.tell()
        uploaded_file.file.seek(position)
        return size

    @staticmethod
    def _validate_file(uploaded_file: UploadFile, extension: str) -> None:
        uploaded_file.file.seek(0, 2)
        size = uploaded_file.file.tell()
        uploaded_file.file.seek(0)
        if size == 0:
            raise ValueError("The uploaded file is empty.")
        if size > ReportService.MAX_FILE_BYTES:
            raise ValueError(
                f"Files must be {settings.MAX_UPLOAD_MB:g} MB or smaller."
            )

        header = uploaded_file.file.read(16)
        uploaded_file.file.seek(0)
        if extension == ".pdf":
            if not header.startswith(b"%PDF-"):
                raise ValueError("The file contents do not match a PDF.")
            return

        expected_format = "PNG" if extension == ".png" else "JPEG"
        try:
            with Image.open(uploaded_file.file) as image:
                image.verify()
                if image.format != expected_format:
                    raise ValueError("The file contents do not match its image extension.")
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("The uploaded image is unreadable or invalid.") from exc
        finally:
            uploaded_file.file.seek(0)

    @staticmethod
    def save_report(db: Session, uploaded_file: UploadFile, user_id: int) -> Report:
        extension = Path(uploaded_file.filename).suffix.lower()
        ReportService._validate_file(uploaded_file, extension)

        storage = get_storage()
        stored_filename = f"{uuid4()}{extension}"
        file_ref = storage.save(
            stored_filename,
            uploaded_file.file,
            CONTENT_TYPES.get(extension, "application/octet-stream"),
        )
        try:
            report = Report(
                user_id=user_id,
                original_filename=Path(uploaded_file.filename).name[:255],
                stored_filename=stored_filename,
                file_path=file_ref,
                file_type=extension.lstrip("."),
                status="UPLOADED",
            )
            db.add(report)
            db.commit()
            db.refresh(report)
        except Exception:
            # Keep storage and the database consistent: no orphaned files.
            db.rollback()
            storage.delete(file_ref)
            raise

        track(
            "report_uploaded",
            file_type=report.file_type,
            size_kb=round(ReportService._size(uploaded_file) / 1024),
        )
        return report
