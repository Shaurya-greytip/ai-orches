ALTER TABLE ${schema}.leave_request DROP COLUMN reason;
ALTER TABLE ${schema}.leave_request ADD COLUMN reason_id bigint;
CREATE TABLE ${schema}.leave_reason (id bigserial PRIMARY KEY, label text);
CREATE TABLE ${schema}.leave_attachment (
    id bigserial PRIMARY KEY,
    leave_request_id uuid NOT NULL,
    emp_id bigint
);
