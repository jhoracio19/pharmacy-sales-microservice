import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Microservicio de Ventas")

# Solución de CORS para que React pueda conectarse
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DJANGO_INVENTORY_URL = "http://127.0.0.1:8000/api/v1/stock/reduce_stock/"

class SaleRequest(BaseModel):
    medicine_id: str
    quantity: int

@app.post("/process_sale/")
async def process_sale(sale: SaleRequest):
    async with httpx.AsyncClient() as client:
        payload = {"medicine_id": sale.medicine_id, "quantity": sale.quantity}
        
        # Petición al Core (Django)
        response = await client.post(DJANGO_INVENTORY_URL, json=payload)
        
        if response.status_code == 200:
            return {"status": "success", "message": "Venta exitosa"}
        else:
            # Si Django rechaza por falta de stock
            raise HTTPException(status_code=400, detail="No hay stock suficiente")