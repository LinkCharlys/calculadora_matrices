"""Modelos de entrada y salida con validación de rangos y límites."""

from typing import Annotated

from pydantic import BaseModel, Field, field_validator

NumeroFinito = Annotated[float, Field(allow_inf_nan=False, ge=-1_000_000, le=1_000_000)]
FilaMatriz = Annotated[list[NumeroFinito], Field(min_length=1, max_length=10)]
DatosMatriz = Annotated[list[FilaMatriz], Field(min_length=1, max_length=10)]


class MatrixCreate(BaseModel):
    nombre: str = Field(min_length=1, max_length=40)
    datos: DatosMatriz

    @field_validator("datos")
    @classmethod
    def filas_parejas(cls, v: list[list[float]]) -> list[list[float]]:
        largos = {len(fila) for fila in v}
        if len(largos) != 1:
            raise ValueError("todas las filas deben tener el mismo largo")
        return v


class MatrixOut(MatrixCreate):
    id: int
