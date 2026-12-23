CREATE TABLE salary_structure (
    id BIGSERIAL PRIMARY KEY,
    employee_id BIGINT NOT NULL REFERENCES employee(id),
    effective_from DATE NOT NULL,
    ctc NUMERIC(14,2) NOT NULL
);
CREATE TABLE salary_component (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    kind VARCHAR(12) NOT NULL DEFAULT 'EARNING'
);
CREATE TABLE salary_structure_line (
    salary_structure_id BIGINT NOT NULL REFERENCES salary_structure(id) ON DELETE CASCADE,
    salary_component_id BIGINT NOT NULL REFERENCES salary_component(id),
    amount NUMERIC(14,2) NOT NULL,
    PRIMARY KEY (salary_structure_id, salary_component_id)
);
CREATE TABLE payroll_run (
    id BIGSERIAL PRIMARY KEY,
    tenant_id BIGINT NOT NULL,
    period CHAR(7) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'DRAFT',
    legacy_ref VARCHAR(40)
);
CREATE TABLE payslip (
    id BIGSERIAL PRIMARY KEY,
    payroll_run_id BIGINT NOT NULL,
    employee_id BIGINT NOT NULL,
    gross NUMERIC(14,2), deductions NUMERIC(14,2),
    net NUMERIC(14,2) GENERATED ALWAYS AS (gross - deductions) STORED,
    CONSTRAINT uq_payslip UNIQUE (payroll_run_id, employee_id)
);
