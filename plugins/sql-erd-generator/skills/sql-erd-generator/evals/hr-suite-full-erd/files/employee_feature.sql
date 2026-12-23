-- Employee module: base tables
CREATE TYPE employment_status AS ENUM ('ACTIVE', 'ON_NOTICE', 'EXITED');

CREATE TABLE IF NOT EXISTS tenant (
    id            BIGSERIAL PRIMARY KEY,
    code          VARCHAR(30) NOT NULL UNIQUE,
    name          VARCHAR(150) NOT NULL,
    created_at    TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE IF NOT EXISTS department (
    id            BIGSERIAL PRIMARY KEY,
    tenant_id     BIGINT NOT NULL,
    name          VARCHAR(120) NOT NULL,
    parent_id     BIGINT,
    head_employee_id BIGINT,
    CONSTRAINT uq_department_name UNIQUE (tenant_id, name),
    CONSTRAINT fk_department_tenant FOREIGN KEY (tenant_id) REFERENCES tenant (id)
);

CREATE TABLE IF NOT EXISTS employee (
    id             BIGSERIAL PRIMARY KEY,
    tenant_id      BIGINT NOT NULL REFERENCES tenant (id),
    department_id  BIGINT REFERENCES department (id) ON DELETE SET NULL,
    emp_code       VARCHAR(20) NOT NULL,
    first_name     VARCHAR(80) NOT NULL,
    last_name      VARCHAR(80),
    email          VARCHAR(160) UNIQUE,
    status         employment_status NOT NULL DEFAULT 'ACTIVE'::employment_status,
    joined_on      DATE NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_employee_code UNIQUE (tenant_id, emp_code)
);
COMMENT ON TABLE employee IS 'One row per person; it''s never hard-deleted';
COMMENT ON COLUMN employee.joined_on IS 'Date of joining, used for leave accrual';

CREATE INDEX IF NOT EXISTS idx_employee_department ON employee (department_id);
INSERT INTO tenant (code, name) VALUES ('demo; not a statement', 'Demo') ON CONFLICT DO NOTHING;
