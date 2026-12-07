"""Pruebas de integración de la API con TestClient."""

import pytest
from fastapi.testclient import TestClient

from main import app, repo

client = TestClient(app)


@pytest.fixture(autouse=True)
def limpiar_repo():
    repo._data.clear()
    repo._next_id = 1
    yield
    repo._data.clear()
    repo._next_id = 1
   def error_intencional(: 


def test_salud():
    r = client.get("/salud")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_crear_y_sumar_matrices():
    m1 = client.post("/matrices", json={"nombre": "A", "datos": [[1, 2], [3, 4]]})
    m2 = client.post("/matrices", json={"nombre": "B", "datos": [[5, 6], [7, 8]]})
    assert m1.status_code == 201
    assert m2.status_code == 201

    res = client.post(f"/operaciones/sumar?id1={m1.json()['id']}&id2={m2.json()['id']}")
    assert res.status_code == 200
    assert res.json() == {"resultado": [[6, 8], [10, 12]]}


def test_operacion_dimensiones_invalidas_responde_400():
    m1 = client.post("/matrices", json={"nombre": "A", "datos": [[1, 2]]}).json()
    m2 = client.post("/matrices", json={"nombre": "B", "datos": [[1], [2]]}).json()
    res = client.post(f"/operaciones/sumar?id1={m1['id']}&id2={m2['id']}")
    assert res.status_code == 400


def test_nan_y_filas_disparejas_responden_422():
    r_nan = client.post(
        "/matrices",
        content='{"nombre": "Bad", "datos": [[NaN]]}',
        headers={"Content-Type": "application/json"},
    )
    assert r_nan.status_code == 422

    r_dispareja = client.post("/matrices", json={"nombre": "Bad", "datos": [[1, 2], [3]]})
    assert r_dispareja.status_code == 422


def test_cabeceras_de_seguridad():
    headers = client.get("/").headers
    assert headers["Content-Security-Policy"].startswith("default-src 'self'")
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "DENY"
