#!/usr/bin/env python
"""Script para crear datos de prueba"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from clientes.models import Cliente
from rutas.models import Ruta
from envios.models import Empleado, Encomienda
from config.choices import EstadoGeneral, EstadoEnvio
from decimal import Decimal
from django.utils import timezone
import random

print("Creando datos de prueba...")

# Crear usuario para autenticación
user, created = User.objects.get_or_create(
    username='admin',
    defaults={'email': 'admin@enc.pe', 'is_staff': True, 'is_superuser': True}
)
if created:
    user.set_password('admin123')
    user.save()
    print("Usuario creado: admin / admin123")
else:
    print("Usuario admin ya existe")

# Crear empleados
empleados = []
nombres = ['Juan', 'Maria', 'Luis', 'Ana', 'Carlos']
apellidos = ['Garcia', 'Lopez', 'Mendoza', 'Rodriguez', 'Torres']
cargos = ['Operador', 'Supervisor', 'Encargado']

for i in range(1, 4):
    emp, created = Empleado.objects.get_or_create(
        codigo=f'EMP-{i:03d}',
        defaults={
            'nombres': random.choice(nombres),
            'apellidos': random.choice(apellidos),
            'cargo': random.choice(cargos),
            'email': f'emp{i}@enc.pe',
            'fecha_ingreso': timezone.now().date(),
            'estado': EstadoGeneral.ACTIVO
        }
    )
    empleados.append(emp)

print(f"Empleados: {len(empleados)}")

# Crear clientes
clientes = []
nombres_cli = ['Pedro', 'Carmen', 'Rosa', 'Jorge', 'Lucia', 'Miguel', 'Sofia']
apellidos_cli = ['Vargas', 'Huerta', 'Flores', 'Castro', 'Jimenez']

for i in range(1, 11):
    cli, created = Cliente.objects.get_or_create(
        nro_doc=f'{(70000000 + i):08d}',
        defaults={
            'tipo_doc': 'DNI',
            'nombres': random.choice(nombres_cli),
            'apellidos': random.choice(apellidos_cli),
            'telefono': f'999{random.randint(100000, 999999)}',
            'direccion': f'Calle {random.randint(1, 100)} #{i*10}',
            'estado': EstadoGeneral.ACTIVO
        }
    )
    clientes.append(cli)

print(f"Clientes: {len(clientes)}")

# Crear rutas
rutas = []
ciudades = ['Lima', 'Arequipa', 'Cusco', 'Trujillo', 'Chiclayo', 'Iquitos', 'Piura']

for i, ciudad in enumerate(ciudades, 1):
    ruta, created = Ruta.objects.get_or_create(
        codigo=f'RUT-{i:02d}',
        defaults={
            'origen': 'Lima',
            'destino': ciudad,
            'precio_base': Decimal(str(random.randint(25, 80))),
            'dias_entrega': random.randint(1, 5),
            'estado': EstadoGeneral.ACTIVO
        }
    )
    rutas.append(ruta)

print(f"Rutas: {len(rutas)}")

# Crear encomiendas con diferentes estados
estados = ['PE', 'TR', 'DE', 'EN', 'DV']
descripciones = ['Ropa', 'Electronica', 'Documentos', 'Regalos', 'Libros', 'Zapatos', 'Juguetes']
hoy = timezone.now().date()

for i in range(1, 21):
    estado = random.choice(estados)
    fecha_est = hoy + timezone.timedelta(days=random.randint(2, 7))

    fecha_real = None
    if estado == 'EN':
        fecha_real = fecha_est - timezone.timedelta(days=random.randint(0, 1))

    # Asegurar que remitente != destinatario
    remitente = random.choice(clientes)
    destinatario = random.choice(clientes)
    while destinatario == remitente:
        destinatario = random.choice(clientes)

    enc = Encomienda(
        codigo=f'ENC-2026-{i:04d}',
        descripcion=f'Paquete {i} - {random.choice(descripciones)}',
        peso_kg=Decimal(str(random.randint(1, 20))),
        remitente=remitente,
        destinatario=destinatario,
        ruta=random.choice(rutas),
        empleado_registro=random.choice(empleados),
        estado=estado,
        costo_envio=Decimal(str(random.randint(25, 100))),
        fecha_entrega_est=fecha_est,
        fecha_entrega_real=fecha_real,
    )
    enc.save(skip_validation=True)

print(f"Encomiendas: {Encomienda.objects.count()}")

print("\n" + "="*50)
print("RESUMEN DE DATOS CREADOS")
print("="*50)
print(f"Usuarios: {User.objects.count()}")
print(f"Empleados: {Empleado.objects.count()}")
print(f"Clientes: {Cliente.objects.count()}")
print(f"Rutas: {Ruta.objects.count()}")
print(f"Encomiendas: {Encomienda.objects.count()}")
print("\n" + "="*50)
print("CREDENCIALES DE ACCESO")
print("="*50)
print("Usuario: admin")
print("Password: admin123")
print("="*50)