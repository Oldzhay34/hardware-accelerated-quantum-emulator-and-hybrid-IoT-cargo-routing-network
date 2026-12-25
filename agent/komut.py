"""QAOA komut arayüzü — FR-HW-10, NFR-ACC-5 (Jira QIR-307, QIR-310, QIR-312).

# PYTHON 3.6 UYUMU ZORUNLU — KARTTA da koşar (PYNQ 2.5 / Python 3.6.5).

Bir QAOA problemi küçük bir metin programıyla yazılır; ajan onu mevcut
çekirdeğin register word'lerine çevirir ve koşar. Yeni bitstream yoktur,
donanım değişmez.

    # yorum
    CLASS  maxcut          problem sınıfı (doğrulama kaydının anahtarı)
    QUBITS 4               2..16
    COST   h 0 -0.5        h[0]
    COST   J 0 1 0.25      J[0][1]; J[1][0] ile aynı terim
    LAYER  0.4 0.7         gamma beta (radyan), 1..3 kez
    EXPECT                 beklenen değeri iste

Açı taraması: EXPECT'ten sonra yeni LAYER'lar ve yeni bir EXPECT gelebilir.
Her EXPECT bir koşumdur; h, J ve bitstream yeniden hazırlanmaz.

    E(z) = sum h[i] z_i + sum_{i<j} J[i][j] z_i z_j,   z_i = +-1  (bit 0 -> +1)
    U = prod_r exp(-i beta_r sum X) exp(-i gamma_r E)    — Qiskit QAOAAnsatz ile aynı

⛔ Genel bir kuantum komut kümesi DEĞİLDİR: rastgele kapı dizisi koşulamaz.

İki kural:
  * Kodlama `encoder.HazirProblem`'indir, burada tekrarlanmaz. 16 kübitte
    word'ler `kosum_kodla`'nınkiyle bit bit aynıdır (testli).
  * Sınıfı Qiskit'e karşı doğrulanmamış bir programın sonucu RAPORLANMAZ
    (`DogrulanmamisSinif`). Kayıt: `dogrulanmis_siniflar.json`, yazan:
    `scripts/komut_dogrula.py`.

Kullanım:
    python -m agent.komut agent/ornekler/maxcut_halka4.qir --hedef kodla
    python -m agent.komut agent/ornekler/maxcut_halka4.qir --hedef csim
    sudo python3 -m agent.komut program.qir --hedef kart --bit qir_...bit
"""
import argparse
import io
import json
import math
import os
import struct
import subprocess
import sys
import tempfile

from agent import encoder as enc

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAYIT_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "dogrulanmis_siniflar.json")


class KomutHatasi(ValueError):
    """Program geçersiz. Mesaj satır numarası taşır."""


class DogrulanmamisSinif(RuntimeError):
    """NFR-ACC-5: sınıf Qiskit'e karşı doğrulanmadan sonuç raporlanmaz."""


# =========================================================================
# Program
# =========================================================================
class Program(object):
    __slots__ = ("sinif", "n", "h", "J", "takimlar")

    def __init__(self, sinif, n, h, J, takimlar):
        self.sinif = sinif
        self.n = n
        self.h = h                  # 16 eleman; k >= n sıfır
        self.J = J                  # 16x16, yalnız a < b dolu
        self.takimlar = takimlar    # [(gammalar, betalar), ...]; EXPECT başına bir


def _sayi(metin, no):
    try:
        x = float(metin)
    except ValueError:
        raise KomutHatasi("satir {}: sayi degil: {!r}".format(no, metin))
    if not math.isfinite(x):
        raise KomutHatasi("satir {}: sonlu olmayan deger: {!r}".format(no, metin))
    return x


def _tam(metin, no):
    # str.isdigit() '²' gibi karakterlere de True der; ASCII kontrolu gerekli.
    if not metin or any(c not in "0123456789" for c in metin):
        raise KomutHatasi("satir {}: tam sayi degil: {!r}".format(no, metin))
    return int(metin)


