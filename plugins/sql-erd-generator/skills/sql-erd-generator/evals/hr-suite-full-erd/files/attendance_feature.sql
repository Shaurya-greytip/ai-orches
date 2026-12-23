/* Attendance feature. Runs when attendance is enabled.
   /* nested comment */ still a comment; CREATE TABLE nope (id int); */
CREATE TABLE shift (
    id SERIAL PRIMARY KEY,
    tenant_id BIGINT NOT NULL REFERENCES tenant,
    name VARCHAR(60) NOT NULL,
    starts_at TIME NOT NULL,
    ends_at TIME NOT NULL
);

CREATE TABLE attendance_log (
    id BIGSERIAL,
    employee_id BIGINT NOT NULL,
    shift_id INT,
    log_date DATE NOT NULL,
    punch_in TIMESTAMPTZ,
    punch_out TIMESTAMPTZ,
    CONSTRAINT pk_attendance_log PRIMARY KEY (id, log_date)
) PARTITION BY RANGE (log_date);
CREATE TABLE attendance_log_2026 PARTITION OF attendance_log FOR VALUES FROM ('2026-01-01') TO ('2027-01-01');
CREATE TABLE attendance_log_2027 PARTITION OF attendance_log FOR VALUES FROM ('2027-01-01') TO ('2028-01-01');

ALTER TABLE employee ADD COLUMN IF NOT EXISTS default_shift_id INT REFERENCES shift(id);
