-- Datos de demostracion. Ejecutar una sola vez sobre tablas vacias.
BEGIN;
DO $$
BEGIN
 IF EXISTS (SELECT 1 FROM public.persona) OR
    EXISTS (SELECT 1 FROM public.pacientes) OR
    EXISTS (SELECT 1 FROM public.profesionales) OR
    EXISTS (SELECT 1 FROM public.especialidades) OR
    EXISTS (SELECT 1 FROM public.tipos_consulta) OR
    EXISTS (SELECT 1 FROM public.profesional_especialidad) OR
    EXISTS (SELECT 1 FROM public.turnos) OR
    EXISTS (SELECT 1 FROM public.prestaciones) OR
    EXISTS (SELECT 1 FROM public.pagos) THEN
  RAISE EXCEPTION 'Las tablas deben estar vacias para cargar seed.sql';
 END IF;
END $$;

INSERT INTO persona (id_persona,nombre,apellido,dni,fecha_nacimiento,telefono,email) VALUES
(1,'Julian','Lopez','00000001','1975-04-08','1150000001','julian.lopez1@example.com'),
(2,'Ana','Garcia','00000002','1976-07-15','1150000002','ana.garcia2@example.com'),
(3,'Pedro','Diaz','00000003','1977-10-22','1150000003','pedro.diaz3@example.com'),
(4,'Maria','Fernandez','00000004','1978-01-01','1150000004','maria.fernandez4@example.com'),
(5,'Lucia','Sosa','00000005','1979-04-08','1150000005','lucia.sosa5@example.com'),
(6,'Martin','Perez','00000006','1980-07-15','1150000006','martin.perez6@example.com'),
(7,'Carla','Ruiz','00000007','1981-10-22','1150000007',NULL),
(8,'Tomas','Benitez','00000008','1982-01-01','1150000008','tomas.benitez8@example.com'),
(9,'Paula','Romero','00000009','1983-04-08',NULL,'paula.romero9@example.com'),
(10,'Diego','Castro','00000010','1984-07-15','1150000010','diego.castro10@example.com'),
(11,'Valentina','Medina','00000011','1985-10-22','1150000011','valentina.medina11@example.com'),
(12,'Nicolas','Herrera','00000012','1986-01-01','1150000012','nicolas.herrera12@example.com'),
(13,'Camila','Alvarez','00000013','1987-04-08','1150000013','camila.alvarez13@example.com'),
(14,'Federico','Torres','00000014','1988-07-15','1150000014',NULL),
(15,'Florencia','Molina','00000015','1989-10-22','1150000015','florencia.molina15@example.com'),
(16,'Agustin','Gimenez','00000016','1990-01-01','1150000016','agustin.gimenez16@example.com'),
(17,'Rocio','Silva','00000017','1991-04-08','1150000017','rocio.silva17@example.com'),
(18,'Santiago','Acosta','00000018','1992-07-15',NULL,'santiago.acosta18@example.com'),
(19,'Melina','Suarez','00000019','1993-10-22','1150000019','melina.suarez19@example.com'),
(20,'Facundo','Navarro','00000020','1994-01-01','1150000020','facundo.navarro20@example.com'),
(21,'Daniela','Ortega','00000021','1995-04-08','1150000021',NULL),
(22,'Bruno','Cabrera','00000022','1996-07-15','1150000022','bruno.cabrera22@example.com'),
(23,'Malena','Ramos','00000023','1997-10-22','1150000023','malena.ramos23@example.com'),
(24,'Sebastian','Vega','00000024','1998-01-01','1150000024','sebastian.vega24@example.com'),
(25,'Candela','Ibarra','00000025','1999-04-08','1150000025','candela.ibarra25@example.com'),
(26,'Joaquin','Morales','00000026','2000-07-15','1150000026','joaquin.morales26@example.com'),
(27,'Noelia','Arias','00000027','2001-10-22',NULL,'noelia.arias27@example.com'),
(28,'Emiliano','Rios','00000028','2002-01-01','1150000028',NULL),
(29,'Abril','Peralta','00000029','1974-04-08','1150000029','abril.peralta29@example.com'),
(30,'Leonardo','Nunez','00000030','1975-07-15','1150000030','leonardo.nunez30@example.com'),
(31,'Profesional','Demo Uno','00000031',NULL,NULL,NULL),
(32,'Laura','Gomez','00000032',NULL,NULL,NULL),
(33,'Sofia','Perez','00000033',NULL,NULL,NULL);

