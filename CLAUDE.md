# qir-engine

Kuantum-esinli rota optimizasyonu için statevector emülasyon çekirdeğini PYNQ-Z2 üzerinde HLS ile
donanımda hızlandıran, Qiskit altın referansına karşı doğrulayan ve CPU'ya karşı gecikme/enerji
ekseninde gerçek ölçümle kıyaslayan bir bitirme projesi.

**Şu anki faz**: Faz 5 — kart ölçümleri bitti, **faz kapanışı resmî kıyas matrisini bekliyor** (T055/T069; önce priz/pil kontrol ölçümü). 16 kübitlik çekirdek PYNQ-Z2'de çalışıyor: 20/20 izdüşüm C modeliyle bit bit aynı (p=1, p=2). Kartta ölçülen: p=2 **36,578 ms** (ARM'a karşı 2,30×; dizüstü CPU 11,2×, GPU 36,7× daha hızlı), kart 5 V girişi boşta 1,45 W / yükte 1,79 W. Kaynak (tam bitstream): BRAM %67, LUT %43, DSP %15; 100 MHz tuttu. Bütün sayılar ve **kapsam sınırları**: [olculen-degerler](docs/olculen-degerler.md) (§7, §7.1). Parite bankalama (karıştırıcıda II=1) sentezlendi, bitstream'i var ama **karta yüklenmedi**, [ADR 0011](docs/decisions/0011-parite-bankalama.md) *Önerildi*. Faz 1 ve 2 kapandı. Vitis/Vivado 2025.2 **WSL'de** koşar ([runbook](docs/runbooks/vitis-hls-kurulum.md)). Sıradaki iş: [specs/003-zynq-ps-kartta-kosum/SIRADAKI.md](specs/003-zynq-ps-kartta-kosum/SIRADAKI.md).

## Tez çerçevesi — her belge buna hizalanır

> **Sabit noktalı bir QAOA statevector emülatörünü gömülü bir FPGA'da tasarladık,
> doğruladık ve karakterize ettik. Bu sınıf cihazın tutabildiği problem
> boyutlarında emülasyon, klasik kesin çözümle rekabet etmez — ne kadar
> etmediğini niceliksel olarak gösteriyoruz. Katkı, emülatörün tasarım uzayının
> karakterizasyonudur: ölçülmüş genişlik–doğruluk–alan eğrisi, bellek-portu
> bağlı II tabanı, ve kuantum devre emülasyonunu 5 W zarfında koşturmanın
> ölçülmüş gecikme/enerji bedeli.**

*(27 Eyl: "18-bit hassasiyet noktası" → "genişlik–doğruluk–alan eğrisi";
eski ifadenin dayanağı 6C'de düştü — [hatalar #10](docs/hatalar-ve-duzeltmeler.md),
[neden-fpga §2.2b](docs/neden-fpga.md).)*

**İsim**: *"Donanım hızlandırmalı"* ifadesi **ölçülmüş** bir dayanağa sahiptir —
ama yalnız doğru tabana karşı: çekirdeği **PS'ten PL'e** taşımak **2,30×**
hızlandırıyor — **iki taraf da kartta ölçüldü** (ARM Cortex-A9 84,13 ms →
FPGA **36,58 ms**, 27 Eyl, protokol v1.0,
[kart-gecikme p2](docs/measurements/kart-gecikme_20260927_201475a_n16_p2.json)).
⛔ Genel hızlanma ima edecek şekilde **tek başına kullanılmaz**: aynı çekirdek
bir dizüstü CPU'da FPGA'dan **11,2× hızlıdır**
([adil-cpu-tabani](docs/measurements/adil-cpu-tabani_20260921_c504294.json)),
GPU'da (RTX 4060 Laptop) **36,7×** — ama FPGA'nın gecikmesi belirlenimci (p99/medyan
1,0004 vs GPU 20; [olculen-degerler §6.1](docs/olculen-degerler.md), 30 Eyl).
Faz 2'nin *"başabaş"* sonucu zayıf bir tabandan (Qiskit Aer, 12× fazla kapı)
geliyordu ve **geçersizdir**. ⛔ **Enerji verimliliği de ima etmez** (8 Eki,
kartın 5 V girişi): PL yolu koşum başına **ek** enerjide ARM'dan %15 fazla
(E(P2)/E(F2) 0,87); yalnız boştaki güç dahil 1,54× az, ön kayıtlı değil
([olculen-degerler §6.4](docs/olculen-degerler.md)).

