"""`agent/komut.py` testleri — **kart gerekmez** (Anayasa Prensip V).

Sayısal doğruluk (Qiskit'e karşı) burada değil, `scripts/komut_dogrula.py`'de.
"""
import io
import json
import os
import random

import pytest

from agent import board, encoder as enc, komut
from agent.run_board import _param_bul

REFERANS = os.path.join(komut.KOK, "docs", "measurements",
                        "reference_20260915_c6ad872_p2_n5.json")
ORNEK = os.path.join(komut.KOK, "agent", "ornekler", "maxcut_halka4.qir")
GECERLI = "CLASS ising\nQUBITS 3\nCOST h 0 1.5\nCOST J 0 2 -2\nLAYER 0.1 0.2\nEXPECT\n"


class SahteMMIO(object):
    """Register penceresi. ap_start yazılınca çekirdek hemen biter."""

    def __init__(self, deger_bits=0x3F000000):
        self.reg = {board.ADDR_AP_CTRL: board.BIT_AP_IDLE}
        self.deger_bits = deger_bits

    def read(self, ofset):
        return self.reg.get(ofset, 0)

    def write(self, ofset, deger):
        self.reg[ofset] = deger
        if ofset == board.ADDR_AP_CTRL and deger & board.BIT_AP_START:
            self.reg[ofset] = board.BIT_AP_DONE | board.BIT_AP_IDLE
            self.reg[board.ADDR_BEKLENEN_DEGER] = self.deger_bits


def sahte_kart():
    k = board.Kart("yok.bit")
    k.mmio = SahteMMIO()
    return k


class SayanHedef(object):
    ad = "sahte"

    def __init__(self):
        self.cagri = 0

    def kos(self, kosumlar):
        self.cagri += 1
        return [0.5 for _ in kosumlar]


# ---------------------------------------------------------------- NFR-ACC-5
def test_gecelik_plan_yoluyla_ayni_register_icerigi():
    """Metinden geçen problem, kartta gecelik planla AYNI register'ları yazar."""
    with io.open(REFERANS, encoding="utf-8") as f:
        ref = json.load(f)
    p = ref["p"]
    g = [_param_bul(ref["params"], u"γ", r) for r in range(p)]
    b = [_param_bul(ref["params"], u"β", r) for r in range(p)]

    gecelik, arayuz = sahte_kart(), sahte_kart()
    gecelik.kosum(enc.kosum_kodla(ref["ising_h"], ref["ising_J"], g, b, p))
    program = komut.oku(komut.yaz("tsp", 16, ref["ising_h"], ref["ising_J"], [(g, b)]))
    komut.KartHedefi(arayuz).kos(komut.kodla(program))

    assert len(gecelik.mmio.reg) > board.TOPLAM_YAZMA
    assert arayuz.mmio.reg == gecelik.mmio.reg


def test_dogrulanmamis_sinifta_cekirdek_hic_cagrilmaz():
    hedef = SayanHedef()
    with pytest.raises(komut.DogrulanmamisSinif):
        komut.calistir(komut.oku(GECERLI), hedef, kayit={})
    assert hedef.cagri == 0


def test_dogrulama_kosusu_raporlanabilir_sayilmaz():
    r = komut.calistir(komut.oku(GECERLI), SayanHedef(), kayit={},
                       dogrulama_kosusu=True)
    assert r["raporlanabilir"] is False and r["dogrulama_kaydi"] is None


def test_dogrulanmis_sinif_ve_ham_birim():
    hedef = SayanHedef()
    r = komut.calistir(komut.oku(GECERLI), hedef, kayit={"ising": {"kayit": "x.json"}})
    assert hedef.cagri == 1
    assert r["raporlanabilir"] and r["dogrulama_kaydi"] == "x.json"
    s, = r["sonuclar"]
    # n=3 -> 5 kopya; <H> toplamdir, olcek kopya sayisina bolunur
    assert s["beklenen_deger"] == 0.5 * s["olcek"] == 0.5 * (1.001 * 2 / 5)