def _arguman(par, adet, bicim, no):
    if len(par) != adet:
        raise KomutHatasi("satir {}: beklenen bicim: {}".format(no, bicim))


def oku(metin):
    """Metni `Program`'a çevirir. Sessiz varsayım yok: eksik/fazla her şey hata."""
    sinif = n = None
    h = [0.0] * enc.N_QUBITS
    J = [[0.0] * enc.N_QUBITS for _ in range(enc.N_QUBITS)]
    gammalar, betalar, takimlar, gorulen = [], [], [], set()

    for no, ham in enumerate(metin.splitlines(), 1):
        par = ham.split("#", 1)[0].split()
        if not par:
            continue
        ad = par[0]
        if takimlar and ad in ("CLASS", "QUBITS", "COST"):
            raise KomutHatasi("satir {}: {} ilk EXPECT'ten sonra gelemez".format(no, ad))

        if ad == "CLASS":
            _arguman(par, 2, "CLASS <ad>", no)
            if sinif is not None:
                raise KomutHatasi("satir {}: CLASS iki kez verildi".format(no))
            sinif = par[1]
        elif ad == "QUBITS":
            _arguman(par, 2, "QUBITS <n>", no)
            if n is not None:
                raise KomutHatasi("satir {}: QUBITS iki kez verildi".format(no))
            n = _tam(par[1], no)
            if not 2 <= n <= enc.N_QUBITS:
                raise KomutHatasi("satir {}: QUBITS {} aralik disi [2, {}]".format(
                    no, n, enc.N_QUBITS))
        elif ad == "COST":
            if n is None:
                raise KomutHatasi("satir {}: COST'tan once QUBITS gerekli".format(no))
            if len(par) == 4 and par[1] == "h":
                anahtar = (_tam(par[2], no),)
            elif len(par) == 5 and par[1] == "J":
                anahtar = tuple(sorted((_tam(par[2], no), _tam(par[3], no))))
                if anahtar[0] == anahtar[1]:
                    raise KomutHatasi("satir {}: J[{}][{}] yok (Z*Z = 1)".format(
                        no, *anahtar))
            else:
                raise KomutHatasi("satir {}: beklenen bicim: COST h <k> <deger> "
                                  "veya COST J <a> <b> <deger>".format(no))
            if anahtar[-1] >= n:
                raise KomutHatasi("satir {}: kubit {} yok (QUBITS {})".format(
                    no, anahtar[-1], n))
            if anahtar in gorulen:
                raise KomutHatasi("satir {}: ayni terim iki kez verildi: {}".format(
                    no, " ".join(par[1:-1])))
            gorulen.add(anahtar)
            deger = _sayi(par[-1], no)
            if len(anahtar) == 1:
                h[anahtar[0]] = deger
            else:
                J[anahtar[0]][anahtar[1]] = deger
        elif ad == "LAYER":
            _arguman(par, 3, "LAYER <gamma> <beta>", no)
            if len(gammalar) == enc.P_MAX:
                raise KomutHatasi("satir {}: en cok {} LAYER".format(no, enc.P_MAX))
            gammalar.append(_sayi(par[1], no))
            betalar.append(_sayi(par[2], no))
        elif ad == "EXPECT":
            _arguman(par, 1, "EXPECT", no)
            if not gammalar:
                raise KomutHatasi("satir {}: EXPECT'ten once LAYER eksik".format(no))
            takimlar.append((gammalar, betalar))
            gammalar, betalar = [], []
        else:
            raise KomutHatasi("satir {}: bilinmeyen komut: {!r}".format(no, ad))

    for eksik, komut in ((sinif is None, "CLASS"), (n is None, "QUBITS"),
                         (gammalar or not takimlar, "son EXPECT")):
        if eksik:
            raise KomutHatasi("{} eksik".format(komut))
    if not any(h) and not any(any(s) for s in J):
        raise KomutHatasi("butun COST katsayilari sifir: beklenen deger anlamsiz")
    if sinif == "maxcut" and any(h):
        raise KomutHatasi("CLASS maxcut'ta h terimi olamaz; CLASS ising kullanin")
    return Program(sinif, n, h, J, takimlar)


