-- One-time normalization for legacy uppercase status rows (PostgreSQL)
-- Run manually against your production database if older rows contain "APPLIED".
UPDATE "Application"
SET "status" = 'Applied'
WHERE UPPER("status") = 'APPLIED' AND "status" <> 'Applied';
