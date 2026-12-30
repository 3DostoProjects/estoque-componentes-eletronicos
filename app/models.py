# Estoque de Componentes Eletrônicos: tabela do estoque
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE
from sqlalchemy import Column, Integer, String, Float, Text
from app.database import Base


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)
    quantity = Column(Integer, nullable=False, default=0)
    location = Column(String(100), default="")
    unit_value = Column(Float, default=0.0)
    datasheet_link = Column(String(500), default="")
    notes = Column(Text, default="")
