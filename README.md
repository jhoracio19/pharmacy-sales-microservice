# Pharmacy Sales Microservice

Este microservicio es el encargado de gestionar las transacciones de venta en el sistema de farmacia. Está construido con FastAPI para garantizar una respuesta de baja latencia y alta concurrencia.

## Funcionamiento
El servicio recibe una solicitud de venta del frontend, valida la información y realiza una petición interna al Core de Inventario (Django) para confirmar y descontar el stock físico.

## Requisitos
- Python 3.10+
- Entorno virtual (venv)

## Instalación y Ejecución

1. Clonar el repositorio:
git clone <URL_DE_ESTE_REPO>
cd pharmacy-sales-microservice

2. Crear y activar el entorno virtual:
python3 -m venv venv
source venv/bin/activate

3. Instalar dependencias:
pip install fastapi uvicorn httpx pydantic

4. Ejecutar el servidor:
uvicorn main:app --reload --port 8001

## Endpoints Principales
- POST /process_sale/: Recibe medicine_id y quantity para procesar una venta.

## Variables de Entorno
Por defecto, este servicio busca el Core de Inventario en http://127.0.0.1:8000/.