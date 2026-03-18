import enum
from sqlalchemy import String, Integer, Numeric, Boolean, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.base import TimestampMixin


class CategoriaEnum(str, enum.Enum):
    CPU = "CPU"
    GPU = "GPU"
    RAM = "RAM"
    SSD = "SSD"
    PLACA_MAE = "PLACA_MAE"
    FONTE = "FONTE"
    GABINETE = "GABINETE"
    COOLER = "COOLER"
    OUTRO = "OUTRO"


class Produto(Base, TimestampMixin):
    __tablename__ = "produtos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(200), nullable=False)
    descricao: Mapped[str] = mapped_column(Text, nullable=True)
    preco: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    estoque: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    categoria: Mapped[CategoriaEnum] = mapped_column(
        SAEnum(CategoriaEnum), nullable=False
    )
    ativo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    
    
    
    
    