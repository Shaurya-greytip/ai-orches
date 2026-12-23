ALTER TABLE attendance_regularization ALTER COLUMN status TYPE VARCHAR(30);
ALTER TABLE attendance_regularization DROP COLUMN IF EXISTS reason, ADD COLUMN reason_code VARCHAR(20), ADD COLUMN remarks TEXT;
