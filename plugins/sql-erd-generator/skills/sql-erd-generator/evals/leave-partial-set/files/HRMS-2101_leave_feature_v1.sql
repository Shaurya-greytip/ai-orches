SET search_path TO ${schema};
CREATE TABLE ${schema}.leave_type (
    leave_type_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL
);
CREATE TABLE ${schema}.leave_request (
    leave_request_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    emp_id bigint NOT NULL,
    leave_type_id uuid NOT NULL,
    reason text,
    CONSTRAINT fk_lr_emp FOREIGN KEY (emp_id) REFERENCES ${schema}.employee_master (emp_id)
);
