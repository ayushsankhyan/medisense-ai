# MediSense AI current state

The workspace supports account creation and sign-in, PDF and image upload, page-by-page extraction, report history, structured summaries, and report Q&A. Authentication and ownership checks use the existing report and user models.

The extraction service reads selectable PDF text directly and uses EasyOCR for scans and images. PostgreSQL stores the result with page numbers. The summary service checks generated excerpts against extracted page text before saving them. Report Q&A retrieves page-tagged passages and keeps the conversation with the report.

Apply database changes through the existing Alembic chain. Applications of revision `e39a2b415d0c` add a nullable column for summary evidence while preserving earlier summaries.

See the [README](../README.md) for a fresh-clone setup, tests, and the Vercel and Render handoff. Use the bundled synthetic PDF when reviewing the report workflow.
