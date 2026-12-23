ALTER TABLE ${schema}.leave_request ADD COLUMN approver_emp_id bigint;
CREATE TABLE IF NOT EXISTS ${schema}.leave_type (
    leave_type_id uuid PRIMARY KEY,
    name text NOT NULL,
    max_days int
);
