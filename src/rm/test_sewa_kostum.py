"""Unit test suite untuk modul sewa_kostum."""

from unittest.mock import patch

import pytest
import requests

from src.sewa_kostum import cek_ketersediaan_gudang, hitung_denda_keterlambatan


@pytest.mark.parametrize(
    "hari, ekspektasi",
    [(0, 0), (1, 10000), (3, 30000), (4, 65000), (365, 3675000)],
)
def test_hitung_denda_valid(hari, ekspektasi):
    assert hitung_denda_keterlambatan(hari, 10000) == ekspektasi


@pytest.mark.parametrize(
    "hari, tarif, jenis_error",
    [
        (-1, 10000, ValueError),
        (366, 10000, ValueError),
        (1, -10000, ValueError),
        (True, 10000, TypeError),
        ("2", 10000, TypeError),
        (2.5, 10000, TypeError),
        (1, False, TypeError),
        (1, None, TypeError),
    ],
)
def test_hitung_denda_tidak_valid(hari, tarif, jenis_error):
    with pytest.raises(jenis_error):
        hitung_denda_keterlambatan(hari, tarif)


@pytest.mark.parametrize(
    "kode, jenis_error",
    [
        (123, TypeError),
        (None, TypeError),
        ("", ValueError),
        ("AB", ValueError),
        ("A" * 21, ValueError),
        ("---", ValueError),
        ("../../admin", ValueError),
        ("KST 01", ValueError),
    ],
)
@patch("src.sewa_kostum.requests.get")
def test_kode_tidak_valid(mock_get, kode, jenis_error):
    with pytest.raises(jenis_error):
        cek_ketersediaan_gudang(kode)
    mock_get.assert_not_called()


@pytest.mark.parametrize(
    "status, data, ekspektasi",
    [
        (200, {"tersedia": True}, True),
        (200, {"tersedia": False}, False),
        (200, {}, False),
        (404, {"tersedia": True}, False),
    ],
)
@patch("src.sewa_kostum.requests.get")
def test_respon_api(mock_get, status, data, ekspektasi):
    mock_get.return_value.status_code = status
    mock_get.return_value.json.return_value = data

    assert cek_ketersediaan_gudang("KST-001") is ekspektasi
    mock_get.assert_called_once_with(
        "https://api.inventaris-malang.id/stok/KST-001", timeout=3
    )


@patch("src.sewa_kostum.requests.get")
def test_gangguan_jaringan(mock_get):
    mock_get.side_effect = requests.Timeout("Koneksi habis waktu")
    assert cek_ketersediaan_gudang("KST-001") is False


@patch("src.sewa_kostum.requests.get")
def test_json_rusak(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.side_effect = ValueError("JSON rusak")
    assert cek_ketersediaan_gudang("KST-001") is False