INSERT INTO pacientes (id_paciente,id_persona) VALUES
(1,1),
(2,2),
(3,3),
(4,4),
(5,5),
(6,6),
(7,7),
(8,8),
(9,9),
(10,10),
(11,11),
(12,12),
(13,13),
(14,14),
(15,15),
(16,16),
(17,17),
(18,18),
(19,19),
(20,20),
(21,21),
(22,22),
(23,23),
(24,24),
(25,25),
(26,26),
(27,27),
(28,28),
(29,29),
(30,30);

INSERT INTO profesionales (id_profesional,id_persona,matricula) VALUES
(1,31,'123213421'),
(2,32,'456789123'),
(3,33,'789456123');

INSERT INTO especialidades (id_especialidad,nombre,descripcion) VALUES
(1,'Nutricion clinica','Atencion nutricional general'),
(2,'Nutricion deportiva','Alimentacion y actividad fisica'),
(3,'Nutricion pediatrica','Atencion infantil y adolescente'),
(4,'Educacion alimentaria','Habitos alimentarios saludables');

INSERT INTO tipos_consulta (id_tipo_consulta,nombre,modalidad,duracion_minutos,tarifa_actual,ubicacion_o_plataforma) VALUES
(1,'Primera consulta','Presencial',60,48000.00,'Consultorio N3'),
(2,'Primera consulta','Virtual',60,40000.00,'Zoom'),
(3,'Seguimiento','Presencial',30,38000.00,'Consultorio N3'),
(4,'Seguimiento','Virtual',30,30000.00,'Zoom');

INSERT INTO profesional_especialidad (id_profesional,id_especialidad,fecha_acreditacion) VALUES
(1,1,'2021-03-15'),
(1,2,'2023-08-01'),
(1,4,'2024-04-22'),
(2,1,'2020-07-12'),
(2,4,'2022-06-09'),
(3,3,'2021-10-05'),
(3,1,'2024-02-16');

INSERT INTO turnos (id_turno,fecha,hora,estado,id_paciente,id_profesional,id_tipo_consulta) VALUES
(1,'2026-08-10','08:00:00','Realizado',7,1,1),
(2,'2026-08-10','12:00:00','Realizado',14,2,2),
(3,'2026-08-10','17:00:00','Realizado',21,3,3),
(4,'2026-08-11','09:00:00','Realizado',28,1,4),
(5,'2026-08-11','13:00:00','Realizado',5,2,1),
(6,'2026-08-11','18:00:00','Realizado',12,3,2),
(7,'2026-08-12','10:00:00','Realizado',19,1,3),
(8,'2026-08-12','14:00:00','Realizado',26,2,4),
(9,'2026-08-12','19:00:00','Realizado',3,3,1),
(10,'2026-08-13','11:00:00','Realizado',10,1,2),
(11,'2026-08-13','15:00:00','Realizado',17,2,3),
(12,'2026-08-13','20:00:00','Realizado',24,3,4),
(13,'2026-08-14','08:00:00','Realizado',1,1,1),
(14,'2026-08-14','16:00:00','Realizado',8,2,2),
(15,'2026-08-14','17:00:00','Realizado',15,3,3),
(16,'2026-08-15','09:00:00','Realizado',22,1,4),
(17,'2026-08-15','12:00:00','Realizado',29,2,1),
(18,'2026-08-15','18:00:00','Realizado',6,3,2),
(19,'2026-08-16','10:00:00','Realizado',13,1,3),
(20,'2026-08-16','13:00:00','Realizado',20,2,4),
(21,'2026-08-16','19:00:00','Realizado',27,3,1),
(22,'2026-08-17','11:00:00','Realizado',4,1,2),
(23,'2026-08-17','14:00:00','Realizado',11,2,3),
(24,'2026-08-17','20:00:00','Realizado',18,3,4),
(25,'2026-08-18','08:00:00','Realizado',25,1,1),
(26,'2026-08-18','15:00:00','Realizado',2,2,2),
(27,'2026-08-18','17:00:00','Realizado',9,3,3),
(28,'2026-08-19','09:00:00','Realizado',16,1,4),
(29,'2026-08-19','16:00:00','Realizado',23,2,1),
(30,'2026-08-19','18:00:00','Realizado',30,3,2),
(31,'2026-08-20','10:00:00','Realizado',7,1,3),
(32,'2026-08-20','12:00:00','Realizado',14,2,4),
(33,'2026-08-20','19:00:00','Realizado',21,3,1),
(34,'2026-08-21','11:00:00','Realizado',28,1,2),
(35,'2026-08-21','13:00:00','Realizado',5,2,3),
(36,'2026-08-21','20:00:00','Realizado',12,3,4),
(37,CURRENT_DATE + 1,'08:00:00','Reservado',19,1,1),
(38,CURRENT_DATE + 2,'14:00:00','Reservado',26,2,2),
(39,CURRENT_DATE + 3,'17:00:00','Reservado',3,3,3),
(40,CURRENT_DATE + 4,'09:00:00','Reservado',10,1,4),
(41,CURRENT_DATE + 5,'15:00:00','Reservado',17,2,1),
(42,CURRENT_DATE + 6,'18:00:00','Reservado',24,3,2),
(43,CURRENT_DATE + 7,'10:00:00','Reservado',1,1,3),
(44,CURRENT_DATE + 8,'16:00:00','Reservado',8,2,4),
(45,CURRENT_DATE + 9,'19:00:00','Reservado',15,3,1),
(46,CURRENT_DATE + 10,'11:00:00','Reservado',22,1,2),
(47,'2026-08-25','12:00:00','Cancelado',29,2,3),
(48,'2026-08-25','20:00:00','Cancelado',6,3,4),
(49,'2026-08-26','08:00:00','Cancelado',13,1,1),
(50,'2026-08-26','13:00:00','Cancelado',20,2,2),
(51,'2026-08-26','17:00:00','Cancelado',27,3,3),
(52,'2026-08-27','09:00:00','Cancelado',4,1,4),
(53,'2026-08-27','14:00:00','Cancelado',11,2,1),
(54,'2026-08-27','18:00:00','Cancelado',18,3,2),
(55,'2026-08-28','10:00:00','Ausente',25,1,3),
(56,'2026-08-28','15:00:00','Ausente',2,2,4),
(57,'2026-08-28','19:00:00','Ausente',9,3,1),
(58,'2026-08-29','11:00:00','Ausente',16,1,2),
(59,'2026-08-29','16:00:00','Ausente',23,2,3),
(60,'2026-08-29','20:00:00','Ausente',30,3,4);

