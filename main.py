from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx

app = FastAPI()

# Configuración de CORS para que Next.js pueda comunicarse sin bloqueos
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# URL base de tu Core de Django
DJANGO_API = "http://127.0.0.1:8000/api/v1"

# Modelo de datos que recibe desde el Frontend (Next.js)
class SaleRequest(BaseModel):
    medicine_id: str
    quantity: int

# 1. Health Check (Para el semáforo verde en tu Navbar)
@app.get("/health/")
async def health_check():
    return {"status": "ok", "message": "Microservicio de Ventas operando al 100%"}

# 2. Endpoint Transaccional Principal
@app.post("/process_sale/")
async def process_sale(request: SaleRequest):
    async with httpx.AsyncClient() as client:
        # PASO 1: Obtener detalles de la medicina (para saber su precio)
        med_res = await client.get(f"{DJANGO_API}/medicines/{request.medicine_id}/")
        if med_res.status_code != 200:
            raise HTTPException(status_code=404, detail="Medicina no encontrada en el catálogo.")
        
        medicine_data = med_res.json()
        price = float(medicine_data["price"])

        # PASO 2: Verificar el Stock Físico
        stock_res = await client.get(f"{DJANGO_API}/stock/")
        all_stocks = stock_res.json()
        
        # Filtramos para encontrar el lote correcto que tenga cajas disponibles
        valid_stock = None
        for stock in all_stocks:
            if stock['medicine_id'] == request.medicine_id and stock['quantity'] >= request.quantity:
                valid_stock = stock
                break
        
        if not valid_stock:
            raise HTTPException(status_code=400, detail="Stock insuficiente o lote agotado.")

        # PASO 3: Descontar el stock (Reducción en Django)
        new_quantity = valid_stock['quantity'] - request.quantity
        put_payload = {
            "medicine_id": valid_stock['medicine_id'],
            "batch_number": valid_stock['batch_number'],
            "quantity": new_quantity
        }
        
        update_res = await client.put(f"{DJANGO_API}/stock/{valid_stock['id']}/", json=put_payload)
        if update_res.status_code not in [200, 204]:
            raise HTTPException(status_code=500, detail="Error de consistencia al descontar inventario.")

        # PASO 4: Registrar la Venta Oficial en la Base de Datos
        sale_payload = {
            "medicine": request.medicine_id,
            "quantity": request.quantity,
            "total": price * request.quantity
        }
        
        sale_res = await client.post(f"{DJANGO_API}/sales/", json=sale_payload)
        if sale_res.status_code != 201:
            raise HTTPException(status_code=500, detail="Inventario descontado, pero error al registrar el ticket de venta.")

        return {
            "status": "success", 
            "message": "Transacción completada", 
            "ticket": sale_res.json()
        }