-- Example BigQuery queries for MediSense usage events.
-- The log sink writes to dataset `medisense_analytics`; the table name comes from
-- the log name, usually `run_googleapis_com_stdout`. Replace PROJECT_ID.

-- Daily activity by event type
SELECT
  DATE(timestamp) AS day,
  jsonPayload.medisense_event AS event,
  COUNT(*) AS events
FROM `PROJECT_ID.medisense_analytics.run_googleapis_com_stdout`
WHERE jsonPayload.medisense_event IS NOT NULL
GROUP BY day, event
ORDER BY day DESC, events DESC;

-- OCR speed and failure rate by engine
SELECT
  jsonPayload.ocr_engine AS engine,
  COUNT(*) AS runs,
  COUNTIF(jsonPayload.status = 'FAILED') AS failed,
  APPROX_QUANTILES(jsonPayload.duration_ms, 100)[OFFSET(50)] AS p50_ms,
  APPROX_QUANTILES(jsonPayload.duration_ms, 100)[OFFSET(95)] AS p95_ms
FROM `PROJECT_ID.medisense_analytics.run_googleapis_com_stdout`
WHERE jsonPayload.medisense_event = 'ocr_finished'
GROUP BY engine;

-- Share of chat questions the report could not answer
SELECT
  COUNTIF(jsonPayload.answered = FALSE) / COUNT(*) AS unanswered_share
FROM `PROJECT_ID.medisense_analytics.run_googleapis_com_stdout`
WHERE jsonPayload.medisense_event = 'chat_answered';
