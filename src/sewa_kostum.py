import requests

MAX_HARI_TERLAMBAT = 365
BATAS_HARI_TANPA_PENALTI = 3
PENALTI_TETAP = 25000
MIN_KODE_LEN = 3
MAX_KODE_LEN = 20
URL_STOK = "https://api.inventaris-malang.id/stok/"


def hitung_denda_keterlambatan(hari_terlambat: int, tarif_harian: int) -> int:
    """Menghitung denda keterlambatan pengembalian kostum."""
    for nilai in (hari_terlambat, tarif_harian):
        if isinstance(nilai, bool) or not isinstance(nilai, int):
            raise TypeError("Input harus berupa bilangan bulat (int).")
        if nilai < 0:
            raise ValueError("Input tidak boleh negatif.")
    if hari_terlambat > MAX_HARI_TERLAMBAT:
        raise ValueError("Hari terlambat maksimal 365 hari.")

    denda = hari_terlambat * tarif_harian
    if hari_terlambat > BATAS_HARI_TANPA_PENALTI:
        denda += PENALTI_TETAP
    return denda


def cek_ketersediaan_gudang(kode_kostum: str) -> bool:
    if not isinstance(kode_kostum, str):
        raise TypeError("Kode kostum harus berupa teks (str).")
    if not MIN_KODE_LEN <= len(kode_kostum) <= MAX_KODE_LEN:
        raise ValueError("Panjang kode kostum harus 3 hingga 20 karakter.")
    if not kode_kostum.replace("-", "").isalnum():
        raise ValueError("Kode kostum hanya boleh huruf, angka, atau '-'.")

    try:
        respon = requests.get(f"{URL_STOK}{kode_kostum}", timeout=3)
        if respon.status_code != 200:
            return False
        return respon.json() == {"tersedia": True}
    except (requests.RequestException, ValueError):
        return False
