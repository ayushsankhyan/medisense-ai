from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.report import Report


class ReportService:
    MAX_FILE_BYTES = 20 * 1024 * 1024
    UPLOAD_DIR = settings.UPLOAD_DIR

    @staticmethod
    def _validate_file(uploaded_file: UploadFile, extension: str) -> None:
        uploaded_file.file.seek(0, 2)
        size = uploaded_file.file.tell()
        uploaded_file.file.seek(0)
        if size == 0:
            raise ValueError("The uploaded file is empty.")
        if size > ReportService.MAX_FILE_BYTES:
            raise ValueError("Files must be 20 MB or smaller.")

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
        ReportService.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

        stored_filename = f"{uuid4()}{extension}"
        file_path = ReportService.UPLOAD_DIR / stored_filename
        try:
            with open(file_path, "wb") as buffer:
                while content := uploaded_file.file.read(1024 * 1024):
                    buffer.write(content)

            report = Report(
                user_id=user_id,
                original_filename=Path(uploaded_file.filename).name[:255],
                stored_filename=stored_filename,
                file_path=str(file_path),
                file_type=extension.lstrip("."),
                status="UPLOADED",
            )
            db.add(report)
            db.commit()
            db.refresh(report)
            return report
        except Exception:
            db.rollback()
            file_path.unlink(missing_ok=True)
            raise
