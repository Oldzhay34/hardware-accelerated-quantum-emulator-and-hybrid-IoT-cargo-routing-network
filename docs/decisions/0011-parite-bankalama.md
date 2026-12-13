# ADR 0011 — Statevector parite bankalama: karıştırıcıda II=2 → II=1 denemesi

**Tarih**: 2026-12-13 · **Faz**: 5 · **Durum**: Önerildi — kod yazıldı; C-sim, csynth (II=1),
cosim n=8, impl (WNS +0,878 ns) ve bitstream (WNS +0,773 ns) geçti; kart ölçümü **bekleniyor** (kullanıcı
onayı 2026-12-13, Anayasa Prensip I)

> ⛔ Bu belgedeki [H] etiketli her sayı aritmetiktir, **ölçüm değildir**
> (Prensip II). Sentez/impl/kart sayıları geldiğinde "Sonuç" bölümüne
> `docs/measurements/` altındaki damgalı dosyaya bağlanarak yazılır.

## Bağlam

- Durum vektörü yerinde güncelleniyor; RX tek paylaşılan birimle, kübit indeksi
  `k` çalışma anında seçiliyor (`apply_rx_dyn`). Kübit başına şablon sürüm
  45.114 LUT tuttuğu için reddedilmişti — **bu karar değişmiyor**.
- Her çift için 2 okuma + 2 yazma; tek dizinin 2 portu → **II=2**
  (ADR 0009, `RAM_T2P`). `mixer_loop` p=2'de 2.097.440 / 3.728.217 çevrim
  (%56) [Ö, faz2-sentez].
- `cyclic` 2/4/8 bankada II değişmedi (ADR 0009): HLS, `k` çalışma anında
  olduğu için iki erişimin farklı bankaya düştüğünü **kanıtlayamıyor**.
- Ping-pong sığmıyor: 2 × 144 = 288 > 280 BRAM_18K [Ö/H,
  kart-secimi §3].
