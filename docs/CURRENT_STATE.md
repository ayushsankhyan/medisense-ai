# MediSense AI current state

The workspace supports account creation and sign-in, PDF and image upload, page-by-page extraction, report history, structured summaries, and report Q&A. Authentication and ownership checks use the existing report and user models.

The extraction service reads selectable PDF text directly and uses EasyOCR for scans and images. PostgreSQL stores the result with page numbers. The summary service checks generated excerpts against extracted page text before saving them. Report Q&A retrieves page-tagged passages and keeps the conversation with the report.

Apply database changes through the existing Alembic chain. Applications of revision `e39a2b415d0c` add a nullable column for summary evidence while preserving earlier summaries.

Production: React frontend on Vercel; FastAPI + EasyOCR on Google Cloud Run with Cloud SQL (PostgreSQL 16), a private Cloud Storage bucket for uploads, Secret Manager for credentials, and anonymous usage events routed from Cloud Logging into BigQuery. `deploy/gcp/deploy.sh` provisions and redeploys the backend.

Next candidates: move OCR and analysis into a background job (Cloud Tasks or Pub/Sub) so long scans don't hold an HTTP request open, and add a budget alert before the GCP trial ends.

See the [README](../README.md) for a fresh-clone setup, tests, and the Vercel and Cloud Run deployment. Use the bundled synthetic PDF when reviewing the report workflow.
