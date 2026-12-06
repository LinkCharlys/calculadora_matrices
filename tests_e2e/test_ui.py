"""Pruebas end-to-end con Playwright contra la app levantada."""

import uuid

from playwright.sync_api import Page, expect


def crear_matriz_texto(page: Page, nombre: str, texto_filas: str) -> None:
    page.locator("#tabText").click()
    page.locator("#matrixName").fill(nombre)
    page.locator("#quickTextInput").fill(texto_filas)
    page.locator("button[onclick='guardarMatriz()']").click()
    expect(page.locator("#toast")).to_contain_text(nombre)


def test_flujo_completo_suma_en_ui(page: Page):
    page.goto("/")
    sufijo = uuid.uuid4().hex[:4]
    nombre_a = f"A-{sufijo}"
    nombre_b = f"B-{sufijo}"

    crear_matriz_texto(page, nombre_a, "1 2\n3 4")
    crear_matriz_texto(page, nombre_b, "5 6\n7 8")

    select1 = page.locator("#selectM1")
    select2 = page.locator("#selectM2")
    opciones = select1.locator("option").all()
    select1.select_option(value=opciones[-2].get_attribute("value"))
    select2.select_option(value=opciones[-1].get_attribute("value"))

    page.locator("#btnEjecutarOp").click()
    expect(page.locator("#resultContainer")).to_contain_text("6")
    expect(page.locator("#resultContainer")).to_contain_text("12")


def test_regresion_xss_nombre_matriz_como_texto(page: Page):
    page.goto("/")
    marca = uuid.uuid4().hex[:6]
    nombre_malicioso = f'<img src=x id="xss-{marca}">'

    crear_matriz_texto(page, nombre_malicioso, "1 0\n0 1")

    expect(page.locator("#matrixList")).to_contain_text(nombre_malicioso)
    expect(page.locator(f"#xss-{marca}")).to_have_count(0)
