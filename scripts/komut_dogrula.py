"""Komut arayüzünün sınıf doğrulaması — NFR-ACC-5 (Jira QIR-312).

Her problem sınıfı için aynı h, J ve açılar iki yoldan geçer:

    program metni -> agent.komut -> register word'leri -> GERÇEK çekirdek (C-sim)
    h, J, açılar  -> Qiskit QAOAAnsatz + Statevector  -> beklenen değer

KABUL ÖLÇÜTÜ — ilk koşumdan ÖNCE yazıldı (25 Ara 2026), sonuca göre değişmez:
  1. Doğruluk: her programda |E_csim - E_qiskit| <= 0,01 * (sum|h| + sum|J|).
     Dayanak: |Delta<H>| <= 2 ||H|| sqrt(1-F); ölçülmüş en kötü F = 0,99998
     (olculen-degerler §2, n=16 p=2) ile bu sınır ||H||'nin ~%0,94'üdür.
  2. Ayırt etme gücü: sınıf içinde E_qiskit/(sum|h|+sum|J|) değerlerinin
     standart sapması, en büyük bağıl hatanın en az 10 katı. Aksi hâlde "uyum"
     her programın sıfıra yakın olmasından da gelebilirdi.
Bir sınıf ancak ikisini de geçerse `agent/dogrulanmis_siniflar.json`'a girer.

KAPSAM: C-sim. Kartta komut arayüzü koşusu bu kaydın parçası DEĞİLDİR.

    .venv\\Scripts\\python.exe scripts\\komut_dogrula.py          # yalnız göster
    .venv\\Scripts\\python.exe scripts\\komut_dogrula.py --yaz    # kaydı yaz
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import qiskit
from qiskit.circuit.library import QAOAAnsatz
from qiskit.quantum_info import SparsePauliOp, Statevector

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

from agent import komut  # noqa: E402
from services.common import stamp  # noqa: E402

TOHUM = 42
TOL = 0.01
GUC = 10.0
ACI_ADEDI = 4                      # problem x p basina rastgele aci takimi
# esit_n16'da olasılığı en yüksek enerjili duruma toplayan açılar (optimizasyonla
# bulundu): çekirdeğin toplam sınırı yalnız böyle sınanır.
DOYMA_ACILARI = ([-0.7862, -0.877, 0.8779], [-0.1057, 0.002, 0.8905])
REFERANS = KOK / "docs/measurements/reference_20260915_c6ad872_p2_n5.json"


def problemler(rng):
    """(sinif, ad, n, h, J). Boyutlar tek sayı ve n < 16 durumunu da kapsar."""
    def bos():
        return np.zeros(16), np.zeros((16, 16))

    for n in (3, 5, 9, 16):
        h, J = bos()
        kenar = [(a, a + 1) for a in range(n - 1)] + [(0, n - 1)]
        aday = [(a, b) for a in range(n) for b in range(a + 1, n) if (a, b) not in kenar]
        for i in rng.choice(len(aday), size=min(n // 2, len(aday)), replace=False):
            kenar.append(aday[i])
        for a, b in kenar:
            J[a, b] = rng.uniform(0.5, 1.5) / 2
        yield "maxcut", f"agirlikli_n{n}", n, h, J

    for n in (2, 5, 9, 16):
        h, J = bos()
        h[:n] = rng.normal(size=n)
        for a in range(n):
            for b in range(a + 1, n):
                J[a, b] = rng.normal() / np.sqrt(n)
        yield "ising", f"rastgele_n{n}", n, h, J

    # 136 katsayının hepsi eşit: ölçekli toplam çekirdeğin 128 sınırına dayanır.
    h, J = bos()
    h[:] = 1.0
    J[np.triu_indices(16, 1)] = 1.0
    yield "ising", "esit_n16", 16, h, J

    ref = json.loads(REFERANS.read_text(encoding="utf-8"))
    yield "tsp", REFERANS.stem, 16, np.array(ref["ising_h"]), np.array(ref["ising_J"])


def qiskit_beklenen(n, h, J, gammalar, betalar) -> float:
    terim = []
    for i in range(n):
        for j in range(i, n):
            c = h[i] if i == j else J[i, j]
            if c:
                s = ["I"] * n
                s[i] = s[j] = "Z"
                terim.append(("".join(reversed(s)), c))
    H = SparsePauliOp.from_list(terim)
    p = len(gammalar)
    dv = QAOAAnsatz(cost_operator=H, reps=p).decompose(reps=3)
    deger = {}
    for pr in dv.parameters:               # sıraya değil ADA bakılır
        r = int(pr.name[pr.name.index("[") + 1:-1])
        deger[pr] = gammalar[r] if pr.name.startswith("γ") else betalar[r]
    if len(deger) != 2 * p:
        raise RuntimeError(f"beklenmeyen parametreler: {dv.parameters}")
    sv = Statevector.from_instruction(dv.assign_parameters(deger))
    return float(np.real(sv.expectation_value(H)))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--yaz", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    rng = np.random.default_rng(TOHUM)

    is_listesi, kodlu = [], []
    for sinif, ad, n, h, J in problemler(rng):
        enb = max(np.abs(h).max(), np.abs(J).max())
        takimlar = [([float(x) for x in rng.uniform(0.1, 1.2, p) / enb],
                     [float(x) for x in rng.uniform(-0.7, 0.7, p)])
                    for p in (1, 2, 3) for _ in range(ACI_ADEDI)]
        if ad == "esit_n16":
            takimlar.append(DOYMA_ACILARI)
        # Metinden geçer: ayrıştırıcı da doğrulamanın içinde.
        program = komut.oku(komut.yaz(sinif, n, h, J, takimlar))
        kodlu += komut.kodla(program)
        is_listesi += [(sinif, ad, n, len(g), g, b, h, J) for g, b in takimlar]

    ham = komut.CsimHedefi().kos(kodlu)
    kayitlar = []
    for (sinif, ad, n, p, g, b, h, J), k, v in zip(is_listesi, kodlu, ham):
        norm = float(np.abs(h).sum() + np.abs(J).sum())
        e_q = qiskit_beklenen(n, h, J, g, b)
        e_c = k.ham_bekleneni_coz(v)
        kayitlar.append({"sinif": sinif, "problem": ad, "n": n, "p": p,
                         "gamma": g, "beta": b, "E_qiskit": e_q, "E_csim": e_c,
                         "katsayi_toplami": norm, "bagil_hata": abs(e_c - e_q) / norm})

    ozet = {}
    for sinif in dict.fromkeys(x["sinif"] for x in kayitlar):
        s = [x for x in kayitlar if x["sinif"] == sinif]
        enb = max(x["bagil_hata"] for x in s)
        yayilim = float(np.std([x["E_qiskit"] / x["katsayi_toplami"] for x in s]))
        ozet[sinif] = {
            "program": len(s), "n": sorted({x["n"] for x in s}),
            "p": sorted({x["p"] for x in s}), "en_buyuk_bagil_hata": enb,
            "yayilim": yayilim, "guc": yayilim / enb if enb else float("inf"),
            "gecti": bool(enb <= TOL and yayilim >= GUC * enb)}
        o = ozet[sinif]
        print(f"{sinif:8s} {o['program']:3d} program  en buyuk bagil hata "
              f"{enb:.2e} (sinir {TOL})  yayilim/hata {o['guc']:.0f} "
              f"(en az {GUC:.0f})  {'GECTI' if o['gecti'] else 'KALDI'}")
    print(f"sure {time.time() - t0:.1f} s")

    if a.yaz:
        damga = stamp.stamp(tohum=TOHUM, tolerans=TOL, guc=GUC, aci=ACI_ADEDI,
                            qiskit=qiskit.__version__, hedef="csim n=16 Q1.17")
        yol = stamp.measurements_dir() / (stamp.stamped_name("komut-dogrulama") + ".json")
        yol.write_text(json.dumps({**damga, "ne": "Komut arayuzu sinif dogrulamasi "
                                   "(NFR-ACC-5): C-sim <-> Qiskit, kart DEGIL",
                                   "ozet": ozet, "programlar": kayitlar},
                                  indent=1, ensure_ascii=False) + "\n",
                       encoding="utf-8", newline="\n")
        kayit = {"aciklama": "scripts/komut_dogrula.py yazar; elle duzenlenmez.",
                 "siniflar": {s: {"kayit": yol.name, "kapsam": "csim"}
                              for s, o in ozet.items() if o["gecti"]}}
        Path(komut.KAYIT_YOLU).write_text(json.dumps(kayit, indent=1) + "\n",
                                          encoding="utf-8", newline="\n")
        print("yazildi:", yol.relative_to(KOK))
    return 0 if all(o["gecti"] for o in ozet.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
