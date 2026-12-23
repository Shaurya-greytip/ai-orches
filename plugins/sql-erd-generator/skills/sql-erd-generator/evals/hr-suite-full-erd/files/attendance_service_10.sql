-- must run after 2, not between 1 and 2
ALTER TABLE attendance_regularization RENAME COLUMN remarks TO employee_remarks;
