from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.models.report import Report


class ReportService:
    UPLOAD_DIR = Path("uploads")

    @staticmethod
    def save_report(
        db: Session,
        uploaded_file: UploadFile,
        user_id: int
    ) -> Report:

        # Create uploads folder if it doesn't exist
        ReportService.UPLOAD_DIR.mkdir(
            exist_ok=True
        )

        # Get file extension
        extension = Path(
            uploaded_file.filename
        ).suffix

        # Generate unique filename
        stored_filename = f"{uuid4()}{extension}"

        # Complete file path
        file_path = (
            ReportService.UPLOAD_DIR
            / stored_filename
        )

        # Save file
        with open(file_path, "wb") as buffer:
            buffer.write(
                uploaded_file.file.read()
            )

        # Create Report object
        report = Report(
            user_id=user_id,
            original_filename=uploaded_file.filename,
            stored_filename=stored_filename,
            file_path=str(file_path),
            file_type=extension.replace(".", ""),
            status="UPLOADED"
        )

        db.add(report)
        db.commit()
        db.refresh(report)

        return report