- ADR 0008 XOR bankalamayı **"yeniden değerlendirilmeyecek"** diye kapatmıştı;
  gerekçesi ping-pong'un bedava olduğuydu. Ping-pong'un sığmadığı sonradan
  görüldü ([hatalar #10](../hatalar-ve-duzeltmeler.md),
  [kart-secimi §5](../kart-secimi-ve-donanim-sinirlari.md)) — o gerekçe düştü.

## Seçenekler

1. **Bugünkü tasarım** — `cyclic factor=2` + `RAM_T2P`, II=2 (ölçülmüş).
2. **Parite bankalama** — banka = popcount(i) mod 2, adres = i >> 1; dizi elle
   iki diziye bölünür (`sv0`, `sv1`, her biri N_AMP/2).
3. **Ping-pong** — II=1 ama sığmıyor (elenmiş, ADR 0008/0009).

## Karar

**Seçenek 2 denenir.** Varsayılan **eski yoldur** (`QIR_SV_BANKING=0`);
deney açıkça açılır: g++'ta `-DQIR_SV_BANKING=1`, Vitis akışında ve
`hls/build_and_run.sh`'ta `QIR_BANKING=1`. Böylece donanım akışı, genişlik
taraması ve CI kartta ölçülen tasarımı test etmeye devam eder. Bu ADR kabul
edilirse varsayılan `qir_types.hpp` ve `hls/tcl/common.tcl`'de birlikte 1 yapılır. Kabul ancak csynth + impl + kart ölçümünden
sonra verilir; durum o zamana kadar "Önerildi"dir.

ADR 0008'in "XOR banka eşlemesi yeniden değerlendirilmeyecek" maddesi bu ADR
ile **değiştirilir** (yalnız o madde; A1/B4/C1 kararının geri kalanı geçerli).
ADR 0009'un "banka sayısını artırmak yeniden açılmayacak" maddesine
dokunulmaz: banka sayısı artmıyor (2 → 2), yalnız eşleme değişiyor.

## Gerekçe

- i ile i XOR 2^k tam bir bitte farklı → pariteleri **her k için** farklı →
  çiftin iki üyesi daima ayrı bankada.
- Eşleme birebir: i ve i^1 aynı `i>>1` adresini paylaşır ve pariteleri farklıdır,
  yani her banka içinde her adres tam bir kez kullanılır.
- **Cyclic'ten asıl fark:** kod, her bankaya yineleme başına **yapısal olarak**
  1 okuma + 1 yazma yapacak şekilde yazılır (adres önce seçilir, okunan veri
  sonra yer değiştirir). HLS'in bankaların ayrık olduğunu kanıtlaması
  gerekmez; port sınırı yapıdan görünür.
- parity(i0) = parity(j) (i0, j'ye 0 biti sokularak elde edilir) → banka seçimi
  `k`'ye bağlı değişken kaydırmanın dışında hesaplanır.
- Köşegen döngü sıralı; genlik i'ye oku+yaz aynı bankaya, 2 port yeter.

## Beklenen etki [H] — ölçülmedi

| | Bugün [Ö] | Beklenen [H] |
|---|---:|---|
| `rx_dyn_pair_loop` II | 2 | 1 |
| p=2 gecikme | 3.728.217 çevrim | ~2.679.641 (16 × 2 × 32.768 kazanç) → ~26,8 ms @100 MHz, **üst sınır 1,39×** |
| kart gecikmesi | 36,58 ms [Ö] | ~26,3 ms = 36,58 / 1,39 |
| BRAM_18K (toplam) | 187 | ~187 (toplam bit aynı; durum vektörü ≤144) |
| LUT | 22.535 (impl) | birkaç yüz artış (parite, adres/veri muxları) |
| DSP | 33 (impl) | artabilir: II=2'de RX'in 8 çarpıcısı iki çevrime paylaşılabiliyordu |

İki gecikme rakamının tabanı farklıdır: **~26,8 ms** sentez çevrim sayısından
100 MHz'de hesaplanır; **~26,3 ms** kartta ölçülen 36,58 ms'nin aynı 1,39 oranına
bölünmesidir. İkisi de [H]; karşılaştırma kart ölçümüyle yapılır.

## Riskler

- **Zamanlama**: adres yolu j → değişken kaydırma (k) → a0/a1 → mux → BRAM
  adresi. Bugünkü post-route marj +0,878 ns.
- **HLS bağımlılık varsayabilir**: adresler veriye bağlı. Her iki dizide
  `DEPENDENCE inter false` var; doğru, çünkü bir RX çağrısında her çift tam bir
  kez ziyaret edilir ve (banka, adres) eşlemesi birebirdir.
- **Köşegen döngü** iki dizide koşullu erişim yapar; II=1 tutmazsa yineleme
  başına iki genlik işlemek bir seçenektir ama aritmetiği kopyalar → **ayrı onay**.

## Doğrulama (yapıldı)

- C-sim (g++ + `ap_fixed_mock`, `-O2`), n=16 p=2 ve p=1, n=8 p=2, n=12 p=2:
  `.npy` dump'ları **orijinal kod**, `QIR_SV_BANKING=1` ve `QIR_SV_BANKING=0`
  için **byte byte aynı** (`cmp`); `ci_fidelity_gate.py` 4/4 geçti.
  Resmî damgalı kayıt `hls/build_and_run.sh` ile yerel makinede alınmalıdır.

## Sonuç

### csynth — 2026-12-13, `ea52b60` [Ö]

Kayıt: [parite-csynth_20261213_ea52b60.json](../measurements/parite-csynth_20261213_ea52b60.json)
(n=16, 18 bit, `QIR_BANKING=1`, Vitis HLS 2025.2). Taban: eski yolun
`qir_hls_prj` csynth raporu (RAM_T2P, ADR 0009).

| | Eski yol (II=2) [Ö] | Parite (II=1) [Ö] | |
|---|---:|---:|---|
| `rx_dyn_pair_loop` II | 2 | **1** (hedef 1, derinlik 9) | beklenti tuttu |
| RX çağrısı (bir kübit) | 65.549 çevrim | **32.779** | −%50 |
| `init_loop` | 65.538 | **32.770** | −%50 — iki banka paralel dolduruluyor |
| Toplam, p=3 (raporun max'ı) | 5.375.327 | **3.769.599** | **1,43×** |
| BRAM_18K | 187 | 187 | değişmedi |
| DSP | 36 | 36 | değişmedi |
| LUT / FF (csynth tahmini) | 45.131 / 49.860 | 44.960 / 49.132 | −171 / −728 |
| Tahmini saat | 7,195 ns | 7,195 ns | değişmedi |

- **p=2 [H]**: 3.728.217 − (32.768 + 32 × 32.770) = **2.646.809 çevrim**
  (26,5 ms @100 MHz, **1,41×**). Aynı yöntem p=3'te raporun 3.769.599
  değerini birebir veriyor. Kartta beklenen ~36,58 / 1,41 ≈ 26,0 ms [H].
- Kazanç kâğıt üstündeki 1,39× sınırını biraz aşıyor: o hesap yalnız RX'i
  sayıyordu; `init_loop` da iki bankaya bölündüğü için yarıya indi.
- C-sim: eski yolla bit bit aynı, `ci_fidelity_gate` 4/4
  (`csim-fidelity_20261213_ea52b60_*.json`).
- csynth LUT/FF tahmindir; eski yolda impl LUT'u ~2× az buldu (22.535).
  Kaynak karşılaştırması impl ile yapılmalı.

### cosim n=8 ve impl — 2026-12-13, `3c37015` [Ö]

Kayıt: [parite-impl_20261213_3c37015.json](../measurements/parite-impl_20261213_3c37015.json).

- **cosim n=8: GEÇTİ** (`C/RTL co-simulation finished: PASS`, Verilog/xsim,
  38.383 çevrim, fidelity 0,999999871 — C-sim ile aynı). Eski yolun n=8 cosim
  çevrimi saklanmadığı için burada çevrim kıyası yok; cosim doğruluk kapısıdır.
- **impl (n=16): zamanlama tuttu.**

| | Eski yol (II=2) [Ö] | Parite (II=1) [Ö] | Fark |
|---|---:|---:|---:|
| Post-route periyot | 9,122 ns | **9,122 ns** | 0 |
| WNS (10 ns hedef) | +0,878 ns | **+0,878 ns** | 0 |
| LUT | 22.535 | 22.546 | +11 |
| FF | 19.466 | 19.263 | −203 |
| DSP | 33 | 33 | 0 |
| BRAM_18K | 187 | 187 | 0 |

- Adres/veri muxları kritik yolu uzatmadı. Kritik yol (Path1, slack +0,878 ns)
  `apply_cost_layer` içindeki `mul_64ns_66ns_129` çarpıcısının DSP kaskadı
  (2 mantık seviyesi, 7,638 ns veri yolu) — bankalamayla ilgisiz, o yüzden
  periyot aynı kaldı. Kazanç **bedelsiz**: alan ve saat aynı,
  çevrim ~1,41× az.
- "Tekrar değerlendirilmeli mi?" ölçütlerinin üçü de (II=2, WNS<0, BRAM>187)
  tetiklenmedi.

### Bitstream — 2026-12-13, `1fbf5f6` [Ö]

Kayıt: [parite-bitstream_20261213_1fbf5f6.json](../measurements/parite-bitstream_20261213_1fbf5f6.json).
`fpga/bd/build.sh` ile tam sistem (PS7 + `qir_kernel`); bankalı modüllerin BD
içinde olduğu doğrulandı. 0 kritik uyarı, 0 hata.

| | Eski bitstream `d350605` [Ö] | Parite `1fbf5f6` [Ö] | Fark |
|---|---:|---:|---:|
| WNS (100 MHz) | +0,776 ns | **+0,773 ns** | −0,003 |
| WHS | +0,015 ns | +0,030 ns | +0,015 |
| Slice LUT | 22.940 | 22.947 | +7 |
| Slice Register | 19.973 | 19.770 | −203 |
| BRAM Tile | 93,5 | 93,5 | 0 |
| DSP | 33 | 33 | 0 |

### Bekleyen

Kart gecikmesi ve enerjisi (protokol v1.0 / v1.3), aynı FCLK0 = 100 MHz ile;
beklenen ~26 ms [H]. İsteğe bağlı cosim n=16 (~11,5 saat). Kabul ancak
**kart ölçümüyle** verilir; o zamana kadar durum **"Önerildi"** kalır.

Sonuç gelince güncellenecek belgeler: [kart-secimi §5](../kart-secimi-ve-donanim-sinirlari.md)
("hiç sentezlenmedi ve ölçülmedi"), ADR 0008'in "Tekrar değerlendirilmeli mi?"
bölümü (XOR maddesine bu ADR'ye bağlantı), [olculen-degerler](../olculen-degerler.md).

## Tekrar değerlendirilmeli mi?

- csynth `rx_dyn_pair_loop` II=2 derse → `DEPENDENCE`/erişim yapısı incelenir;
  düzelmezse bu ADR reddedilir, `QIR_BANKING=0` ile eski yola dönülür.
- Post-route WNS < 0 → reddedilir (ADR 0009'un #6 ölçütüyle aynı mantık:
  marj ölçülmeden kazanç tercih edilmez).
- BRAM 187'yi aşarsa → durulur, raporlanır.
