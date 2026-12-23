CREATE TABLE IF NOT EXISTS leave_comp_off (
    id BIGSERIAL PRIMARY KEY,
    leave_request_id BIGINT,
    attendance_regularization_id BIGINT,
    earned_on DATE NOT NULL,
    expires_on DATE
);
DO $do$
DECLARE s text := current_schema();
BEGIN
    EXECUTE format('ALTER TABLE %I.leave_policy ADD COLUMN IF NOT EXISTS max_consecutive_days INT', s);
    EXECUTE 'ALTER TABLE ' || s || '.leave_type ADD COLUMN IF NOT EXISTS color_hex VARCHAR(7)';
END
$do$;
CREATE UNIQUE INDEX IF NOT EXISTS uq_comp_off_request ON leave_comp_off (leave_request_id);
