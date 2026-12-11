#!/usr/bin/env bash
# Deploy the MediSense AI API to Google Cloud.
#
# Run it in Cloud Shell (https://shell.cloud.google.com), from a clone of
# the repository:
#
#   git clone https://github.com/ayushsankhyan/medisense-ai.git
#   cd medisense-ai
#   FRONTEND_ORIGINS=https://your-app.vercel.app bash deploy/gcp/deploy.sh
#
# What it creates (all idempotent, so you can re-run it to redeploy):
#   Artifact Registry repo   -> stores the API's Docker image
#   Cloud SQL (Postgres 16)  -> the database, smallest shared-core tier
#   Cloud Storage bucket     -> private storage for uploaded reports
#   Secret Manager secrets   -> DATABASE_URL, SECRET_KEY, GOOGLE_API_KEY
#   Service account          -> the identity the API runs as (least privilege)
#   Cloud Run job            -> runs "alembic upgrade head" before each release
#   Cloud Run service        -> the FastAPI API with EasyOCR
#   BigQuery dataset + sink  -> anonymous usage events from the API's logs
#
# Secrets are generated here or typed at a hidden prompt. They are never
# printed and never stored in the repository.
set -euo pipefail

PROJECT_ID="${PROJECT_ID:-$(gcloud config get-value project 2>/dev/null)}"
REGION="${REGION:-asia-south1}"
SERVICE="${SERVICE:-medisense-api}"
REPO="${REPO:-medisense}"
DB_INSTANCE="${DB_INSTANCE:-medisense-db}"
DB_TIER="${DB_TIER:-db-f1-micro}"
DB_NAME="${DB_NAME:-medisense}"
DB_USER="${DB_USER:-medisense}"
BUCKET="${BUCKET:-${PROJECT_ID}-medisense-reports}"
BQ_DATASET="${BQ_DATASET:-medisense_analytics}"
FRONTEND_ORIGINS="${FRONTEND_ORIGINS:-http://localhost:5173}"
GEMINI_MODEL="${GEMINI_MODEL:-gemini-3.5-flash-lite}"
GEMINI_EMBEDDING_MODEL="${GEMINI_EMBEDDING_MODEL:-gemini-embedding-001}"
SA_NAME="${SERVICE}"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO}/api:$(git rev-parse --short HEAD 2>/dev/null || date +%s)"

if [[ -z "${PROJECT_ID}" ]]; then
  echo "No project selected. Run: gcloud config set project YOUR_PROJECT_ID" >&2
  exit 1
fi

step() { printf '\n==> %s\n' "$*"; }
exists() { "$@" >/dev/null 2>&1; }

step "Project ${PROJECT_ID}, region ${REGION}"
gcloud config set project "${PROJECT_ID}" >/dev/null

step "Enabling required APIs (first run takes a minute)"
gcloud services enable \
  run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com \
  sqladmin.googleapis.com secretmanager.googleapis.com storage.googleapis.com \
  bigquery.googleapis.com logging.googleapis.com iam.googleapis.com

step "Artifact Registry repository"
exists gcloud artifacts repositories describe "${REPO}" --location "${REGION}" || \
  gcloud artifacts repositories create "${REPO}" --repository-format docker --location "${REGION}"

step "Service account for the API"
exists gcloud iam service-accounts describe "${SA_EMAIL}" || \
  gcloud iam service-accounts create "${SA_NAME}" --display-name "MediSense API"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member "serviceAccount:${SA_EMAIL}" --role roles/cloudsql.client --condition None >/dev/null

step "Private bucket for uploaded reports: gs://${BUCKET}"
exists gcloud storage buckets describe "gs://${BUCKET}" || \
  gcloud storage buckets create "gs://${BUCKET}" --location "${REGION}" \
    --uniform-bucket-level-access --public-access-prevention
gcloud storage buckets add-iam-policy-binding "gs://${BUCKET}" \
  --member "serviceAccount:${SA_EMAIL}" --role roles/storage.objectAdmin >/dev/null

step "Cloud SQL instance ${DB_INSTANCE} (${DB_TIER}); creating one takes ~10 minutes"
if ! exists gcloud sql instances describe "${DB_INSTANCE}"; then
  gcloud sql instances create "${DB_INSTANCE}" \
    --database-version POSTGRES_16 --edition ENTERPRISE --tier "${DB_TIER}" \
    --region "${REGION}" --storage-size 10 --storage-auto-increase \
    --availability-type zonal
fi
CONNECTION_NAME="$(gcloud sql instances describe "${DB_INSTANCE}" --format 'value(connectionName)')"
exists gcloud sql databases describe "${DB_NAME}" --instance "${DB_INSTANCE}" || \
  gcloud sql databases create "${DB_NAME}" --instance "${DB_INSTANCE}"

secret_exists() { exists gcloud secrets describe "$1"; }
create_secret() {  # name, value on stdin
  gcloud secrets create "$1" --replication-policy automatic --data-file - >/dev/null
}

