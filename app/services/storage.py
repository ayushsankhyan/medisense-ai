"""Where uploaded report files live.

The rest of the app only sees a *storage reference* string (saved in
``reports.file_path``) and calls ``save``/``read``/``delete``. That keeps the
choice of storage out of the business logic:

* ``LocalStorage`` writes to a folder on disk (local development, Docker).
* ``GCSStorage`` writes to a private Google Cloud Storage bucket. Cloud Run
  containers have no persistent disk, so files must live in object storage.
"""

from pathlib import Path
from typing import BinaryIO, Protocol

from app.core.config import settings


class Storage(Protocol):
    def save(self, name: str, source: BinaryIO, content_type: str) -> str: ...

    def read(self, ref: str) -> bytes: ...

    def delete(self, ref: str) -> None: ...


class LocalStorage:
    def __init__(self, upload_dir: Path):
        self.upload_dir = upload_dir

    def save(self, name: str, source: BinaryIO, content_type: str) -> str:
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        path = self.upload_dir / name
        with open(path, "wb") as buffer:
            while chunk := source.read(1024 * 1024):
                buffer.write(chunk)
        return str(path)

    def read(self, ref: str) -> bytes:
        path = Path(ref)
        if not path.is_file():
            raise FileNotFoundError("Stored report file was not found.")
        return path.read_bytes()

    def delete(self, ref: str) -> None:
        Path(ref).unlink(missing_ok=True)


class GCSStorage:
    """Private Google Cloud Storage bucket.

    On Cloud Run the client authenticates as the service's own service account
    (Application Default Credentials), so no key file is needed. The bucket is
    private: only this API can read report files back.
    """

    PREFIX = "reports/"

    def __init__(self, bucket_name: str):
        if not bucket_name:
            raise RuntimeError("Set GCS_BUCKET when STORAGE_BACKEND=gcs.")
        self.bucket_name = bucket_name
        self._bucket = None

    @property
    def bucket(self):
        if self._bucket is None:
            from google.cloud import storage as gcs

            self._bucket = gcs.Client().bucket(self.bucket_name)
        return self._bucket

    def save(self, name: str, source: BinaryIO, content_type: str) -> str:
        object_name = f"{self.PREFIX}{name}"
        self.bucket.blob(object_name).upload_from_file(source, content_type=content_type)
        return f"gs://{self.bucket_name}/{object_name}"

    def _object_name(self, ref: str) -> str:
        prefix = f"gs://{self.bucket_name}/"
        if not ref.startswith(prefix):
            raise FileNotFoundError("Stored report file is not in the configured bucket.")
        return ref[len(prefix):]

    def read(self, ref: str) -> bytes:
        from google.api_core.exceptions import NotFound

        try:
            return self.bucket.blob(self._object_name(ref)).download_as_bytes()
        except NotFound as exc:
            raise FileNotFoundError("Stored report file was not found.") from exc

    def delete(self, ref: str) -> None:
        from google.api_core.exceptions import NotFound

        try:
            self.bucket.blob(self._object_name(ref)).delete()
        except NotFound:
            pass


# Tests point this at a temporary folder.
LOCAL_UPLOAD_DIR = settings.UPLOAD_DIR


def get_storage() -> Storage:
    if settings.STORAGE_BACKEND == "gcs":
        return GCSStorage(settings.GCS_BUCKET)
    if settings.STORAGE_BACKEND == "local":
        return LocalStorage(LOCAL_UPLOAD_DIR)
    raise RuntimeError(f"Unknown STORAGE_BACKEND: {settings.STORAGE_BACKEND!r}")
