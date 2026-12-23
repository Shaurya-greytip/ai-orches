ALTER TABLE employee
    ADD COLUMN IF NOT EXISTS manager_id BIGINT,
    ADD COLUMN IF NOT EXISTS phone VARCHAR(20),
    ALTER COLUMN last_name SET NOT NULL;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.table_constraints WHERE constraint_name = 'fk_employee_manager') THEN
        ALTER TABLE employee ADD CONSTRAINT fk_employee_manager FOREIGN KEY (manager_id) REFERENCES employee (id);
    END IF;
END $$;
