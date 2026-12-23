CREATE TABLE IF NOT EXISTS attendance_regularization (
    id BIGSERIAL PRIMARY KEY,
    employee_id BIGINT NOT NULL,
    log_date DATE NOT NULL,
    reason TEXT,
    approver_id BIGINT,
    status VARCHAR(20) DEFAULT 'PENDING' NOT NULL
);