def yaz(sinif, n, h, J, takimlar):
    """`oku`'nun tersi. `repr` ile yazar: float'lar bit bit geri okunur."""
    s = ["CLASS {}".format(sinif), "QUBITS {}".format(n)]
    s += ["COST h {} {!r}".format(k, float(h[k])) for k in range(n) if h[k]]
    s += ["COST J {} {} {!r}".format(a, b, float(J[a][b]))
          for a in range(n) for b in range(a + 1, n) if J[a][b]]
    for gammalar, betalar in takimlar:
        s += ["LAYER {!r} {!r}".format(float(g), float(b))
              for g, b in zip(gammalar, betalar)] + ["EXPECT"]
    return "\n".join(s + [""])


def kodla(program):
    """Program -> EXPECT başına bir `KodlanmisKosum`."""
    hazir = enc.HazirProblem(program.n, program.h, program.J)
    return [hazir.kodla(g, b) for g, b in program.takimlar]


# =========================================================================
# Hedefler: `kos([KodlanmisKosum, ...]) -> [ham float, ...]`
# =========================================================================
class CsimHedefi(object):
    """GERÇEK çekirdek kodu (`qir_kernel`), g++ ile. Kart gerekmez.

    Windows'ta WSL üzerinden koşar (Smart App Control yeni .exe'yi engelliyor).
    """
    ad = "csim"

    def kos(self, kosumlar):
        dizin = os.path.join(KOK, "hls", "build")
        if not os.path.isdir(dizin):
            os.makedirs(dizin)
        fd, girdi = tempfile.mkstemp(suffix=".words", dir=dizin)
        os.close(fd)
        cikti = girdi + ".out"
        try:
            with open(girdi, "w") as f:
                f.write("{}\n".format(len(kosumlar)))
                for k in kosumlar:
                    w = (list(k.cost) + list(k.phases) + list(k.cos_beta)
                         + list(k.sin_beta) + [k.p])
                    f.write(" ".join(str(int(x)) for x in w) + "\n")
            on_ek = ["wsl", "-d", "Ubuntu", "-e"] if os.name == "nt" else []
            goreli = "hls/build/" + os.path.basename(girdi)
            r = subprocess.Popen(on_ek + ["bash", "hls/komut_csim.sh", goreli,
                                          goreli + ".out"], cwd=KOK,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            gunluk = r.communicate()[0].decode("utf-8", "replace")
            if r.returncode != 0:
                raise RuntimeError("C-sim basarisiz ({}):\n{}".format(
                    r.returncode, gunluk[-2000:]))
            with open(cikti) as f:
                bitler = [int(s) for s in f.read().split()]
        finally:
            for yol in (girdi, cikti):
                if os.path.exists(yol):
                    os.remove(yol)
        if len(bitler) != len(kosumlar):
            raise RuntimeError("C-sim {} sonuc verdi, beklenen {}".format(
                len(bitler), len(kosumlar)))
        return [struct.unpack("<f", struct.pack("<I", b))[0] for b in bitler]


class KartHedefi(object):
    """`board.Kart` üzerinden gerçek çekirdek. ⛔ `sudo` gerekir."""
    ad = "kart"

    def __init__(self, kart):
        self.kart = kart

    def kos(self, kosumlar):
        degerler = []
        for k in kosumlar:
            r = self.kart.kosum(k)
            if not r.gecerli:
                raise RuntimeError("kart kosumu gecersiz: {}".format(r.hata))
            degerler.append(r.beklenen_deger_ham)
        return degerler


# =========================================================================
# Çalıştırma
# =========================================================================
def dogrulanmis_siniflar(yol=KAYIT_YOLU):
    if not os.path.isfile(yol):
        return {}
    with io.open(yol, encoding="utf-8") as f:
        return json.load(f)["siniflar"]


def calistir(program, hedef, kayit=None, dogrulama_kosusu=False):
    """Programı koşar: EXPECT başına bir çekirdek çağrısı.

    Sınıf kayıtlı değilse çekirdek HİÇ çağrılmaz. `dogrulama_kosusu=True` yalnız
    doğrulamanın kendisi içindir; sonuç `raporlanabilir: False` taşır.
    """
    kayit = dogrulanmis_siniflar() if kayit is None else kayit
    dogrulanmis = program.sinif in kayit
    if not dogrulanmis and not dogrulama_kosusu:
        raise DogrulanmamisSinif(
            "'{}' sinifi Qiskit'e karsi dogrulanmadi; sonuc raporlanmaz "
            "(NFR-ACC-5). Dogrulanmis siniflar: {}. Yeni sinif icin: "
            "scripts/komut_dogrula.py".format(
                program.sinif, ", ".join(sorted(kayit)) or "yok"))
    kodlu = kodla(program)
    sonuclar = [
        {"p": k.p, "gamma": k.gammalar, "beta": k.betalar,
         "beklenen_deger": k.ham_bekleneni_coz(ham),
         "beklenen_deger_ham": ham,
         "bits": "0x{:08X}".format(struct.unpack("<I", struct.pack("<f", ham))[0]),
         "olcek": k.olcek, "doyma_uyarilari": k.doyma_uyarilari}
        for k, ham in zip(kodlu, hedef.kos(kodlu))]
    return {"sinif": program.sinif, "n_qubits": program.n, "hedef": hedef.ad,
            "sonuclar": sonuclar, "raporlanabilir": dogrulanmis,
            "dogrulama_kaydi": kayit[program.sinif]["kayit"] if dogrulanmis else None}


def main(argv=None):
    ap = argparse.ArgumentParser(description="QAOA komut arayuzu (FR-HW-10)")
    ap.add_argument("program", help=".qir metin dosyasi")
    ap.add_argument("--hedef", choices=("kodla", "csim", "kart"), default="csim")
    ap.add_argument("--bit", help="--hedef kart icin bitstream")
    ap.add_argument("--dogrulama", action="store_true",
                    help="dogrulanmamis sinifi yalniz dogrulama amaciyla kos")
    a = ap.parse_args(argv)
    try:
        with io.open(a.program, encoding="utf-8") as f:
            program = oku(f.read())
        if a.hedef == "kodla":
            sonuc = {"sinif": program.sinif, "kosumlar": [
                {"p": k.p, "olcek": k.olcek, "yazma_sayisi": k.yazma_sayisi,
                 "cost": k.cost, "phases": [int(w) for w in k.phases],
                 "cos_beta": k.cos_beta, "sin_beta": k.sin_beta}
                for k in kodla(program)]}
        else:
            if a.hedef == "kart":
                if not a.bit:
                    ap.error("--hedef kart icin --bit gerekli")
                # Bitstream yuklenmeden once: dogrulanmamis sinif karta gitmez.
                if program.sinif not in dogrulanmis_siniflar() and not a.dogrulama:
                    raise DogrulanmamisSinif("'{}' sinifi dogrulanmadi "
                                             "(NFR-ACC-5)".format(program.sinif))
                from agent import board
                hedef = KartHedefi(board.Kart(a.bit).yukle())
            else:
                hedef = CsimHedefi()
            sonuc = calistir(program, hedef, dogrulama_kosusu=a.dogrulama)
    except (KomutHatasi, enc.AralikDisi, DogrulanmamisSinif, RuntimeError,
            OSError) as e:
        sys.stderr.write("HATA: {}\n".format(e))
        return 3 if isinstance(e, DogrulanmamisSinif) else 2
    print(json.dumps(sonuc, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
