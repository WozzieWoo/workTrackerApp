# Registro de Trabajos

Aplicación de escritorio offline para Windows pensada para contratistas que necesitan llevar control de clientes, trabajos, pagos, fotos y reportes.

## Requisitos

- Python 3.10 o superior
- Windows

## Instalación

1. Crea un entorno virtual si lo deseas.
2. Instala dependencias:

```bash
pip install -r requirements.txt
```

## Ejecutar

```bash
python main.py
```

## Funciones

- Dashboard con resumen mensual
- Gestión de clientes
- Gestión de trabajos
- Registro de pagos parciales
- Reportes a Excel y PDF
- Respaldos y restauración de SQLite
- Guardado local de fotos en `fotos/antes` y `fotos/despues`

## Base de datos

La base SQLite se crea automáticamente en `database/registro_trabajos.db` la primera vez que se ejecuta la aplicación.

## Datos de prueba

En la sección `Respaldos` hay un botón para cargar datos de prueba opcionales si la base está vacía.