INSERT INTO prestaciones (id_prestacion,id_turno,fecha_realizacion,importe_cobrado,observacion_administrativa) VALUES
(1,1,'2026-08-10 08:00:00',48000.00,'Atencion nutricional realizada'),
(2,2,'2026-08-10 12:00:00',40000.00,'Atencion nutricional realizada'),
(3,3,'2026-08-10 17:00:00',38000.00,'Atencion nutricional realizada'),
(4,4,'2026-08-11 09:00:00',30000.00,'Atencion nutricional realizada'),
(5,5,'2026-08-11 13:00:00',48000.00,NULL),
(6,6,'2026-08-11 18:00:00',40000.00,'Atencion nutricional realizada'),
(7,7,'2026-08-12 10:00:00',38000.00,'Atencion nutricional realizada'),
(8,8,'2026-08-12 14:00:00',30000.00,'Atencion nutricional realizada'),
(9,9,'2026-08-12 19:00:00',46000.00,'Atencion nutricional realizada'),
(10,10,'2026-08-13 11:00:00',40000.00,NULL),
(11,11,'2026-08-13 15:00:00',39000.00,'Atencion nutricional realizada'),
(12,12,'2026-08-13 20:00:00',30000.00,'Atencion nutricional realizada'),
(13,13,'2026-08-14 08:00:00',48000.00,'Atencion nutricional realizada'),
(14,14,'2026-08-14 16:00:00',40000.00,'Atencion nutricional realizada'),
(15,15,'2026-08-14 17:00:00',38000.00,NULL),
(16,16,'2026-08-15 09:00:00',30000.00,'Atencion nutricional realizada'),
(17,17,'2026-08-15 12:00:00',48000.00,'Atencion nutricional realizada'),
(18,18,'2026-08-15 18:00:00',38000.00,'Atencion nutricional realizada'),
(19,19,'2026-08-16 10:00:00',38000.00,'Atencion nutricional realizada'),
(20,20,'2026-08-16 13:00:00',30000.00,NULL),
(21,21,'2026-08-16 19:00:00',48000.00,'Atencion nutricional realizada'),
(22,22,'2026-08-17 11:00:00',41000.00,'Atencion nutricional realizada'),
(23,23,'2026-08-17 14:00:00',38000.00,'Atencion nutricional realizada'),
(24,24,'2026-08-17 20:00:00',30000.00,'Atencion nutricional realizada'),
(25,25,'2026-08-18 08:00:00',48000.00,NULL),
(26,26,'2026-08-18 15:00:00',40000.00,'Atencion nutricional realizada'),
(27,27,'2026-08-18 17:00:00',36000.00,'Atencion nutricional realizada'),
(28,28,'2026-08-19 09:00:00',30000.00,'Atencion nutricional realizada'),
(29,29,'2026-08-19 16:00:00',48000.00,'Atencion nutricional realizada'),
(30,30,'2026-08-19 18:00:00',40000.00,NULL),
(31,31,'2026-08-20 10:00:00',38000.00,'Atencion nutricional realizada'),
(32,32,'2026-08-20 12:00:00',30000.00,'Atencion nutricional realizada'),
(33,33,'2026-08-20 19:00:00',49000.00,'Atencion nutricional realizada'),
(34,34,'2026-08-21 11:00:00',40000.00,'Atencion nutricional realizada'),
(35,35,'2026-08-21 13:00:00',38000.00,NULL),
(36,36,'2026-08-21 20:00:00',28000.00,'Atencion nutricional realizada');

