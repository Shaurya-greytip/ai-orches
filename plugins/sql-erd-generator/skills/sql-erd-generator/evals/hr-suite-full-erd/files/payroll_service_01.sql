ALTER TABLE payroll_run DROP COLUMN legacy_ref;
ALTER TABLE payslip ADD CONSTRAINT fk_payslip_run FOREIGN KEY (payroll_run_id) REFERENCES payroll_run (id) ON DELETE CASCADE ON UPDATE NO ACTION;
CREATE TABLE payroll_audit (
    id BIGSERIAL PRIMARY KEY,
    reference_type VARCHAR(30) NOT NULL,
    reference_id BIGINT NOT NULL,
    payload JSONB DEFAULT '{}'::jsonb
);
