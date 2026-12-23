CREATE TABLE IF NOT EXISTS public.invoice (id int, surprise text);
ALTER TABLE public.invoice RENAME TO bill;
ALTER TABLE public.bill RENAME CONSTRAINT invoice_account_id_fkey TO bill_account_fk;
ALTER TABLE public.bill ALTER COLUMN issued TYPE timestamptz USING issued AT TIME ZONE 'UTC', ALTER number SET NOT NULL, ADD due date, ADD CONSTRAINT bill_number_uq UNIQUE (number);
ALTER TABLE public.line DROP CONSTRAINT line_invoice_id_parent_line_fkey;
ALTER TABLE public.account RENAME "Display Name" TO display_name;
ALTER TABLE public.account ALTER COLUMN display_name DROP NOT NULL, ALTER tags DROP NOT NULL;
DROP TABLE IF EXISTS public.old_stuff, public.never_there CASCADE;
CREATE TEMP TABLE scratch AS SELECT 1 AS a;
ALTER TABLE scratch ADD COLUMN b int;
DO $$ DECLARE v_exists boolean; BEGIN
  SELECT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'bill' AND column_name = 'currency') INTO v_exists;
  IF NOT v_exists THEN
    ALTER TABLE public.bill ADD COLUMN currency char(3) NOT NULL DEFAULT 'INR';
  ELSE
    RAISE NOTICE 'already there; skipping';
  END IF;
  BEGIN
    ALTER TABLE public.person ADD COLUMN bill_id int REFERENCES public.bill (id);
  EXCEPTION WHEN duplicate_column THEN NULL;
  END;
  EXECUTE 'CREATE TABLE IF NOT EXISTS public.setting (code text PRIMARY KEY, value text)';
END $$;
CREATE SCHEMA IF NOT EXISTS hr;
CREATE TABLE hr.badge (id serial PRIMARY KEY, person_name text);