INSERT INTO pagos (id_pago,id_prestacion,fecha_pago,importe,medio_pago) VALUES
(1,1,'2026-08-10 21:30:00',48000.00,'Transferencia'),
(2,2,'2026-08-10 21:30:00',40000.00,'Tarjeta'),
(3,3,'2026-08-10 21:30:00',38000.00,'Efectivo'),
(4,4,'2026-08-11 21:30:00',30000.00,'Transferencia'),
(5,5,'2026-08-11 21:30:00',48000.00,'Tarjeta'),
(6,6,'2026-08-11 21:30:00',40000.00,'Efectivo'),
(7,7,'2026-08-12 21:30:00',38000.00,'Transferencia'),
(8,8,'2026-08-12 21:30:00',30000.00,'Tarjeta'),
(9,9,'2026-08-12 21:30:00',46000.00,'Efectivo'),
(10,10,'2026-08-13 21:30:00',40000.00,'Transferencia'),
(11,11,'2026-08-13 21:30:00',39000.00,'Tarjeta'),
(12,12,'2026-08-13 21:30:00',30000.00,'Efectivo'),
(13,13,'2026-08-14 21:30:00',48000.00,'Transferencia'),
(14,14,'2026-08-14 21:30:00',40000.00,'Tarjeta'),
(15,15,'2026-08-14 21:30:00',38000.00,'Efectivo'),
(16,16,'2026-08-15 21:30:00',30000.00,'Transferencia'),
(17,17,'2026-08-15 21:30:00',48000.00,'Tarjeta'),
(18,18,'2026-08-15 21:30:00',38000.00,'Efectivo'),
(19,19,'2026-08-16 21:30:00',38000.00,'Transferencia'),
(20,20,'2026-08-16 21:30:00',30000.00,'Tarjeta'),
(21,21,'2026-08-16 21:30:00',48000.00,'Efectivo'),
(22,22,'2026-08-17 21:30:00',41000.00,'Transferencia'),
(23,23,'2026-08-17 21:30:00',15200.00,'Transferencia'),
(24,23,'2026-08-17 21:45:00',7600.00,'Efectivo'),
(25,24,'2026-08-17 21:30:00',12000.00,'Transferencia'),
(26,24,'2026-08-17 21:45:00',6000.00,'Efectivo'),
(27,25,'2026-08-18 21:30:00',19200.00,'Transferencia'),
(28,25,'2026-08-18 21:45:00',9600.00,'Efectivo'),
(29,26,'2026-08-18 21:30:00',16000.00,'Transferencia'),
(30,26,'2026-08-18 21:45:00',8000.00,'Efectivo'),
(31,27,'2026-08-18 21:30:00',14400.00,'Transferencia'),
(32,27,'2026-08-18 21:45:00',7200.00,'Efectivo');

-- Ajustar secuencias de identificadores.
SELECT setval(pg_get_serial_sequence('public.persona', 'id_persona'), (SELECT MAX(id_persona) FROM public.persona), true);
SELECT setval(pg_get_serial_sequence('public.pacientes', 'id_paciente'), (SELECT MAX(id_paciente) FROM public.pacientes), true);
SELECT setval(pg_get_serial_sequence('public.profesionales', 'id_profesional'), (SELECT MAX(id_profesional) FROM public.profesionales), true);
SELECT setval(pg_get_serial_sequence('public.especialidades', 'id_especialidad'), (SELECT MAX(id_especialidad) FROM public.especialidades), true);
SELECT setval(pg_get_serial_sequence('public.tipos_consulta', 'id_tipo_consulta'), (SELECT MAX(id_tipo_consulta) FROM public.tipos_consulta), true);
SELECT setval(pg_get_serial_sequence('public.turnos', 'id_turno'), (SELECT MAX(id_turno) FROM public.turnos), true);
SELECT setval(pg_get_serial_sequence('public.prestaciones', 'id_prestacion'), (SELECT MAX(id_prestacion) FROM public.prestaciones), true);
SELECT setval(pg_get_serial_sequence('public.pagos', 'id_pago'), (SELECT MAX(id_pago) FROM public.pagos), true);
COMMIT;
