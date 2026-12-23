ALTER TABLE ${schema}.leave_request ALTER COLUMN reason SET NOT NULL;
ALTER TABLE ${schema}.notification_template ADD COLUMN leave_type_id uuid;
