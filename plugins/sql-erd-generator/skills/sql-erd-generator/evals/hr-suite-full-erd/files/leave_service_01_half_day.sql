-- half_day_session is already in the feature script for tenants that enable leave later
ALTER TABLE leave_request ADD COLUMN IF NOT EXISTS half_day_session VARCHAR(10);
ALTER TABLE leave_request ADD COLUMN IF NOT EXISTS attachment_url TEXT;