if ! secret_exists medisense-database-url; then
  step "Database user and DATABASE_URL secret"
  DB_PASSWORD="$(openssl rand -hex 24)"
  if [[ -n "$(gcloud sql users list --instance "${DB_INSTANCE}" --filter "name=${DB_USER}" --format 'value(name)')" ]]; then
    gcloud sql users set-password "${DB_USER}" --instance "${DB_INSTANCE}" --password "${DB_PASSWORD}"
  else
    gcloud sql users create "${DB_USER}" --instance "${DB_INSTANCE}" --password "${DB_PASSWORD}"
  fi
  # Cloud Run reaches Cloud SQL through a Unix socket mounted at /cloudsql.
  printf 'postgresql+psycopg://%s:%s@/%s?host=/cloudsql/%s' \
    "${DB_USER}" "${DB_PASSWORD}" "${DB_NAME}" "${CONNECTION_NAME}" | create_secret medisense-database-url
  unset DB_PASSWORD
fi

if ! secret_exists medisense-secret-key; then
  step "JWT signing key secret"
  openssl rand -base64 48 | tr -d '\n' | create_secret medisense-secret-key
fi

if ! secret_exists medisense-google-api-key; then
  step "Gemini API key secret"
  echo "Create a key at https://aistudio.google.com/apikey (or 'Create Gemini API key' in the console)."
  read -r -s -p "Paste your Gemini API key (input is hidden): " GEMINI_KEY; echo
  [[ -n "${GEMINI_KEY}" ]] || { echo "No key entered." >&2; exit 1; }
  printf '%s' "${GEMINI_KEY}" | create_secret medisense-google-api-key
  unset GEMINI_KEY
fi

for secret in medisense-database-url medisense-secret-key medisense-google-api-key; do
  gcloud secrets add-iam-policy-binding "${secret}" \
    --member "serviceAccount:${SA_EMAIL}" --role roles/secretmanager.secretAccessor >/dev/null
done

step "Building the API image with Cloud Build (~10 minutes: PyTorch + EasyOCR models)"
gcloud builds submit --tag "${IMAGE}" --timeout 45m .

step "Running database migrations (Cloud Run job)"
gcloud run jobs deploy "${SERVICE}-migrate" \
  --image "${IMAGE}" --region "${REGION}" --service-account "${SA_EMAIL}" \
  --set-cloudsql-instances "${CONNECTION_NAME}" \
  --set-secrets DATABASE_URL=medisense-database-url:latest \
  --command python --args=-m,alembic,upgrade,head \
  --max-retries 0 --task-timeout 10m
gcloud run jobs execute "${SERVICE}-migrate" --region "${REGION}" --wait

step "Deploying the API to Cloud Run"
gcloud run deploy "${SERVICE}" \
  --image "${IMAGE}" --region "${REGION}" --service-account "${SA_EMAIL}" \
  --add-cloudsql-instances "${CONNECTION_NAME}" \
  --set-secrets DATABASE_URL=medisense-database-url:latest,SECRET_KEY=medisense-secret-key:latest,GOOGLE_API_KEY=medisense-google-api-key:latest \
  --set-env-vars "^@^STORAGE_BACKEND=gcs@GCS_BUCKET=${BUCKET}@OCR_ENGINE=easyocr@FRONTEND_ORIGINS=${FRONTEND_ORIGINS}@GEMINI_MODEL=${GEMINI_MODEL}@GEMINI_EMBEDDING_MODEL=${GEMINI_EMBEDDING_MODEL}" \
  --memory 4Gi --cpu 2 --cpu-boost --timeout 300 \
  --min-instances 0 --max-instances 3 --concurrency 4 \
  --allow-unauthenticated

step "BigQuery dataset and log sink for anonymous usage events"
exists bq --location "${REGION}" show --dataset "${PROJECT_ID}:${BQ_DATASET}" || \
  bq --location "${REGION}" mk --dataset --description "MediSense anonymous usage events" "${PROJECT_ID}:${BQ_DATASET}"
SINK_FILTER="resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"${SERVICE}\" AND jsonPayload.medisense_event:*"
if ! exists gcloud logging sinks describe medisense-events; then
  gcloud logging sinks create medisense-events \
    "bigquery.googleapis.com/projects/${PROJECT_ID}/datasets/${BQ_DATASET}" \
    --log-filter "${SINK_FILTER}" --use-partitioned-tables
fi
SINK_WRITER="$(gcloud logging sinks describe medisense-events --format 'value(writerIdentity)')"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member "${SINK_WRITER}" --role roles/bigquery.dataEditor --condition None >/dev/null

API_URL="$(gcloud run services describe "${SERVICE}" --region "${REGION}" --format 'value(status.url)')"
step "Done"
echo "API URL:        ${API_URL}"
echo "Health check:   ${API_URL}/health/ready"
echo "Swagger docs:   ${API_URL}/docs"
echo "Set VITE_API_BASE_URL=${API_URL} on the Vercel frontend project."
