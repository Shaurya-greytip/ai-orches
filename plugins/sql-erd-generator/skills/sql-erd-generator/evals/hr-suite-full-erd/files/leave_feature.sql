CREATE TABLE leave_type (
    id BIGSERIAL PRIMARY KEY,
    tenant_id BIGINT NOT NULL,
    code VARCHAR(20) NOT NULL,
    name VARCHAR(80) NOT NULL,
    is_paid BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (tenant_id, code)
);

CREATE TABLE leave_policy (
    id BIGSERIAL PRIMARY KEY,
    leave_type_id BIGINT NOT NULL REFERENCES leave_type (id) ON DELETE CASCADE,
    annual_quota NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    carry_forward BOOL DEFAULT false
);

CREATE TABLE leave_balance (
    employee_id BIGINT NOT NULL,
    leave_type_id BIGINT NOT NULL,
    leave_year INT NOT NULL,
    balance DECIMAL(5,2) NOT NULL DEFAULT 0,
    PRIMARY KEY (employee_id, leave_type_id, leave_year)
);

CREATE TABLE leave_request (
    id BIGSERIAL PRIMARY KEY,
    employee_id BIGINT NOT NULL,
    leave_type_id BIGINT NOT NULL,
    from_date DATE NOT NULL,
    to_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    half_day_session VARCHAR(10),
    created_by BIGINT,
    CONSTRAINT chk_dates CHECK (to_date >= from_date),
    CONSTRAINT fk_leave_request_employee FOREIGN KEY (employee_id) REFERENCES employee (id)
);

CREATE TABLE leave_approval (
    id BIGSERIAL PRIMARY KEY,
    request_id BIGINT NOT NULL,
    approver_id BIGINT NOT NULL REFERENCES employee(id),
    level SMALLINT NOT NULL,
    decided_at TIMESTAMPTZ,
    UNIQUE (request_id, level)
);