**Bu proje bir rota optimizasyonu ürünü DEĞİLDİR.** Kaba kuvvet çözücü aynı
makinede N=5'i **43,2 µs**'de kesin olarak çözüyor; QAOA yolu 3,69 s ve doğru
olma olasılığı 2,4e-05 (⚠️ ölçeklemesiz referans ayarının ürünü; γ normalize
edilince ~1e-3 — [hatalar #13](docs/hatalar-ve-duzeltmeler.md), 3 Eki) —
**~85.000× fark**, ölçüldü. Bu yapısaldır
(statevector `2^((N-1)²)`, çözüm uzayı `(N-1)!`) ve donanımla ilgisizdir.
TSP/QAOA burada **çözülecek problem değil, altın referansı olduğu için
doğrulanabilir bir iş yüküdür**.

⛔ *"Rota optimizasyonunu hızlandırıyoruz"* cümlesi hiçbir yerde kullanılmaz —
projenin temelini çürütür. Ayrıntı: [docs/neden-fpga.md §0.5](docs/neden-fpga.md).

## Anayasa — altı ilke (tam metin: [.specify/memory/constitution.md](.specify/memory/constitution.md))

1. **Onay kapısı**: karşılaştırma raporu + açık onay olmadan hiçbir teknoloji/mimari karar kodlanmaz.
2. **Ölçüm dürüstlüğü**: enerji/gecikme gerçek ölçüme dayanır; tahmini değer rapora yazılmaz.
3. **Donanım bütçesi önce**: statevector çip-içi bellekte kalmalı (BRAM/URAM), DDR'a taşamaz. Üst sınır 16 kübit.
4. **Altın referans**: her hızlandırıcı çıktısı Qiskit'e karşı doğrulanmadan "çalışıyor" sayılmaz.
5. **Donanımsız süreklilik**: kart yokken de C-sim/cosim/mock ile geliştirme sürer; donanım erişimi derleme koşulu değil.
6. **14 hafta kısıtı**: her öneri kalan takvime karşı değerlendirilir; kapsam M/H/İ etiketlenir.

## Kırmızı çizgiler

- Onaysız migration yok.
- Sır düz metin olarak repoya **asla** girmez. Tek kaynak: `secrets.enc.yaml` (SOPS+age ile şifreli, commit edilir). Düzenleme: `.\scripts\secrets.ps1 edit`. Ayrıntı: [docs/secrets-audit.md](docs/secrets-audit.md).
- Türkçe locale tuzağı: string büyütmede `ToUpper()` değil **`ToUpperInvariant()`** kullan (`i` → `İ` geçersiz tanımlayıcı üretir).
- Ölçüm rakamı (fidelity, II, BRAM %, gecikme, enerji) elle sabitlenmez — [docs/measurements/](docs/measurements/) altına damgalı (tarih+git hash+konfig) yazılır.
- Domain kodunda çerçeve anotasyonu yok (hexagonal — bkz. aşağı).

## Hexagonal paket iskeleti (servisler için — Faz 3.1'de kesinleşecek)

```
domain/          saf iş mantığı, dış bağımlılık YOK
application/      use-case'ler, domain'i çağırır
adapters/
  in/              HTTP/MQTT/CLI giriş noktaları — application'ı çağırır
  out/             DB/HTTP/queue çıkış adaptörleri — application'ın tanımladığı port'u uygular
```

**Bağımlılık yönü**: `adapters → application → domain`. Ok her zaman içe doğru; `domain` hiçbir şeyi import etmez.

## Depo haritası

| Dizin | İçerik | Detay |
|---|---|---|
| `specs/00X-.../` | spec.md, plan.md, tasks.md — her fazın kalıcı hafızası | |
| `services/`, `firmware/`, `hls/`, `agent/`, `web/` | uygulama kodu | [docs/repo-conventions.md](docs/repo-conventions.md) §2 |
| `fpga/` | Vivado blok tasarım, kısıtlar, elle yazılan RTL (Faz 5) | [fpga/README.md](fpga/README.md) |
| `infra/` | docker/k8s/railway | |
| `docs/` | risk kaydı, kararlar, tez, ölçümler | [docs/README.md](docs/README.md) |
| `artifacts/` | bitstream/overlay/model — **git'e girmez** | |

## Sık kullanılan komutlar

```bash
# Python (Qiskit altın referans, ölçüm analizi)
.venv\Scripts\activate

# C derleyici doğrulama (HLS C-sim öncesi)
gcc --version

# spec-kit şablon çözümleme
.specify\scripts\powershell\resolve-template.ps1 <template-name> -Json
```

```bash
# C-sim doğrulaması — Vitis ve kart GEREKMEZ (Prensip V)
wsl -d Ubuntu -e bash hls/build_and_run.sh

# Sentez / implementasyon / cosim (Vitis, WSL)
wsl -d Ubuntu -e bash hls/run.sh csynth
wsl -d Ubuntu -e bash hls/run.sh impl
QIR_N=8 wsl -d Ubuntu -e bash hls/run.sh cosim

# Fidelity regresyon kapısı (CI'ın koştuğu kontrol)
python scripts/ci_fidelity_gate.py "docs/measurements/csim-fidelity_*.json"
```

**Donanımsız CI** (`.github/workflows/csim-regression.yml`, kapsam **M**): her push'ta C-sim'i n=8/12/16 için koşar ve fidelity'yi [baseline-fidelity.json](docs/measurements/baseline-fidelity.json)'a karşı denetler. ⚠️ Testbench yalnızca **M eşiğinde** (0,99) başarısız olur; asıl regresyon kapısı `ci_fidelity_gate.py`'dir (tolerans 1e-7).

**Sistem mimarisi**: [docs/sistem-mimarisi.md](docs/sistem-mimarisi.md) — FPGA **merkezî
çözücüdür, araçta değildir**; Railway kayıt sistemi + kargo sayısı tablosu, hesap taşması değil.

**Kıyas turu günlüğü**: [docs/hizlandirici-kiyas-gunlugu.md](docs/hizlandirici-kiyas-gunlugu.md) — nereye nasıl vardığımız ve yolda düşen 10 varsayım

**Mimari gerekçe (derin)**: [docs/mimari-gerekce.md](docs/mimari-gerekce.md)

**Savunma**: [docs/neden-fpga.md](docs/neden-fpga.md) — *"GPU varken neden FPGA?"*
sorusunun cevabı; hangi argümanların kullanılacağı ve **hangilerinin kullanılmayacağı**.

**Tez/makale yazarken tek referans**: [docs/olculen-degerler.md](docs/olculen-degerler.md) — bütün ölçülen değerler, deney koşulları, ne iddia edilebilir/edilemez, ve yanlışlanan hipotezler.

## Kalıcı hafıza dosyaları

- [docs/decisions/](docs/decisions/) — kesinleşmiş kararlar, ADR biçiminde. Şablon: `ADR-TEMPLATE.md`.
- [docs/decisions/dead-ends.md](docs/decisions/dead-ends.md) — denenip elenen yollar. Boş kalıyorsa yanlış kullanılıyordur.
- [docs/hatalar-ve-duzeltmeler.md](docs/hatalar-ve-duzeltmeler.md) — yanlış sonuç üreten hatalar ve düzeltmeleri (**bitirme raporu için**). Hata **bulunduğu gün** eklenir.
- Her `specs/<faz>/tasks.md` bir **SIRADAKİ** bloğuyla başlar — standart: [docs/siradaki-standardi.md](docs/siradaki-standardi.md).
- Faz bitince: [docs/faz-sonu-kontrol.md](docs/faz-sonu-kontrol.md) — kararlar ADR'ye yazıldı mı, SIRADAKİ güncellendi mi.

Bu dosya bir arşiv değil, hatırlatmadır. Ayrıntı `docs/` altına gider; burası 100 satırı geçmez.

