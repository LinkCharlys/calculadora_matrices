"""Capa de API: rutas HTTP, validación de entrada y cabeceras de seguridad."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse

from models.models import MatrixCreate
from repository.repository import MatrixRepository
from services import services

app = FastAPI(
    title="Calculadora de matrices",
    version="1.0.0",
    description="CI/CD con GitHub Actions aplicado a la calculadora de matrices.",
)

repo = MatrixRepository()

# Excepción documentada en CSP para permitir los estilos/scripts embebidos en web/index.html
# y las fuentes de Google Fonts sin romper la interfaz visual.
CSP_APP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; "
    "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
)
CSP_DOCS = (
    "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' https://cdn.jsdelivr.net; img-src 'self' data: https://fastapi.tiangolo.com; "
    "frame-ancestors 'none'"
)


@app.middleware("http")
async def cabeceras_de_seguridad(request: Request, call_next):
    respuesta = await call_next(request)
    es_docs = request.url.path in ("/docs", "/docs/oauth2-redirect")
    respuesta.headers["Content-Security-Policy"] = CSP_DOCS if es_docs else CSP_APP
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["X-Frame-Options"] = "DENY"
    respuesta.headers["Referrer-Policy"] = "no-referrer"
    respuesta.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    respuesta.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    respuesta.headers["Cache-Control"] = "no-store"
    return respuesta


@app.exception_handler(RequestValidationError)
async def entrada_invalida(_request: Request, exc: RequestValidationError):
    errores = [{"loc": e["loc"], "msg": e["msg"], "type": e["type"]} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": errores})


@app.get("/", include_in_schema=False)
def home():
    return FileResponse("./web/index.html")


@app.get("/salud")
def salud():
    return {"status": "ok"}


@app.post("/matrices", status_code=201)
def crear_matriz(payload: MatrixCreate):
    return repo.crear(payload.model_dump())


@app.get("/matrices")
def listar_matrices():
    return repo.listar()


@app.post("/operaciones/sumar")
def sumar_matrices(id1: int, id2: int):
    m1, m2 = repo.obtener(id1), repo.obtener(id2)
    if not m1 or not m2:
        raise HTTPException(404, "matriz no encontrada")
    try:
        return {"resultado": services.sumar(m1["datos"], m2["datos"])}
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/operaciones/multiplicar")
def multiplicar_matrices(id1: int, id2: int):
    m1, m2 = repo.obtener(id1), repo.obtener(id2)
    if not m1 or not m2:
        raise HTTPException(404, "matriz no encontrada")
    try:
        return {"resultado": services.multiplicar(m1["datos"], m2["datos"])}
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/operaciones/transponer")
def transponer_matriz(id: int):
    m = repo.obtener(id)
    if not m:
        raise HTTPException(404, "matriz no encontrada")
    try:
        return {"resultado": services.transponer(m["datos"])}
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/operaciones/determinante")
def determinante_matriz(id: int):
    m = repo.obtener(id)
    if not m:
        raise HTTPException(404, "matriz no encontrada")
    try:
        return {"resultado": services.determinante(m["datos"])}
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