def test_aci_taramasi_expect_basina_bir_kosum():
    pr = komut.oku(GECERLI + "LAYER 1 2\nLAYER 3 4\nEXPECT\n")
    assert pr.takimlar == [([0.1], [0.2]), ([1.0, 3.0], [2.0, 4.0])]
    k1, k2 = komut.kodla(pr)
    assert (k1.p, k2.p) == (1, 2) and k1.cost == k2.cost


def test_kayitli_siniflarin_olcum_dosyasi_var_ve_gecmis():
    """Elle eklenmiş ya da dosyası silinmiş bir sınıf doğrulanmış sayılmasın."""
    kayit = komut.dogrulanmis_siniflar()
    assert kayit, "hicbir sinif kayitli degil"
    for sinif, k in kayit.items():
        yol = os.path.join(komut.KOK, "docs", "measurements", k["kayit"])
        with io.open(yol, encoding="utf-8") as f:
            assert json.load(f)["ozet"][sinif]["gecti"] is True


# ---------------------------------------------------------------- ayrıştırıcı
def test_yaz_oku_bit_bit_geri_doner():
    rng = random.Random(7)
    n = 16
    h = [rng.gauss(0, 1e4) for _ in range(n)]
    J = [[rng.gauss(0, 1e-3) if a < b else 0.0 for b in range(n)] for a in range(n)]
    g, b = [rng.random() for _ in range(3)], [-rng.random() for _ in range(3)]
    pr = komut.oku(komut.yaz("ising", n, h, J, [(g, b), (b, g)]))
    assert (pr.h, pr.J, pr.takimlar) == (h, J, [(g, b), (b, g)])


def test_ters_yazilan_J_ayni_terim():
    ters = GECERLI.replace("J 0 2", "J 2 0")
    assert komut.oku(ters).J == komut.oku(GECERLI).J


def test_ornek_program_gecerli():
    with io.open(ORNEK, encoding="utf-8") as f:
        pr = komut.oku(f.read())
    assert (pr.sinif, pr.n) == ("maxcut", 4)
    assert all(k.yazma_sayisi == board.TOPLAM_YAZMA for k in komut.kodla(pr))


@pytest.mark.parametrize("eski,yeni,mesaj", [
    ("CLASS ising\n", "", "CLASS eksik"),
    ("QUBITS 3\n", "", "once QUBITS"),
    ("LAYER 0.1 0.2\n", "", "LAYER eksik"),
    ("EXPECT\n", "", "EXPECT eksik"),
    ("EXPECT\n", "EXPECT\nEXPECT\n", "LAYER eksik"),
    ("EXPECT\n", "EXPECT\nCOST h 1 1\nLAYER 1 1\nEXPECT\n", "sonra gelemez"),
    ("EXPECT\n", "EXPECT\nLAYER 1 1\n", "son EXPECT eksik"),
    ("QUBITS 3", "QUBITS 17", "aralik disi"),
    ("QUBITS 3", "QUBITS 1", "aralik disi"),
    ("QUBITS 3", "QUBITS -3", "tam sayi degil"),
    ("QUBITS 3", "QUBITS 3\nQUBITS 4", "iki kez"),
    ("h 0 1.5", "h 3 1.5", "kubit 3 yok"),
    ("h 0 1.5", "h 0 nan", "sonlu olmayan"),
    ("h 0 1.5", "h 0 1,5", "sayi degil"),
    ("h 0 1.5", "h 0", "beklenen bicim"),
    ("J 0 2 -2", "J 2 2 -2", "J[2][2] yok"),
    ("J 0 2 -2", "J 0 2 -2\nCOST J 2 0 1", "iki kez"),
    ("LAYER 0.1 0.2", "LAYER 0.1", "beklenen bicim"),
    ("LAYER 0.1 0.2\n", "LAYER 1 1\n" * 4, "en cok 3"),
    ("LAYER 0.1 0.2", "RX 0 0.3", "bilinmeyen komut"),
    ("COST h 0 1.5\nCOST J 0 2 -2\n", "COST h 0 0\n", "sifir"),
    ("CLASS ising", "CLASS maxcut", "h terimi olamaz"),
])
def test_hatali_program_reddedilir(eski, yeni, mesaj):
    assert GECERLI.count(eski) == 1
    with pytest.raises(komut.KomutHatasi) as e:
        komut.oku(GECERLI.replace(eski, yeni))
    assert mesaj in str(e.value)
