"""Pruebas unitarias de la lógica matricial."""

import pytest

from services import services


def test_sumar_matrices():
    assert services.sumar([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[6, 8], [10, 12]]


def test_multiplicar_matrices():
    a = [[1, 2, 3], [4, 5, 6]]
    b = [[7, 8], [9, 10], [11, 12]]
    assert services.multiplicar(a, b) == [[58, 64], [139, 154]]


def test_transponer_matriz():
    assert services.transponer([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]


def test_determinante_matrices():
    assert services.determinante([[5]]) == 5.0
    assert services.determinante([[4, 6], [3, 8]]) == 14.0
    assert services.determinante([[6, 1, 1], [4, -2, 5], [2, 8, 7]]) == -306.0


def test_dimensiones_incompatibles():
    with pytest.raises(ValueError):
        services.sumar([[1, 2]], [[1], [2]])
    with pytest.raises(ValueError):
        services.multiplicar([[1, 2]], [[1, 2]])
    with pytest.raises(ValueError):
        services.determinante([[1, 2, 3], [4, 5, 6]])
