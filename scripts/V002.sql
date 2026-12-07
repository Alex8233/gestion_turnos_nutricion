BEGIN;

CREATE TABLE profesional_paciente (

    id_profesional INTEGER NOT NULL,

    id_paciente INTEGER NOT NULL,

    fecha_asignacion TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    PRIMARY KEY (id_profesional, id_paciente),

    FOREIGN KEY (id_profesional)
        REFERENCES profesionales(id_profesional),

    FOREIGN KEY (id_paciente)
        REFERENCES pacientes(id_paciente)

);

CREATE INDEX idx_profesional_paciente_paciente
ON profesional_paciente(id_paciente);

ALTER TABLE profesional_paciente
ENABLE ROW LEVEL SECURITY;

COMMIT;


INSERT INTO profesional_paciente (
    id_profesional,
    id_paciente
)
SELECT DISTINCT
    id_profesional,
    id_paciente
FROM turnos
WHERE is_active = TRUE
AND estado IN ('Reservado', 'Realizado')
ON CONFLICT DO NOTHING;