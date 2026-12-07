BEGIN;

ALTER TABLE users
ADD COLUMN role VARCHAR(20)
NOT NULL DEFAULT 'profesional';

ALTER TABLE users
ADD COLUMN id_profesional INTEGER;

ALTER TABLE users
ADD CONSTRAINT chk_users_role
CHECK (role IN ('admin', 'profesional'));

ALTER TABLE users
ADD CONSTRAINT fk_users_profesional
FOREIGN KEY (id_profesional)
REFERENCES profesionales(id_profesional);

ALTER TABLE users
ADD CONSTRAINT uq_users_profesional
UNIQUE (id_profesional);

UPDATE users
SET role = 'admin'
WHERE email = 'prueba@example.com';

COMMIT;