# Estoque de Componentes Eletrônicos: servidor e API
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy import func
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import engine, get_db, Base
from app.models import InventoryItem

# --- Pydantic Schemas ---
class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category: str = Field(..., min_length=1, max_length=100)
    quantity: int = Field(0, ge=0)
    location: str = Field("", max_length=100)
    unit_value: float = Field(0.0, ge=0.0)
    datasheet_link: str = Field("", max_length=500)
    notes: str = Field("", max_length=2000)


class ItemResponse(ItemCreate):
    id: int

    model_config = {"from_attributes": True}


class StatsResponse(BaseModel):
    total_items: int
    low_stock_count: int
    total_value: float
    category_count: int


# --- App Lifespan ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Estoque de Componentes Eletrônicos", lifespan=lifespan)

# Serve static frontend
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
async def root():
    return FileResponse(static_dir / "index.html")


# --- REST API ---

@app.get("/api/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(InventoryItem.id)).scalar() or 0
    low = db.query(func.count(InventoryItem.id)).filter(InventoryItem.quantity < 5).scalar() or 0
    total_val = db.query(func.sum(InventoryItem.quantity * InventoryItem.unit_value)).scalar() or 0.0
    cats = db.query(func.count(func.distinct(InventoryItem.category))).scalar() or 0

    return StatsResponse(
        total_items=total,
        low_stock_count=low,
        total_value=round(float(total_val), 2),
        category_count=cats,
    )


@app.get("/api/items", response_model=list[ItemResponse])
def list_items(
    q: str = Query("", description="Busca por nome do componente"),
    category: str = Query("", description="Filtrar por categoria"),
    order: str = Query("name_asc", description="Ordenação: name_asc, name_desc, recent"),
    db: Session = Depends(get_db),
):
    query = db.query(InventoryItem)
    if q.strip():
        search = f"%{q.strip()}%"
        query = query.filter(InventoryItem.name.ilike(search))
    if category.strip():
        query = query.filter(InventoryItem.category == category.strip())

    if order == "name_desc":
        query = query.order_by(func.lower(InventoryItem.name).desc())
    elif order == "recent":
        query = query.order_by(InventoryItem.id.desc())
    else:
        query = query.order_by(func.lower(InventoryItem.name).asc())

    return query.all()


@app.get("/api/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    return item


@app.post("/api/items", response_model=ItemResponse, status_code=201)
def create_item(payload: ItemCreate, db: Session = Depends(get_db)):
    item = InventoryItem(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.put("/api/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, payload: ItemCreate, db: Session = Depends(get_db)):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@app.delete("/api/items/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    db.delete(item)
    db.commit()
    return None
