# Ölçülen Değerler — tez/makale için tek referans

**Amaç**: makale yazarken sayı aramak için kronolojik ölçüm günlüğünü taramak
zorunda kalmamak. Buradaki her değer **ölçülmüştür**; tahminler ayrı bir
bölümde ve açıkça etiketlidir.

**Son güncelleme**: 2026-12-22 (§7.1 kapsam sınırları, §9.1 parite) · **Kaynak günlük**:
[measurements/faz2-sentez.md](measurements/faz2-sentez.md)

---

## 1. Deney koşulları (metoda yazılacak)

| | |
|---|---|
| Hedef cihaz | AMD/Xilinx **XC7Z020-CLG400-1** (PYNQ-Z2) |
| Araç | **Vitis HLS 2025.2**, Build 6295257 (14 Kas 2025) |
| İşletim ortamı | WSL2 / Ubuntu 24.04 (Windows'ta Device Guard aracı engelliyor) |
| Saat hedefi | 10 ns (**100 MHz**) |
| Sayı formatı | **Q1.17** — ap_fixed<18,1,AP_RND_CONV,AP_SAT> |
| Kübit sayısı | 16 (statevector 65.536 genlik) |
| QAOA katmanı | p = 1, 2, 3 (P_MAX = 3) |
| Gecikme tabanı | **Aynı algoritma**: kart ARM'ı, dizüstü CPU (tek iş parçacığı), GPU. Aer yalnız kendi içinde kıyaslanır (§6.1) |
| Kart | PYNQ-Z2, PYNQ 2.5, bitstream `qir_20260920_d350605`, FCLK0 100 MHz |

⚠️ **Kübit sayısı derleme zamanı parametresidir** (-DQIR_N_QUBITS). n=8 ve
n=12 sonuçları sentetik referanslara karşıdır; tek-sıcak TSP formülasyonunda
kübit sayısı (N−1)² olduğundan 8 ve 12'nin problem karşılığı yoktur.

---

## 2. Doğruluk — altın referansa karşı fidelity

Altın referans **Qiskit Aer**; çekirdeğin kendi çıktısı referans olarak
kullanılmamıştır.

| Durum | Fidelity | M (≥0,99) | H (≥0,999) |
|---|---:|:---:|:---:|
| n=16, p=2 (TSP, 5 durak) | **0,999978179** | ✅ | ✅ |
| n=16, p=1 (TSP, 5 durak) | **0,999989167** | ✅ | ✅ |
| n=12, p=2 (sentetik) | **0,999998860** | ✅ | ✅ |
| n=8, p=2 (sentetik) | **0,999999871** | ✅ | ✅ |
| Aer CPU/GPU (WSL, 0.15.1), p=1/p=2 — GPU tabanının kendisi (T066) | **1,000000000000000** (1−F < 10⁻¹⁵) | ✅ | ✅ |

Format taraması — **SAYISAL MODEL** (`format_fidelity.py`, p=2). ⚠️ Bu tablo
**çekirdeğin değil modelin** çıktısıdır; model her kapıdan sonra yuvarladığı
için hatayı ~3,8× fazla tahmin eder. Çekirdeğin kendi taraması §2.2'de —
orada **16 bit de H'yi geçiyor**. ⛔ *"Q1.17 H eşiğini geçen en dar format"*
cümlesi bu tabloya dayanıyordu ve **artık kullanılmaz** (27 Eyl, 6C):

| Bit | Format | Fidelity (model) | H (model) |
|---:|---|---:|:---:|
| 12 | Q1.11 | 0,714527166 | ❌ |
| 14 | Q1.13 | 0,978861091 | ❌ |
| 16 | Q1.15 | 0,998674120 | ❌ (çekirdekte ✅, §2.2) |
| **18** | **Q1.17** | **0,999917032** | ✅ |
| 20 | Q1.19 | 0,999994814 | ✅ |
| 24 | Q1.23 | 0,999999980 | ✅ |

**RTL eşdeğerliği**: C/RTL cosimulation **PASS**, hem n=8 (fidelity 0,999999871)
hem **n=16** (19 Eylül 2026, commit 4282956).

n=16'da çekirdeğin tek çıkış portu olan `beklenen_deger` (float32), C modeliyle
**bit bit aynı** çıktı: her iki tarafta da `0xbee28271` (= −0,442401439).

⛔ **Bu sayı bir enerji DEĞİLDİR ve tezde enerji olarak raporlanamaz.**
20 Eylül'de ölçüldü: referanstaki ham Ising katsayıları `max|h| = 7512,61`,
`max|J| = 1253,07` — yani Q1.17'nin `[-1, 1)` aralığını kat kat aşıyor.
C testbench'i `cost.h[k] = qir::real_t(h_j[k].num)` diyor ve `AP_SAT`
**16/16 h girdisini, 84/120 J girdisini sessizce kırpıyor**. `-0,442401439`,
doymuş bir maliyet operatörünün beklenen değeridir.

Etkilenmeyenler (ikisi de ayrı yoldan gelir):
* **fidelity 0,999978179 geçerlidir** — `sv` yalnız `phases`'tan üretilir
  (`qir_kernel_debug(phases, cos_beta, sin_beta, p, sv)`), `cost` girmez.
  Fazlar mod 1'e indirgendiği için doyma yaşanmaz.
* **RTL ≡ C eşdeğerliği geçerlidir** — iki taraf da aynı doymuş fonksiyonu
  hesaplar ve bit bit aynı sonucu verir. Karşılaştırma bundan etkilenmez.

Bu, `contracts/host-encoder.md`'nin önlemek için yazıldığı hatanın ta
kendisidir ve Faz 5 kodlayıcısı (`agent/encoder.py`) ölçekleme protokolüyle
bunu kapatır: aynı girdide **istisna fırlatır**, sessizce doyurmaz (madde H-3).
`AESL_mErrNo` hiç üretilmedi, `.exit.err`/`.aesl_error` oluşmadı, her iki
aşamanın dönüş kodu 0. Ham kanıt:
[cosim-n16_20260919_4282956_p2.kanit.txt](measurements/cosim-n16_20260919_4282956_p2.kanit.txt),
ölçüm: [cosim-n16_20260919_4282956_p2.json](measurements/cosim-n16_20260919_4282956_p2.json).

⚠️ **Bu, 65536 genliğin tek tek doğrulandığı anlamına gelmez.** `sv[]` dahili
BRAM'dir, arayüzde çıkış portu değildir; cosim onu göremez. Beklenen değer
65536 terimlik bir indirgeme olduğu için kanıt güçlüdür ama tüketici değildir.
Ayrıca **tek bir uyaran** (tek problem örneği, p=2) için geçerlidir.

⚠️ JSON'daki `fidelity: 0,999978179`, **C modelinin Qiskit'e karşı** değeridir —
RTL'inki değildir. `tb_kernel.cpp`'de karşılaştırılan `cikti[]` dizisi yazılım
`sv[]`'sinden doldurulur; cosim bu sayıyı değiştirmez. Testbench'in kendi yorumu
bunu söylüyor: *"bu çağrı fazladan bir doğrulama değil, cosim'in çalışabilmesi
için gereken kancadır."*

### 2.1 Kartta doğrulama (US1) — 2026-09-27

Bitstream `qir_20260920_d350605` PYNQ-Z2'de koşuldu; C modeline karşı
**bit düzeyinde** karşılaştırıldı (float metni değil, IEEE-754 bit deseni).

| Kontrol | Sonuç |
|---|---|
| Yükleme (T032) | `ap_idle=1`, FCLK0 **100,000 MHz** doğrulandı |
| 20 izdüşüm, p=2 (G3) | **20/20 bit bit aynı**, sapan 0 |
| 20 izdüşüm, p=1 | **20/20 bit bit aynı**, sapan 0 |
| Belirlenimcilik | 5 ardışık tam çağrı, aynı bit deseni |
| Durumsuzluk | yeniden başlatma sonrası 20/20 aynı |
| p=0 / p=4 | çekirdek erken döner, çıkış **değişmez**, `ap_vld` kalkmaz |

Kayıt: [p2](measurements/kart-dogrulama_20260927_67165a7_n16_p2.json),
[p1](measurements/kart-dogrulama_20260927_67165a7_n16_p1.json).

⚠️ **Neyi kanıtlar**: silikon, C modelinin **aynısını** hesaplıyor (20
bağımsız `cost` izdüşümü, iki p için). Fidelity bu zincirle **devralınır**:
C modeli ↔ Qiskit 0,99997 (§2), RTL ↔ C bit bit (cosim), kart ↔ C bit bit
(burada). Genlikler AXI'den görünmediği için kartta doğrudan ölçülmedi
(karar K1).

⚠️ **Bulunan hata**: overlay yüklemesi FCLK0'ı **62,5 MHz**'e çekiyordu —
blok tasarımda PS kristali 33,333 MHz verilmiş, PYNQ-Z2'ninki 50 MHz. Sonuçlar
doğru çıkardı ama **gecikmeler sessizce %60 yavaş** ölçülürdü. Konak kodu artık
saati ayarlayıp doğruluyor. Ayrıntı: [SIRADAKI.md](../specs/003-zynq-ps-kartta-kosum/SIRADAKI.md).

Koşum boyunca besleme (XADC): VCCINT ≥ 1,0151 V, VCCBRAM ≥ 1,0159 V — düşüş yok.

### 2.2 Genişlik taraması — çekirdeğin kendisi (6C, 2026-09-27)

Aynı çekirdek `QIR_REAL_BITS` ile 5 genişlikte derlendi (C-sim + csynth).
Sabit tutulan: n=16, `phase_t` 18 bit, trig indeksi 13 bit, 10 ns hedef,
xc7z020clg400-1. Kayıt:
[genislik-pareto_20260927_dfe3eff.json](measurements/genislik-pareto_20260927_dfe3eff.json)
(beş genişlik + statevector BRAM'i; önceki `_29b253c` W=14'süz, `_924216e`
statevector alanısız). Figür:
[genislik-pareto_20260927_dfe3eff.svg](figures/genislik-pareto_20260927_dfe3eff.svg)
(`scripts/genislik_figur.py`, JSON'dan üretilir).

| W | Format | Fidelity p=2 | Fidelity p=1 | Model p=2 | BRAM_18K | DSP | LUT* | Periyot |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 14 | Q1.13 | 0,994507735 ❌H | 0,997262828 | 0,978861 | **152** | 36 | 44.472 | 7,275 ns |
| 16 | Q1.15 | **0,999656239** ✅H | 0,999827344 | 0,998674 | **169** | 36 | 44.800 | 7,278 ns |
| 18 | Q1.17 | 0,999978179 | 0,999989167 | 0,999917 | **187** | 36 | 45.131 | 7,195 ns |
| 20 | Q1.19 | 0,999998540 | 0,999999277 | 0,999995 | **204** | 30 | 45.917 | 7,209 ns |
| 24 | Q1.23 | 0,999999892 | 0,999999946 | 0,99999998 | **238** | 33 | 47.260 | 7,220 ns |

\* HLS tahmini (bu projede ~2× şişik). Çevrim sayısı genişlikten
bağımsız: p=2 için hepsinde ~3.728.217; II 2/1 hepsinde. W=18 tarama
koşusu asıl sentez raporuyla **birebir aynı** — tarama altyapısı tutarlı.
Statevector BRAM'i tam **8W** (112/128/144/160/192); gerisi 40–46 blok.

**Ne gösteriyor**:
* Her 2 bit hatayı ~16× düşürüyor (kuramsal 4²); 24 bitte ~1e-7 tabanı
  (18 bit faz ve 13 bit trig indeksi artık baskın).
* Çekirdek modelden ~3,8× iyi — model her kapıdan sonra yuvarlıyor,
  çekirdek çift genişlikli `acc_t`'de biriktirip bir kez yuvarlıyor.
* BRAM bit başına ~9 blok **düzgün** artıyor; 19. bitte **uçurum yok**.
  DSP'de 18 üstünde sıçrama yok.
* ⛔ Sonuç: **18 bit iki kısıtın kesişimi DEĞİL**. 16 bit H'yi ~3× payla
  geçip 18 blok BRAM (%10) daha az kullanırdı. 18 bir **seçim**
  (Faz 2'de modele göre yapıldı), ölçülmüş bir zorunluluk değil.

**Uygulama düzeyi — genişlik QAOA çıktısını değiştiriyor mu?** (27 Eyl)
Fidelity tek sayıdır; tek bir çıktının olasılığı göreli olarak büyük
sapabilir (sınır yalnız TVD ≤ √(1−F)). Bu yüzden her genişliğin ham
statevector'ünden, altın referansın **kendi tanımlarıyla** ölçüldü
(referansın `optimal_probability` değeri yeniden üretilerek doğrulandı).
p=2 (p=1 aynı eğilim, JSON'da):

| W | TVD | Optimum rota olasılığı, bağıl hata | ⟨E⟩ bağıl hata | En olası geçerli tur | 24 turun sıralaması |
|---:|---:|---:|---:|:---:|:---:|
| 14 | 3,4·10⁻² | +4,9 % | +8,1·10⁻⁴ | aynı | farklı |
| 16 | 8,6·10⁻³ | +1,9 % | −2,5·10⁻⁴ | aynı | farklı (2 takas) |
| **18** | **2,2·10⁻³** | **−0,96 %** | **−1,6·10⁻⁵** | **aynı** | **1 takas** (17.↔18. sıra) |
| 20 | 5,5·10⁻⁴ | +0,075 % | −2,1·10⁻⁷ | aynı | aynı |
| 24 | 1,4·10⁻⁴ | +0,067 % | −2,1·10⁻⁶ | aynı | aynı |

Kayıt: [genislik-uygulama_20260927_3df6a60.json](measurements/genislik-uygulama_20260927_3df6a60.json)
(`scripts/genislik_uygulama.py`; dökümler `hls/genislik_tarama.sh --dump`).

* **Genişlik görünür**: 18 bitte optimum rota olasılığı %1 sapıyor ve 24
  turun sıralamasında bir takas var — referans olasılıkları zaten yalnız
  %1,4 farklı iki düşük olasılıklı tur (7,24·10⁻⁶ / 7,14·10⁻⁶). 20 bitte
  takas yok.
* **Ama uygulama açısından küçük**: en olası geçerli tur **14 bitten 24 bite
  her genişlikte** referansla aynı. Optimum olasılığını **p**'nin değiştirmesi
  (p=1 → p=2: 8,56·10⁻⁶ → 2,38·10⁻⁵, **2,8×**) genişliğin 18 bitteki
  etkisinden (%1) ~180× büyük.
* **24 bit, 20'ye göre uygulama düzeyinde bir şey kazandırmıyor**: optimum
  olasılığı hatası 7,5·10⁻⁴ → 6,7·10⁻⁴, ⟨E⟩ hatası 2,1·10⁻⁷ → 2,1·10⁻⁶
  (daha kötü) — taban artık faz (18 bit) ve trig tablosunda (13 bit).
* ⚠️ Yan bulgu: p=1'de optimum olasılığı (8,56·10⁻⁶) düzgün dağılımın
  (1/65536 = 1,53·10⁻⁵) **altında** — QAOA p=1'de rastgele tahminden kötü.

---

## 3. Kaynak kullanımı — HLS TAHMİNİ vs GERÇEK

Bu ayrım makalede **önemlidir**: literatürde HLS tahmini sayı bildirmek
yaygındır ve bu çalışmada tahmin LUT'ta **2 kata kadar** yanılmıştır.

| Kaynak | HLS tahmini | **Vivado P&R (gerçek)** | Kapasite | Oran |
|---|---:|---:|---:|---:|
| LUT | 45.164 (%84,9) | **22.535 (%42,4)** | 53.200 | 0,50× |
| FF | 49.839 (%46,8) | **19.466 (%18,3)** | 106.400 | 0,39× |
| DSP48E | 36 (%16,4) | **33 (%15,0)** | 220 | 0,92× |
| BRAM_18K | 187 (%66,8) | **187 (%66,8)** | 280 | 1,00× |
| SRL | — | 600 | — | — |

**Gözlem**: BRAM birebir tutuyor (bellek blokları sayılabilir), LUT/FF ise
sentezcinin optimize ettiği kaynaklar olduğu için HLS kaba bir **üst sınır**
veriyor. Oran sabit değil — üç farklı konfigürasyonda LUT için **0,39× / 0,44×
/ 0,50×** ölçüldü.

⚠️ **BRAM birim tuzağı**: HLS 18 Kb birimiyle raporlar. XC7Z020 bütçesi
**280 × BRAM_18K** (= 140 × BRAM36). 140'a bölmek doluluğu iki kat gösterir.

---

## 4. Zamanlama

| Aşama | Periyot | Marj |
|---|---:|---:|
| Hedef | 10,000 ns | — |
| HLS tahmini | 7,195 ns | (belirsizlik %27 dahil) |
| Vivado post-synthesis | 9,171 ns | +0,829 ns |
| **Vivado post-route** | **9,122 ns** | **+0,878 ns (%8,8)** |

**Zamanlama tuttu.** 100 MHz artık varsayım değil, ölçülmüş değerdir.

⚠️ HLS zamanlamada **iyimser**: 7,195 ns dediği tasarım gerçekte 9,122 ns çıktı.

---

## 5. Gecikme

Sentez raporundaki max gecikme P_MAX = 3 içindir. **Karşılaştırmalarda aynı p
kullanılmalıdır.**

Ayrıştırma: init 65.538 + p × katman 1.647.107 + expectation 368.465

| p | Çevrim | @100 MHz |
|---|---:|---:|
| 1 | 2.081.110 | 20,81 ms |
| **2** | **3.728.217** | **37,28 ms** |
| 3 | 5.375.324 | 53,75 ms |

Katman içi dağılım (p=3, toplam 5.375.327 çevrim):

| Kalem | Çevrim | Pay |
|---|---:|---:|
| mixer_loop (3 × 16 × 65.545) | 3.146.160 | **%58,5** |
| maliyet tabloları (3 × 532.736) | 1.598.208 | %29,7 |
| expectation_scaled | 368.465 | %6,9 |
| cost_amp_loop (3 × 65.549) | 196.647 | %3,7 |
| init_loop | 65.538 | %1,2 |

Ölçülen başlatma aralıkları (II): cost_amp_loop **1**, rx_dyn_pair_loop **2**.
Kabul ölçütü ≤ 4.

### 5.1 Kartta ölçülen gecikme — 2026-09-27 (US2, protokol v1.0)

PYNQ-Z2, FCLK0 100,000 MHz (seri başı ve sonu doğrulandı), JP5=USB, her
koşum **tam çağrı** ve sonucu C-sim ile **bit bit** doğrulandı; 300 sn/seri,
ilk 3 koşum ısınma, zaman değerine göre koşum atılmadı.

| Kapsam | p=2 medyan | IQR | p99 | maks | p=1 medyan |
|---|---:|---:|---:|---:|---:|
| **`T_cekirdek`** (ap_start → ap_done) | **36,578 ms** | 0,015 | 36,594 | 36,626 | **20,385 ms** |
| `T_yazma` (1.095 yazma) | 1,342 ms | 0,024 | 1,405 | 1,703 | 1,332 ms |
| `T_uctan_uca` (kodlama + yazma + koşum + okuma) | 48,947 ms | 0,046 | 49,107 | 55,643 | 29,726 ms |
| ↳ içinde Python kodlaması | 10,96 ms | | | | 7,94 ms |

Koşum sayısı: p=2 **6.102**, p=1 **10.027**; zaman aşımı 0. Yoklama periyodu
δ ≈ 21,5 µs — `T_cekirdek`'e üst taraftan en fazla bir δ eklenir. Kayıt:
[p2](measurements/kart-gecikme_20260927_201475a_n16_p2.json),
[p1](measurements/kart-gecikme_20260927_201475a_n16_p1.json).

**HLS modeliyle kıyas (T045)**:

| p | Model | Ölçülen (çevrim eşdeğeri) | Fark |
|---|---:|---:|---:|
| 2 | 3.728.217 | 3.657.789 | **−70.428 (−%1,89)** |
| 1 | 2.081.110 | 2.038.511 | **−42.599 (−%2,05)** |

Ölçülen, modelin **altında**. İki p'nin farkından: katman başına ~27.800,
sabit kısımda ~14.800 çevrim.

**Neden (T045, 27 Eyl)** — model HLS raporunun **en kötü durum** gecikmesiydi;
iki alt birimin gecikmesi raporda bir **aralık**:

| Birim | min | max (modelde) |
|---|---:|---:|
| `apply_cost_layer` | 295.184 | 598.288 |
| `expectation_scaled` | 318.289 | 368.465 |

Değişkenliğin kaynağı **üçgen döngüler** (`for x … for y = x+1 …`): iç
döngünün tur sayısı dış değişkene bağlı; HLS dış döngüyü açmadığı için her
`x` için en kötüsünü (7 tur) varsayar. Gerçekte 7+6+…+0 = 28 tur, varsayılan
8×7 = 56. **Belirlenimcidir** — veriye ve indekse bağlı değil; farklı `cost`
vektörüyle sürenin değişmemesi (seri K, 2,3 µs) bununla uyumlu.

**Çevrim düzeyinde kanıt — RTL simülasyonu**: 19 Eylül n=16 cosim'inde
(aynı çekirdek kaynağı; `15931cc`→`4282956` arasında `hls/src` değişmedi)
çekirdek çağrısı **125 ns'de başlayıp 36.546.545 ns'de bitiyor** →
RTL ≤ **36,5464 ms**. Kart medyanı **36,5779 ms**: fark **31 µs**, yani
ölçüm yükü mertebesinde (Python'dan `ap_start` yazımı + en fazla bir δ =
21,5 µs yoklama). Kartın **en kısa** koşumu 36,5618 ms — RTL'in 15 µs
üstünde, altında değil. **Kart, RTL'in çevrim sayısını koşuyor; %2'lik fark
HLS raporu ile RTL arasında, kartla değil.**

⬜ **Kapanmayan kısım**: raporun döngü formülleriyle (iç döngü II=1,
derinlik 69) yapılan hesap üçgen döngülerden katman başına **48.640**
çevrim kazanç öngörüyor; ölçülen **27.829**. Aradaki ~20.800 çevrim/katman,
raporun alt döngü çağrılarının giriş/çıkış maliyetini eksik saymasından
olabilir (4.096 çağrı × ~5 çevrim ≈ 20.500) — **doğrulanmadı**. Doğrulamak
için RTL simülasyonunda alt birimlerin `ap_start`/`ap_done` zamanları
izlenmeli (~16 dk cosim). Manşet sonucu değiştirmez.

**Ders**: HLS'in gecikme tahmini değişken turlu döngülerde **tutucu**
(burada %2); kaynak tahmini ise LUT'ta 2× fazla (§3). İkisi de "rapora göre"
değil "ölçüme göre" kararı destekliyor.

**Yapısal gözlemler**:
- **Yayılım yok denecek kadar küçük**: IQR 15 µs, jitter (maks−min) 65 µs —
  δ'nın birkaç katı. Çevrim sayısı sabit; kalan yayılım yoklamadan ve
  Linux'tan geliyor.
- **Termal plato yok**: çip 48,9 → 52,3 °C ısındı, son 6 pencere medyanı
  %0,002 içinde. Dizüstündeki turbo→plato (1,28×) davranışının karşılığı yok.
- **Kuyruk yalnız Python yolunda**: `T_cekirdek` maksı medyanın 0,05 ms
  üstünde; `T_uctan_uca` maksı **6,7 ms** üstünde (Linux zamanlaması).
- **Girdiden bağımsız**: farklı bir `cost` vektörüyle kontrol serisi (n=30)
  medyanı 2,3 µs farklı (2δ = 43 µs).
- ⚠️ **Ön kayıtlı beklenti B7 tutmadı**: `T_uctan_uca`'yı Python kodlamasının
  domine edeceği beklenmişti; kodlama yalnız **%22–27**, çekirdek **%69–75**.

### 5.2 Optimize edici döngüsü — çağrı sayısı ve QAOA kalitesi (6D, 2026-10-03)

Protokol: [sicak-baslangic-protokolu v1.0](measurements/sicak-baslangic-protokolu.md)
(🔒 `786801a`). Kayıt: [sicak-baslangic_20261003_f15dd47](measurements/sicak-baslangic_20261003_f15dd47.json)
— geçerli (kapı G1–G5 geçti, sonda belirlenimcilik bit bit aynı), 2000 koşum, 25 dk.
Sentetik İstanbul verisinden **20 problem** (5 durak) × **5 tohum**; her problemin
bir adresi aynı ilçede değişmiş hâli (matris değişimi medyan %2,8, optimum tur
20'nin 2'sinde değişti). COBYLA `maxiter` 100, `tol` 1e-6 (referansla aynı).
Amaç fonksiyonu çekirdeğin Python ikizi (Qiskit'e karşı ⟨E⟩ farkı 2e-8), float64.
**Kart gerekmedi; süreler `çağrı × 36,578 ms` ile türetilmiştir.**

**Ana bulgu — referansın ölçeklemesi QAOA'yı rastgele düzeyine indiriyor**
(soğuk başlangıç, 100 koşumun dağılımı):

| p=2 | **R** — ham H (referans gibi) | **N** — γ/s, s = max\|h\|,\|J\| |
|---|---:|---:|
| r = ⟨E⟩/E_opt (çeyrekler) | 0,062 / **0,098** / 0,134 | 0,670 / **0,788** / 0,846 |
| P_opt medyan | 9,5e-6 (**düzgün dağılımın 0,62×'i**) | **1,14e-3** (düzgünün 75×'i) |
| P_opt örnek düzeyi N/R | | **121×** (Wilcoxon p ≈ 0) |
| Geçerli turların toplam olasılığı | %0,05 | %2,3 |
| En olası geçerli tur = optimum | %5 (rastgele: 1/24 = %4,2) | %22 |
| Çağrı (medyan) / tavana çarpan | 66,5 / %7 | **100 / %100** |

Referansın normalize edilmemiş Hamiltonyen'inde (spektral genişlik ~2,3e5) γ
[0, π]'den başlatılıyor; bu ölçekte ⟨E⟩(γ) COBYLA'nın adım ölçeğinde sözde
rastgele (referans örneğinde 4001 noktada 2889 yerel uç). Sonuç: **CLAUDE.md ve
belgelerdeki "doğru olma olasılığı 2,4e-05" QAOA'nın değil bu ayarın ürünü**
([hatalar #13](hatalar-ve-duzeltmeler.md)). N'de bile P_opt ~1e-3 — kaba
kuvvetin kesin çözümüyle (43,2 µs) kıyas **değişmez**.

**Artımlı yol** (adresi değişmiş problem, I_k'):

| Koşul (p=2) | R: çağrı · r · P_opt | N: çağrı · r · P_opt |
|---|---|---|
| C1 soğuk, rhobeg 1 | 63 · 0,096 · 1,1e-5 | 100 · 0,775 · 1,17e-3 |
| C2 soğuk, rhobeg 0,1 | 56,5 · 0,069 · 1,1e-5 | 100 · 0,786 · 8,5e-4 |
| W1 sıcak, rhobeg 1 | 62 · 0,103 · 1,1e-5 | 100 · 0,826 · 1,27e-3 |
| W2 sıcak, rhobeg 0,1 | 54 · 0,091 · 1,3e-5 | 100 · 0,824 · 1,19e-3 |

| Koşul (p=1) | R: çağrı · r | N: çağrı · r · P_opt |
|---|---|---|
| C1 soğuk | 41 · 0,089 | 57 · 0,705 · 6,0e-4 |
| W2 sıcak, rhobeg 0,1 | 35,5 · 0,081 | **42** · 0,702 · 6,0e-4 |
| **S sabit açı** (I1–I10'dan, test: 20 problem) | 1 · ≈0 (rastgele) | **1 · 0,82 · 8,4e-4** |

| Seçenek | Çağrı | Kart süresi (türetilmiş) | P_opt |
|---|---:|---:|---:|
| Bugünkü sistem (R, p=2, soğuk) | 66,5 | 2,43 s | 9,5e-6 |
| N, p=2, COBYLA | 100 (tavan) | 3,66 s | 1,1e-3 |
| N, p=1, sıcak başlangıç (W2) | 42 | 1,54 s | 6,0e-4 |
| **N, p=1, sabit açı** | **1** | **0,037 s** | **8,4e-4** |

**Ne gösteriyor**:
* **Ölçekleme, sıcak başlangıçtan çok daha büyük bir kaldıraç.** Konak
  tarafında γ'yı s'ye bölmek (çekirdek değişmez) P_opt'u 121× artırıyor.
* **Sıcak başlangıç küçük ve koşullu.** N, p=2: kalite anlamlı ama küçük artıyor
  (r 0,801 → 0,825, W2–C2, p = 0,03), çağrı tasarrufu yok (hepsi tavanda).
  N, p=1: çağrı 57 → 42 (−%26), kalite aynı. R'de bilgi taşımıyor (p = 0,12).
* **Sabit açı p=1'de COBYLA'dan iyi, p=2'de felaket.** p=1, N: 20 test
  probleminin **20'sinde** tek çağrı, soğuk COBYLA'nın medyanından iyi ya da
  eşit — COBYLA'nın soğuk koşumlarının %39'u r < 0,4'lük kötü bir yerel
  optimumda kalıyor, sabit açı kalmıyor (açılar örnekler arası taşınıyor). p=2,
  N: eğitim örneklerinin farklı optimumlarının bileşen bileşen medyanı anlamsız
  bir noktaya düşüyor (r −1,88, P_opt 2,8e-9) — kural p=2'de geçersiz.
* **Saniye altı yalnız sabit açıyla** — COBYLA'lı hiçbir koşul ≤ 27 çağrıya inmedi.

**Ön kayıtlı beklentiler** (manşet p=2; p=1 ikincil):

| # | Beklenti | p=2 | p=1 |
|---|---|---|---|
| H1 | R'de tohum duyarlılığı N'den büyük (r aralığı, ≥ 15/20) | ❌ **ters**: 1/20 | ❌ 2/20 |
| H2 | P_opt N/R ≥ 2 ve p < 0,05 | ✅ 121× | ✅ 47× |
| H3 | N: r(W2) > r(C2) anlamlı **ve** çağrı W2 ≤ 0,5 × C1 | ❌ kalite ✅ (p 0,03), çağrı 100/100 | ❌ 42/57, kalite farkı yok |
| H4 | R: sıcak başlangıç bilgi taşımaz | ✅ p 0,12 | ✅ p 0,14 |
| H5 | Sabit açı N ≥ 0,5, R < 0,5 (P_opt oranı) | ❌ N 0,0 | ❌ N 1,56 ✅, R 0,98 ✗ |
| H6 | COBYLA'lı hiçbir koşul ≤ 27 çağrı | ✅ | ✅ |

H1'in tersine dönmesinin nedeni: R'de bütün tohumlar **aynı derecede kötü**
(r ≈ 0,1); duyarlılık yolda, sonuçta değil. H5 p=1'de N yarısıyla tuttu ama R
de rastgele düzeyde olduğu için "R < 0,5" yarısı tutmadı.

⚠️ **Sınırlar**: (a) float64 — optimize edici döngüsü kartta (18 bit) koşarsa
özellikle R'de yol ayrılır, **ölçülmedi**; (b) sentetik veri, N=5;
(c) sabit açı p=1 için eğitim/test ayrımı tek bölünme (I1–I10 / I11–I20);
(d) koşu 25 dk sürdü (protokoldeki ~10 dk planlama tahminiydi); ilk başlatma
SciPy içe aktarılırken Windows Uygulama Denetimi'nin geçici engeline takıldı
(koşum yapılmadan), yeniden başlatıldı.

---

## 6. CPU tabanı — TEMİZ ÖLÇÜM (2026-09-19)

⛔ **15–16 Eylül ölçümleri GEÇERSİZDİR.** Arka planda cosim koşarken alınmışlar
ve yöntem (`TEKRAR = 15`, ~0,6 sn) yalnızca **turbo penceresini** görüyordu.
Sapma: platonun 1,85× ve 2,21× katı. Ayrıntı: [faz2-sentez.md](measurements/faz2-sentez.md) §18.

**Geçerli taban** — 2026-09-19, prizde, harici monitör yok, sessiz makine,
**7474 koşum / 300 sn**, plato oturduğu doğrulandı:

| | Değer |
|---|---:|
| **Turbo** (ilk 2 sn) | **32,75 ms** |
| **Plato** (son 60 sn) | **41,93 ms** |
| Turbo → plato | 1,28× yavaşlama |

İşlemci ısındıkça yavaşlıyor ve orada kalıyor; iki değer de raporlanmalı,
hangisinin adil olduğu kullanım senaryosuna bağlıdır.

### Karşılaştırma (p=2, aynı devre)

FPGA **37,28 ms** (HLS/implementasyon tahmini):

| Karşısında | Sonuç |
|---|---|
| CPU platosu 41,93 ms | FPGA **1,12× hızlı** |
| CPU turbosu 32,75 ms | FPGA **1,14× YAVAŞ** |

**Gecikmede kazanç yok — başabaş.** FPGA tahmini CPU'nun iki değeri arasına
düşüyor.

### Enerji (CPU tarafı, ÖLÇÜLDÜ)

Batarya delta yöntemiyle, tüm dizüstü kapsamı (§19):

| | |
|---|---:|
| Boşta / yük altında güç | 21,58 W / 34,80 W |
| Güç farkı | **13,22 W** |
| **Koşum başına enerji** | **0,644 J** |

İki bağımsız hesap (gücün integrali ve kapasite farkı) %0,9 sapmayla uyuştu.

⚠️ Bu değer **bataryadaki** çalışma noktasına aittir (47,5 ms/koşum); batarya
yöntemi yalnızca fişten çıkıkken çalışabildiği için enerji ve gecikme farklı
noktalardan geliyor. Bataryada kısma ölçüldü: **−%18 verim, +%22 süre**.

### 6.1 GPU tabanı — ÖLÇÜLDÜ (2026-09-30, 6B, protokol v1.1)

Protokol: [gpu-taban-olcum-protokolu.md](measurements/gpu-taban-olcum-protokolu.md)
🔒 v1.1 ([ADR 0010](decisions/0010-gpu-tabani-iki-katman.md): iki katman).
Koşullar: RTX 4060 Laptop (güç sınırı 45 W), sürücü 616.92; WSL2 Ubuntu
24.04, 16 işlemci; prizde, "Yüksek performans"; git `14a59ee` (temiz); her
seri 300 sn, ilk 3 koşum atıldı, seriler arası 5 dk soğuma. **8 serinin 8'i
geçerli** (başta fidelity kapısı, sonda bit bit aynı).
Ham koşum izleri her serinin yanında `<ad>.ham.json.gz`'de (kayıpsız ayrıldı,
1 Eki; ana JSON'daki `ham_iz.sha256_acik` açık veriyi doğrular).

**Aer CPU iş parçacığı taraması** (p=2, 60 sn; ön kayıtlı kural: en düşük
medyan) → **T = 4** ([seçim](measurements/aer-is-parcacigi-secimi_20260930_14a59ee.json)):

| T | 1 | 2 | **4** | 6 | 8 | 10 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Medyan (ms) | 52,7 | 44,3 | **31,7** | 37,3 | 42,6 | 34,4 | 37,2 |
| p99 (ms) | 66,9 | 60,9 | 46,8 | 58,6 | 82,7 | 59,9 | **249,7** |

**Katman 1 — Qiskit Aer, yalnız cihaz değişir** (T=4). ⛔ FPGA'yla
kıyaslanmaz (Aer QAOA'yı ayrıştırıyor, hata #5):

| Seri | Medyan | IQR | p99 | maks | ilk 50 → son 60 sn |
|---|---:|---:|---:|---:|---|
| A-CPU, p=2 | 36,23 ms | 7,81 | 82,4 | 430 | 34,0 → 38,4 |
| A-GPU, p=2 | 29,94 ms | 5,15 | 163,4 | 584 | 26,5 → 29,9 |
| B-CPU, p=1 | 22,42 ms | 7,26 | 175,5 | 764 | 22,1 → 21,2 |
| B-GPU, p=1 | 17,81 ms | 8,38 | 201,4 | 474 | 16,1 → 18,2 |

**Aer içinde GPU, CPU'dan yalnız 1,21× (p=2) / 1,26× (p=1) hızlı.** n=16'da
Aer'in kapı başına ek yükü baskın; cihaz farkı küçük. v1.0'daki 16 iş
parçacıklı A-CPU (42,66 ms, p99 525 ms) ayrı satırdır — aşırı abonelik
([hatalar #11](hatalar-ve-duzeltmeler.md)).

**Katman 2 — çekirdeğin KENDİ algoritması GPU'da** (T065b; FP32 çıktısı CPU
float modeliyle aynı float32):

| Seri | Medyan | IQR | p99 | maks | ilk 50 → son 60 sn | Fidelity |
|---|---:|---:|---:|---:|---|---:|
| G32-2 (FP32, p=2) | **0,997 ms** | 0,979 | 20,1 | 126,6 | 0,62 → 1,10 | 0,999999897 |
| G64-2 (FP64, p=2) | 1,085 ms | 1,142 | 26,2 | 134,0 | 0,61 → 0,99 | 0,999999897 |
| G32-1 (FP32, p=1) | **0,515 ms** | 0,272 | 2,29 | 51,7 | 0,46 → 0,54 | 0,99999995 |
| G64-1 (FP64, p=1) | 0,588 ms | 0,378 | 6,93 | 84,2 | 0,52 → 0,63 | 0,99999995 |

**Aynı algoritma, p=2, dört platform:**

| Platform | Medyan | IQR | p99 / medyan | GPU FP32 kaç kat hızlı |
|---|---:|---:|---:|---:|
| ARM Cortex-A9 (kart PS, float) | 84,13 ms | 0,21 | — | **84×** |
| **FPGA** (kart PL, `T_cekirdek`) | **36,578 ms** | **0,015** | **1,0004** | **36,7×** |
| Dizüstü CPU (`bench_kernel` float, **tek iş parçacığı**) | 3,273 ms | 0,19 | — | 3,3× |
| **GPU FP32** (RTX 4060 Laptop) | **0,997 ms** | 0,979 | **20** | 1× |

p=1'de GPU FPGA'dan **39,6×** hızlı (0,515 / 20,385 ms). Kaynaklar:
[G32-2](measurements/gpu-ayni-algoritma_20260930_14a59ee_seriG32-2_fp32_p2.json),
[kart p2](measurements/kart-gecikme_20260927_201475a_n16_p2.json),
[ARM/CPU](measurements/adil-cpu-tabani_20260921_c504294.json).

**Ne gösteriyor**:
* **Hızda FPGA açık ara kaybediyor**: aynı algoritma GPU'da 36,7×, dizüstü
  CPU'nun tek iş parçacığında bile 11,2× daha hızlı. Beklenen buydu (§7).
* **Belirlenimcilikte FPGA açık ara önde — artık ölçülmüş**: FPGA'nın p99'u
  medyanının %0,04 üstünde; GPU'nun p99'u medyanının **20 katı**, en kötü
  koşumu 126,6 ms — **FPGA'nın en kötüsünden (36,6 ms) 3,5× uzun** (tek
  koşum, 131.012'nin maksimumu; WSL + ekranı süren dizüstü GPU'su —
  genelleme yapılmaz). [neden-fpga §2.3](neden-fpga.md)'ün argümanı veriyle.
* **GPU süresi hesap değil başlatma bağlı**: FP64, FP32'den yalnız %9–14
  yavaş (tüketici GPU'da FP64 verimi FP32'nin 1/64'ü) — ~40 çekirdek
  başlatmasının ve konak senkronunun gecikmesi baskın.
* **Aynı GPU'da Aer 30× yavaş** (29,94 vs 0,997 ms): n=16'da süreyi cihaz
  değil **algoritma ve kütüphane ek yükü** belirliyor — hata #5'in GPU'daki
  karşılığı.

⚠️ **Sınırlar**: (a) kapsamlar aynı değil — FPGA Python yoklamasıyla (δ ≈
21,5 µs kötümser), GPU senkronlu `perf_counter`, `bench_kernel` C++ içinden;
(b) dizüstü CPU tabanı **tek iş parçacığı** — çok iş parçacıklı sürümü
ölçülmedi; (c) tek problem, n=16; (d) **hiçbir seride plato oturmadı**
(±%0,5); katman 2'de ilk 50 koşumdan son 60 sn'ye süre %60–80 uzadı (GPU
saati seri içinde 1470–2085 MHz arasında gezdi); (e) B-CPU serisinin başında
GPU 79 °C / 2085 MHz / 17,5 W okundu — bir CPU serisi sırasında GPU'yu
başka bir süreç kullanıyordu, kaynağı bilinmiyor.

**Ön kayıtlı beklentiler**:

| # | Beklenti | Sonuç |
|---|---|---|
| A1 ⚠️ | Aer CPU/GPU oranı 1–3× | ✅ 1,21× / 1,26× |
| A2 ⚠️ | GPU yavaşlaması CPU'dan büyük; GPU platosu oturmayabilir | ◐ p=1'de evet (+%13 vs −%4), p=2'de eşit (+%13 / +%13); plato **iki cihazda da** oturmadı |
| A3 | p=1/p=2 oranı GPU'da daha büyük | ❌ medyanla tutmadı (GPU 0,595 < CPU 0,619); son 60 sn ile tutuyor (0,608 > 0,551) |
| A4 | GPU kuyruğu (p99/medyan) daha uzun | ✅ p=2 5,5 vs 2,3; p=1 11,3 vs 7,8 |
| A5 | Son koşum ilk koşumla bit bit aynı | ✅ 8/8 seri |
| T1 ⚠️ | En kötü p99 T=16'da | ✅ 249,7 ms |
| T2 | Medyan U biçimli, en iyi T ∈ {4, 6, 8} | ◐ en iyi T=4, ama eğri U değil (T=8 T=10'dan kötü) |
| T3 | Seçilen T ≤ 10 | ✅ T=4 |
| G1 | FP32 p=2 ≤ 1 ms, FPGA'dan ≥ 36× | ✅ **kıl payı**: 0,997 ms, 36,7× — son 60 sn medyanıyla (1,10 ms) tutmazdı |
| G2 | FP32 p=2 dizüstü CPU float'tan hızlı | ✅ 3,3× |
| G3 | FP64/FP32 < 2 | ✅ 1,09 (p=2) / 1,14 (p=1) |
| G4 | FP32 ≥ H; FP64 belirgin iyi değil | ✅ ikisi de 0,999999897 (p=2) |

### 6.2 GPU tabanı — ENERJİ (2026-10-03, 6B T068, protokol v1.1)

Protokol: [gpu-enerji-protokolu v1.1](measurements/gpu-enerji-protokolu.md)
(🔒 `8b4e393`). Batarya delta yöntemi (19 Eyl CPU ölçümüyle aynı alet ve hesap),
**tüm dizüstü kapsamı**; her seri [boş 180 sn] → [yük 180 sn]. Koşullar: fişten
çıkık (pil %85,8 → %48,3), parlaklık %0 (beyan), tek ekran, pilde "En iyi
performans", ekran/uyku engeli ve WSL ölçüm boyunca açık, git `f15dd47` (temiz),
p=2. Dört iş yükünün doğrulaması geçti; kaydedici her yük penceresinde gerçek
kipte denetlendi. Kayıtlar: `enerji-batarya_20261003_f15dd47_E{1..4}.json`,
koşullar [enerji-kosullar](measurements/enerji-kosullar_20261003_f15dd47.json).

⛔ Aynı gün 13:59'daki ilk koşu **geçersiz** (çalıştırıcı yük penceresine sahte
kaydedici bağladı — [hatalar #12](hatalar-ve-duzeltmeler.md)); dosyaları repoya
girmedi.

| Seri | İş yükü (katman) | P boş / yük | ΔP | Koşum | **J/koşum (A)** | B ile | A/B sapma boş/yük | Durum |
|---|---|---:|---:|---:|---:|---:|---|---|
| E1 | Aer CPU, T=4 (1) | 24,93 / 32,93 W | 8,00 W | 5.917 | **0,243** | 0,290 | %4,8 / %7,6 | ✅ geçerli |
| E2 | Aer GPU (1) | 24,37 / 34,62 W | 10,25 W | 6.522 | 0,282 | 0,334 | %8,2 / **%10,5** | ⚠️ güvenilmez |
| E3 | Aynı algoritma, GPU FP32 (2) | 24,81 / 43,07 W | 18,26 W | 257.768 | 0,0127 | 0,0142 | **%11,1 / %10,9** | ⚠️ güvenilmez |
| E4 | Aynı algoritma, CPU float, tek iş parçacığı (2) | 26,57 / 33,77 W | 7,20 W | 59.408 | **0,0217** | 0,0262 | %7,9 / %9,8 | ✅ geçerli (sınırda) |

**Kural (protokol §6)**: A/B sapması %10'u aşan seri raporlanır ama **kıyasa
girmez** → katman 1'in (E2/E1) ve katman 2'nin (E3/E4) **resmi kıyası
kurulamaz**. Kullanıcı kararı (3 Eki): yeniden koşulmaz, protokol olduğu gibi
uygulanır.

**Bilgi olarak** (güvenilmez işaretli seriler dahil; B yöntemiyle de **yön
aynı**):
* Aynı algoritmada GPU koşum başına tek iş parçacıklı CPU'dan ~1,7× az enerji
  harcıyor (A 1,71×, B 1,85×) — 2,5× daha fazla ek güç çekip 4,3× daha çok
  koşum yaparak.
* Aer içinde GPU ~1,1× hızlı ama koşum başına ~%16 **daha fazla** enerji.
* **A/B ayrışması sistematik**: 8 pencerenin 8'inde B (kapasite farkı) A'dan
  (güç integrali) %5–12 büyük — 19 Eyl'de %3,6/%0,9 idi. Nedeni bilinmiyor
  (pil göstergesi?); A manşettir (protokol §5), B duyarlılık olarak verilir.

**Ön kayıtlı beklentiler**:

| # | Beklenti | Sonuç |
|---|---|---|
| N1 | E3 < 0,1 J/koşum | ◐ 0,0127 J — ama E3 güvenilmez |
| N2 | E3, E1 ve E2'den ≥ 10× az | ◐ 19× / 22× — E3 güvenilmez; ⚠️ ayrıca **katmanlar arası** bir kıyas, protokol §7 bunu yasaklıyor (protokol iç çelişkisi) → bilgi, sonuç değil |
| N3 | E2/E1 0,5–2 | ◌ 1,16 — E2 güvenilmez, **değerlendirilemez** |
| N4 | E3 < E4 | ◌ 1,71× az — E3 güvenilmez, **değerlendirilemez** |
| N5 | Pilde GPU verimi prizdekinin < %80'i | ❌ **ters**: pilde 3,5× yüksek (⚠️ kör değildi — geçersiz koşuda görülmüştü) |
| N6 | Bütün pencerelerde A/B ≤ %10 | ❌ 3 pencere aştı |

⚠️ **Açık gözlem — pilde prizdekinden hızlı** (iki koşuda tekrarlandı): aynı
iş yüklerinin pildeki medyanları T067'nin prizdeki değerlerinden kısa —
GPU aynı algoritma **0,555** vs 0,997 ms, Aer CPU 27,96 vs 36,23 ms, Aer GPU
25,73 vs 29,94 ms, `bench_kernel` 2,91 vs 3,273 ms. Güç planı iki ölçümde de
aynı ("Yüksek performans" + "En iyi performans"); T067'de GPU ölçüm başında
75 °C, bugün 58 °C. **Nedeni bilinmiyor.** §6.1'in "GPU FPGA'dan 36,7× hızlı"
değeri T067'ye dayanır — prizde, soğuk GPU'yla kısa bir kontrol ölçümü
açıklığa kavuşturur (açık iş).

### 6.3 Kart enerjisi — ölçüm aletinin kalibrasyonu (T048, 7–8 Eki)

Bu bölüm, ölçümden önce zorunlu olan alet kalibrasyonunun (SC-005: bilinen
yükte sapma < %5) sonuçlarıdır. **Ölçümün kendisi §6.4'te** (8 Eki).
Protokol: [kart-enerji-protokolu v1.1](measurements/kart-enerji-protokolu.md)
(§11: kartın 3,3 V'u + 200 Ω ∥ 220 Ω ağı). Alet: INA219 modülü (HW-831B,
R100 şönt), kartın kendi PS'inden EMIO I2C ile okunuyor; 30 sn, 5 Hz, 150 örnek.
Referans: multimetreyle R (ağ yalıtılmışken) ve V (yük altında).

| | Durum | R | V | Gerçek akım (V/R) | INA219 | Oran | Güç sapması |
|---|---|---:|---:|---:|---:|---:|---:|
| [K1](measurements/kalibrasyon_20261006_fd100e5_K1.json) | ilk kurulum | 105,35 Ω | 3,25 V | 30,85 mA | 40,20 mA | 1,303 | **%30,2 ❌** |
| [K2](measurements/kalibrasyon_20261006_51aa2c0_K2.json) | bastırarak yeniden oturtma | 105,35 Ω | 3,28 V | 31,13 mA | 40,45 mA | 1,299 | **%29,3 ❌** |
| [K3](measurements/kalibrasyon_20261007_0050434_K3.json) | VIN+/VIN− yeniden lehimlendi | 104,7 Ω | 3,28 V | 31,33 mA | 40,41 mA | 1,290 | **%28,8 ❌** |

- **Gerilim kanalı doğru**: INA219 ile multimetre arasında −%0,06 / −%0,49 /
  −%0,12.
- **Teşhis** ([kayıt](measurements/ina219-teshis_20261006_51aa2c0.txt),
  3 dk canlı okuma): yük takılı 40,4 mA (kararlı); yük çıkarılınca **−0,1 mA**
  → şöntten başka yere akım yok; yükte gerilim 3,300 → 3,264 V (beslenme
  yolunda ~1 Ω); pinlere bastırınca okuma zıplıyor.
- **Multimetreyle** (200 mV): R100'ün uçlarında 1,5–1,6 mV (beklenen 3,1 mV —
  **açıklanamadı**); VIN+ ↔ VIN− pinleri arasında 30,3 / 5,4 mV (prob temasıyla
  oynadı).
- **Kısa devre kontrolü** (yeniden lehim sonrası, modül serbestken): VCC–GND,
  VIN±–GND, VIN±–VCC, SDA–VIN− açık; SCL/SDA–VCC 9,98 / 9,99 kΩ; çip diyotları
  433 / 625 / 622 mV.

**Sonuç**: Modül akımı **sabit ~1,30 kat** fazla okuyor — oturtma ve yeniden
lehimden bağımsız. Sabit kazanç hatası: INA219 şönt yerine ~0,13 Ω görüyor
gibi ([hatalar #14](hatalar-ve-duzeltmeler.md)). Kalibrasyon geçmediği için
**enerji ölçümü yapılmadı**. Kullanıcı kararı (8 Eki): etkin şönt direnciyle
düzeltme — [protokol v1.2 §12](measurements/kart-enerji-protokolu.md) (🔒 `19eb1af`):
katsayı yeni bir ölçümden çıkarıldı, iki farklı yükte bağımsız doğrulandı:

| | Yük | Gerçek akım | Nominal okuma / gerçek | Sonuç |
|---|---|---:|---:|---|
| [K4](measurements/kalibrasyon_20261007_dbb3884_K4.json) katsayı | 200 ∥ 220 (104,7 Ω, 3,28 V) | 31,33 mA | 1,2896 | **R_etkin = 0,12896 Ω**, 3 × 30 sn yayılım %0,000 (kararlı) |
| [K5](measurements/kalibrasyon_20261007_dbb3884_K5.json) doğrulama | 200 ∥ 220 ∥ 1k (94,5 Ω, 3,27 V) | 34,60 mA | 1,2892 | sapma **%0,03** ✅ |
| [K6](measurements/kalibrasyon_20261007_dbb3884_K6.json) doğrulama | 200 (197 Ω, 3,29 V) | 16,70 mA | 1,2874 | sapma **%0,23** ✅ |

Ön kayıtlı V1–V4'ün dördü de tuttu (V2 kör değildi). `measure_energy`'nin
denetimi üç kaydı kabul etti. **Alet, R_etkin ile kalibre** — en büyük
doğrulama sapması %0,23. ⚠️ Doğrulama **16,7–34,6 mA** aralığında; kartın
ölçümü 0,2–0,8 A'de olacak — orantılılık bu aralıkta sınandı (oran %0,17
içinde sabit), ölçüm akımına taşıma **varsayımdır** (beyan edildi). K4'ün
çözünürlüğü INA219'un 10 µV LSB'siyle sınırlı (~%0,25).

### 6.4 Kart enerjisi — ÖLÇÜLDÜ (2026-10-08, T049–T050, protokol v1.3)

Protokol: [kart-enerji-protokolu v1.3](measurements/kart-enerji-protokolu.md)
(🔒 `47b15b1`; alet §6.3'teki gibi R_etkin 0,12896 Ω, doğrulamanın en büyük
sapması %0,23). Kayıt:
[kart-enerji_20261008_47b15b1](measurements/kart-enerji_20261008_47b15b1.json)
(+ `.ornekler.csv`, günlük `.txt`, P2 ikilisinin
[derleme kaydı](measurements/kart-enerji_20261008_47b15b1.arm-derleme.txt)).

**Kapsam: kartın 5 V girişi.** Ölçüm noktası JP5: REG pini → INA219 → orta
pin. 12 V → 5 V giriş regülatörü ve adaptörün kaybı **hariç** (§13 Δ2;
12 V'taki güce çevrilmez). Koşullar: micro-USB çıkarılmış, Ethernet bağlı,
bitstream `qir_20260920_d350605`, FCLK0 100 MHz (baş/son), INA219 `0x17FF`
(baş/son), 5 Hz; her seri [boş 170 sn] → [yük 170 sn], sıra F2, P2, F2, P2.
Kör ön denetim geçti (kart girişi 4,92 V; akım/güç gösterilmedi). Ölçüm
boyunca kart girişinin en düşük gerilimi **4,888 V** (sınır 4,6 V), en büyük
akım 0,418 A. F2'de her koşum C-sim bit deseniyle bit bit aynı; P2'de
`beklenen_deger` −3950,990722656. **Dört seri de geçerli.**

| Seri | P boş | P yük | ΔP (± SE) | N (ısınma dahil) | t_yük / N | **E / koşum** | Nominal 0,1 Ω ile |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 F2 (PL) | 1,4481 W | 1,7943 W | 0,3462 W (± 1,2 mW) | 3.435 | 49,55 ms | **0,01716 J** | 0,02213 J |
| 1 P2 (ARM) | 1,4451 W | 1,6337 W | 0,1886 W (± 0,4 mW) | 2.012 | 84,64 ms | **0,01597 J** | 0,02059 J |
| 2 F2 (PL) | 1,4454 W | 1,7923 W | 0,3469 W (± 1,1 mW) | 3.444 | 49,42 ms | **0,01714 J** | 0,02211 J |
| 3 P2 (ARM) | 1,4455 W | 1,6109 W | 0,1654 W (± 0,2 mW) | 2.026 | 84,07 ms | **0,01390 J** | 0,01793 J |
| **F2 ort.** | | | 0,347 W | | 49,5 ms | **0,01715 J** (tekrarlar %0,08) | |
| **P2 ort.** | | | 0,177 W | | 84,4 ms | **0,01493 J** (tekrarlar **%13,8**) | |

SE gösterge niteliğindedir (ardışık örnekler ilintili). Nominal sütun yalnız
bilgi (§12); manşet R_etkin ile.

- **Boştaki güç** (bitstream yüklü, çekirdek boşta): **1,446 W**, dört
  pencerede 3 mW içinde.
- **E(P2) / E(F2) = 0,87** (seri çiftleri 0,93 / 0,81).
- F2 sırasında `T_cekirdek` medyanı **36,578 / 36,578 ms** — REG beslemesinde
  gecikme USB'dekiyle aynı.

**Manşet (ön kayıtlı yöntem, delta)**: hesabı PS'ten PL'e taşımak koşumu
hızlandırıyor (çekirdek 2,30×; bu ölçümdeki tam çağrı düzeyinde 84,4 / 49,5 ms
= **1,70×**) ama **koşum başına ek enerjiyi düşürmüyor**: PL yolu ARM'dan
**~%15 fazla** harcıyor. Neden: PL yolunun ek gücü ARM'ınkinin ~2 katı
(0,347 W'a karşı 0,177 W) ve 1,70×'lik hız bunu karşılamıyor.

**Bilgi — ön kayıtlı DEĞİL, türetilmiş**: kartın boştaki gücü de koşumlara
paylaştırılırsa (P̄_yük × t / N) koşum başına **toplam** enerji F2 **0,089 J**,
P2 **0,137 J** → PL yolu **1,54× az**. Kart başka iş yapmıyorsa boştaki güç
zaten ödenir; bu bakış da anlamlıdır ama manşet değildir.

**Sınırlar (beyan)**:
- **F2 ve P2'nin işi eşit değil** (protokol §5'te böyleydi): F2 **tam çağrı**
  — ARM'da kodlama + 1.095 yazma + koşum + okuma (49,5 ms'in 36,6 ms'i
  çekirdek); P2 yalnız çekirdek döngüsü (girdi bir kez hazırlanır).
  Asimetri **F2'nin aleyhine**. PL'nin kendi ek gücü ayrıca ölçülemiyor
  (raylar ayrı değil, §10).
- Kapsam kartın 5 V girişi (giriş regülatörü ve adaptör hariç).
- R_etkin 16,7–34,6 mA'de doğrulandı, ölçüm 0,29–0,42 A'de (orantılılık
  varsayımı, §12).
- Öz-ölçüm: örnekleyici kartın ARM'ında koşar; delta'da sadeleşir, P2'de
  ARM'ı iş yüküyle paylaşır (§3).
- **P2 tekrarları farklı seviyede**: her yük penceresi kendi içinde kararlı
  (17 sn dilimler 1,632–1,638 W ve 1,610–1,613 W), ama seviyeler 23 mW farklı;
  ARM medyanı 84,56 / 84,00 ms. **Nedeni bilinmiyor** (çekirdek ataması?
  bellek yerleşimi? — doğrulanmadı). Örnek ayıklanmadı (§7).
- P2 ikilisi **21 Eyl kaynaklarından** derlendi (`34eb9a8` `hls/src` +
  `--saniye`'li bench sürücüsü). Bugünkü kaynaklarla float `beklenen_deger`
  −3950,989990234 çıkıyor: 6C'nin (`29b253c`) trig tablosu değişikliği float
  yolunun son basamaklarını değiştirmiş; sabit noktalı W=18 yolu (bitstream)
  iki tabloda bit bit aynı, iş miktarı aynı. Dizüstü/GPU float serileri
  (30 Eyl sonrası) −3950,989990234 kullanır.

**Dizüstüyle (bilgi — aynı yöntem, farklı alet ve kapsam)**: kartın 5 V
girişi ↔ pildeki dizüstünün tamamı. Aynı algoritma, koşum başına ek enerji:
kart F2 0,0172 J, kart P2 0,0149 J, dizüstü CPU tek iş parçacığı 0,0217 J
(§6.2), dizüstü GPU 0,0127 J (⚠️ güvenilmez). Hızda sıra tersine: dizüstü CPU
F2'den 11,2× hızlı. Zarf: kart 5 V girişinde boşta 1,45 W / F2 yükünde
1,79 W; dizüstü boşta ~25 W, GPU yükünde 43 W (§6.2).

**Ön kayıtlı beklentiler (§8 ve v1.3)**:

| # | Beklenti | Sonuç |
|---|---|---|
| B1 | Boştaki toplam güç 1,5–4,0 W | ❌ **1,446 W** — az farkla altında; kapsam v1.3'te daraldı (giriş regülatörü hariç), aralık önceden **değiştirilmedi** |
| B2 | F2'de ΔP ≤ 1,0 W | ✅ 0,347 W |
| B3 | F2 E/koşum ≤ 0,0217 J (dizüstü CPU) | ✅ 0,01715 J — kapsamlar farklı |
| B4 | E(P2) / E(F2) ≥ 1,5 | ❌ **0,87** — PL yolu koşum başına ek enerjide %15 fazla |
| B5 | Kalibrasyon sapması < %2 | ◐ K1–K3 (v1.0/v1.1) ~%30 ❌; v1.2 düzeltmesiyle doğrulama %0,23 (§6.3) |
| B6 | F2 `T_cekirdek` medyanı 36,578 ms ± %0,5 | ✅ 36,578 / 36,578 ms |
| B7 | İki tekrarın E/koşum'u birbirinin %10'u içinde | ◐ F2 %0,08 ✅; P2 **%13,8** ❌ |

---

## 7. NE İDDİA EDİLEBİLİR, NE EDİLEMEZ

**Edilebilir** (hepsi ölçüldü):

- 16 kübitlik statevector **tamamen çip içinde** tutulur (BRAM %66,8, DDR yok).
- Fidelity **≥ 0,99997**, dört konfigürasyonda, Qiskit Aer altın referansına karşı.
- Tasarım **100 MHz'de yerleşir ve zamanlamayı tutturur** (post-route 9,122 ns).
- Kaynak kullanımı **implementasyon sonrası** ölçülmüştür, HLS tahmini değildir.
- RTL, C ile **eşdeğerdir** (cosim PASS, n=8 **ve n=16**); n=16'da çıkış portu
  bit bit aynı — ama tek uyaran ve yalnızca çıkış portu üzerinden (bkz. §2).
- ~~Q1.17, H eşiğini geçen **en dar** sabit nokta formatıdır.~~ ⛔ **27 Eyl
  düştü** (§2.2): çekirdekte Q1.15 de H'yi geçiyor (0,999656). Yerine:
  *"Genlik genişliği ölçülmüş bir maliyet/doğruluk eğrisi olan serbest bir
  tasarım parametresidir; 16→24 bitte fidelity 0,99966→0,9999999, BRAM
  169→238 blok (csynth), çevrim sayısı sabit."*
- ✅ **Emülatör kartta çalışıyor ve doğrulandı** (27 Eyl): 20 izdüşüm, p=1 ve
  p=2, C modeliyle bit bit aynı; belirlenimci ve durumsuz (§2.1).
- ✅ **Kartta ölçülen gecikme** (27 Eyl): p=2 `T_cekirdek` **36,578 ms**
  (IQR 0,015), p=1 **20,385 ms**; sentez modelinin ~%2 altında (§5.1).
- ✅ **PS↔PL hızlanması 2,30×** — iki taraf da kartta ölçüldü (ARM 84,13 ms,
  FPGA 36,578 ms). **Daima tabanıyla** yazılır: *"kart üstü ARM Cortex-A9'a
  karşı"*.
- ✅ **GPU tabanı ölçüldü** (30 Eyl, §6.1): aynı algoritma GPU'da 0,997 ms
  (FPGA'dan 36,7× hızlı); FPGA'nın gecikmesi belirlenimci (p99/medyan
  1,0004), GPU'nunki değil (20). Aer içinde GPU CPU'dan yalnız 1,2× hızlı.
  ⚠️ Pilde aynı GPU iş yükü 0,555 ms ölçüldü (3 Eki, §6.2) — prizdeki değerin
  nedeni açıklanana kadar 36,7× **prizdeki T067 koşullarına** aittir.
- ✅ **Dizüstü enerjisi ölçüldü** (3 Eki, §6.2, tüm dizüstü kapsamı, pilde):
  Aer CPU 0,243 J/koşum, aynı algoritma CPU tek iş parçacığı **0,0217 J/koşum**
  (ikisi de geçerli). GPU serileri (0,282 / 0,0127 J) **güvenilmez** işaretli
  (A/B > %10) — yalnız bilgi olarak, kıyas kurulmadan yazılır.
- ✅ **Optimize edici döngüsü ölçüldü** (6D, 3 Eki, §5.2): referansın
  ölçeklemesiyle QAOA rastgele düzeyinde (P_opt düzgünün 0,62×'i); γ/s
  normalizasyonu P_opt'u 121× artırıyor; p=1'de normalize **sabit açı** tek
  çağrıyla (türetilmiş 37 ms) soğuk COBYLA'dan iyi. Sıcak başlangıç çağrıyı
  en fazla %26 azaltıyor.
- ✅ **Kart enerjisi ölçüldü** (8 Eki, §6.4): kartın 5 V girişi boşta
  **1,45 W**, F2 yükünde **1,79 W**; koşum başına ek enerji F2 (PL)
  **0,0172 J**, P2 (ARM) **0,0149 J**. **Daima kapsamıyla** yazılır:
  *"kartın 5 V girişi, giriş regülatörü hariç"*.

**EDİLEMEZ**:

- ❌ **Genel bir hızlanma iddiası.** Geçerli tek hızlanma PS↔PL 2,30×'tir;
  aynı çekirdek dizüstü CPU'da FPGA'dan **11,2× hızlı** (3,273 ms vs
  36,578 ms). "FPGA hızlandırıyor" cümlesi tabansız kurulamaz.
- ❌ **"PL'e taşımak enerji kazandırır"** — koşum başına ek enerjide PL yolu
  ARM'dan **%15 fazla** harcıyor (E(P2)/E(F2) = 0,87, §6.4; ön kayıtlı B4
  tutmadı). Yazılabilecek olan: *"PL yolu 1,70× (tam çağrı) / 2,30×
  (çekirdek) hızlı, ek gücü ~2× yüksek; koşum başına ek enerji ARM'la aynı
  mertebede. Boştaki güç dahil edilirse koşum başına toplam enerji 1,54× az
  (ön kayıtlı değil)."* "Donanım hızlandırmalı" ifadesi enerji verimliliği
  ima etmez.
- ⚠️ **Dizüstü ↔ kart enerji kıyası** — iki taraf da ölçüldü ama kapsam
  (pildeki dizüstünün tamamı ↔ kartın 5 V girişi) ve alet farklı; yön bilgi
  olarak yazılır: koşum başına ek enerji kartta (F2 0,0172 J) dizüstü CPU tek
  iş parçacığından (0,0217 J) az — ama dizüstü 11,2× hızlı. 19 Eyl'in 0,644 J'si
  farklı ortamdır, kıyasa girmez.
- ⛔ **"GPU daha verimli" ya da "GPU daha verimsiz"** — GPU serileri güvenilmez
  işaretli (§6.2); yön bilgi olarak yazılabilir, sonuç olarak yazılamaz.
- ❌ **Rota optimizasyonunda herhangi bir hızlanma.** Kaba kuvvet aynı makinede
  **43,2 µs**'de kesin sonucu veriyor; QAOA yolu 3,69 s ve doğru olma olasılığı
  2,4e-05 — **~85.000× kaba kuvvet lehine**, ölçüldü
  ([kaba-kuvvet-kiyas](measurements/kaba-kuvvet-kiyas_20260921_c504294.json)).
  Bu yapısaldır ve donanımla ilgisizdir; ayrıntı: [neden-fpga.md](neden-fpga.md).
  ⚠️ **3 Eki**: 2,4e-05 referansın ölçeklemesinin ürünü (§5.2, hatalar #13);
  normalize edilince P_opt ~1e-3 (p=2) — süre farkı ve sonuç (kaba kuvvet
  kesin ve ~85.000× hızlı) **değişmez**.
- ❌ **"FPGA GPU'dan hızlı" — ölçümle yanlış** (30 Eyl, §6.1): aynı algoritma
  RTX 4060 Laptop'ta **0,997 ms**, FPGA'dan **36,7×** hızlı. Yazılabilecek
  olan: *"GPU hızda 36,7× önde; FPGA belirlenimcilikte önde (p99/medyan
  1,0004'e karşı 20)"* — ikisi birlikte, tabanlarıyla.
- ⚠️ FPGA'nın savunması **dağıtım zarfı** (konaksız), hız değil — kartın
  5 V girişi boşta 1,45 W, yükte 1,79 W ölçüldü (§6.4, giriş regülatörü
  hariç); GPU iş yükü altında dizüstünün tamamı **43 W** çekti (§6.2; GPU'nun
  kendi payı ayrıca ölçülmedi).
- ❌ **Aer rakamlarını FPGA'yla kıyaslamak** — Aer katmanı (§6.1) yalnız
  "Aer içinde GPU/CPU oranı" (1,2×) için geçerli.
- ⚠️ **n=16 RTL eşdeğerliği kısmen** — çıkış portu bit bit doğrulandı, ancak
  65536 genliğin tek tek eşitliği ve birden fazla uyaran gösterilmedi.

### 7.1 Kapsam sınırları (T057)

Her sınır raporda ilgili sonucun yanında yazılır.

**(a) Son durumun fazları donanımda gözlenmedi.** Kart da cosim de yalnız
`beklenen_deger`'i verir: `Σ p_i·E_i / Σ p_i`, `p_i = |ψ_i|²`. Bu sayı son
durumun fazlarına bağlı değildir.

> ⛔ **Düzeltme (22 Ara)**: Faz 5 planı *"faz ekseni n=8 cosim PASS'inden
> gelir"* diyordu. **Yanlış**: cosim, RTL'in yalnız bu çıkış portunu C ile
> karşılaştırır (§2). `tb_kernel.cpp`'nin fidelity'si yazılım `sv[]`'sinden
> hesaplanır.

Elde olan kanıt:
- **C modeli ↔ Qiskit**: fidelity karmaşık iç çarpımdır, fazları görür
  (0,99998, n=16).
- **RTL ve kart, dolaylı**: her maliyet katmanını bir karıştırıcı izler ve
  karıştırıcı fazları büyüklüklere çevirir. Ara fazlardaki bir hata genel
  olarak 20 izdüşümü bozardı; bozmadı.
- **Kapsanmayan**: yalnız son karıştırıcının çıkışındaki fazlar. Çekirdeğin
  çıktısını etkilemezler.

**(b) Kartın genlik fidelity'si devralınan çıkarımdır, ölçüm değil.** Zincir:
Qiskit ↔ C modeli (fidelity ölçüldü) → C modeli ↔ kart (20 izdüşüm bit bit).
*"Kartın fidelity'si 0,99998 ölçüldü"* yazılmaz.

**(c) Ölçümler sistem düzeyindedir, bileşen düzeyinde değil.** Kart enerjisi
5 V girişinin tamamıdır, dizüstü enerjisi pildeki makinenin tamamıdır.
PL'nin, ARM'ın ya da GPU'nun **kendi** payı ayrılmadı.

**(d) Tek problem, tek kart.** Kart gecikme ve enerji ölçümleri n=16'da tek
referans problemledir (N=5 durak), tek PYNQ-Z2 üzerinde. Gecikmenin girdiden
bağımsızlığı bir kontrol serisiyle görüldü (§5.1); kartlar arası yayılım
bilinmiyor.

---

## 8. Yanlışlanan hipotezler — makalenin en değerli kısmı olabilir

Bu çalışmada **tahmine dayalı altı tasarım kararı ölçümle yanlışlandı**
(5 ve 6: 27 Eyl, genişlik taraması).

| # | Hipotez | Ölçüm | Sonuç |
|---|---|---|---|
| 1 | Mikserde k derleme zamanı sabiti olmalı, yoksa HLS erişimleri serileştirir | Şablon sürüm **45.114 LUT**, paylaşılan birim **2.409 LUT**; bedel yalnızca **+%4 gecikme** | 42.000 LUT boşuna harcanacaktı |
| 2 | Çakışma bankalama ile çözülür → daha çok banka daha iyi | cyclic 2→4→8: II **değişmedi** (3), LUT %84→%86→%90 | Sınır bankalama değil **bellek portu**: RAM_2P→RAM_T2P II'yi 3→2 yaptı, **bedelsiz** |
| 3 | Bankalama analizi işin çoğunu belirler | Bankalama araştırması toplam çalışma süresinin **%0,4'ünü** optimize etmiş | Köşegen maliyet katmanı işin %98'iydi |
| 4 | Tablo varyantları LUT'a sığmıyor (HLS: %182, %166) | Gerçek: **%71** ve **%74** — ikisi de sığıyor | HLS tahminiyle varyant elemek **güvenilmez** |
| 5 | 18 bit, H eşiğini geçen en dar genişlik (sayısal modelden) | Çekirdeğin C-sim'i: **16 bit 0,999656** — geçiyor (6C, 27 Eyl) | Model hatayı ~3,8× fazla tahmin ediyor; format seçimi modelle değil **çekirdekle** yapılmalıydı |
| 6 | 19+ bit BRAM36 kelimesini aşar → BRAM uçurumu; DSP48 18-bit portu → DSP sıçraması | csynth: BRAM 169/187/204/238 (16/18/20/24) — bit başına ~9 blok **düzgün**; DSP 36/36/30/33 | "18 = iki kısıtın kesişimi" anlatısı **düştü**; eğride dirsek yok |

Ayrıca: yerleştirme-yönlendirme **monoton değildir**. Daha az talep eden bir
varyant (#7, #6'nın alt kümesi) daha kötü yerleşti ve zamanlamayı tutturamadı
(10,170 ns), oysa daha agresif olan (#6) tutturdu (9,878 ns).

**Çıkan kural**: *kaynak gerekçesiyle bir varyant elenecekse gerekçe
implementasyondan gelmelidir.* HLS tahmini yalnızca hangi varyantların
ölçülmeye değer olduğunu sıralamaya yarar.

**Ölçümle yanlışlanan varsayımlar ve tutmayan ön kayıtlı beklentiler (3 Eki)**:

| Varsayım / beklenti | Ölçüm | Sonuç |
|---|---|---|
| QAOA'nın düşük optimum olasılığı (2,4e-5) problemin/QAOA'nın özelliği | Normalize γ ile P_opt 121× (§5.2) | Referansın **ölçeklemesinin** ürünü; R'de QAOA rastgele düzeyinde |
| "99 iterasyon" alt problemin sabit bir özelliği | 20 problemde R medyanı 66,5; N'de hepsi 100'lük tavanda | Ayarın ve optimize edicinin özelliği |
| Sıcak başlangıç artımlı yolda "99 → birkaç adım" (sistem-mimarisi §7) | En fazla −%26 (p=1, N); p=2'de sıfır | Ana kaldıraç değil; sabit açı (p=1) ve ölçekleme |
| H1: R'de sonuç tohuma daha duyarlı | Ters (1/20) | R'de bütün tohumlar aynı derecede kötü |
| N5: pilde GPU verimi düşer | Pilde 3,5× **yüksek** (kör değildi) | Nedeni bilinmiyor — prizdeki T067 değerleri sorgulanmalı (§6.2) |

**Kart enerjisi — tutmayan ön kayıtlı beklentiler (8 Eki, §6.4)**:

| Beklenti | Ölçüm | Sonuç |
|---|---|---|
| B4: PL'e taşımak koşum başına enerjiyi ≥ 1,5× azaltır ("PL 2,30× hızlı; ek güç farkı bunu yiyemez") | E(P2)/E(F2) = **0,87** | PL yolunun ek gücü ARM'ınkinin ~2 katı ve hızı (tam çağrıda 1,70×) bunu karşılamıyor. "Hızlı = verimli" varsayımı **artımlı enerjide** tutmadı |
| B1: boştaki toplam güç 1,5–4,0 W | 1,446 W | Kapsam v1.3'te daraldı (giriş regülatörü hariç); beklenti 12 V için yazılmıştı, aralık değiştirilmedi |
| B7: P2 tekrarları %10 içinde | %13,8 | Her pencere kendi içinde kararlı, seviye tekrar arasında değişiyor; neden bilinmiyor |
| B5: kalibrasyon sapması < %2 | K1–K3 ~%30 | Modüle özgü kazanç hatası (hatalar #14); v1.2 etkin şönt düzeltmesiyle %0,23 (§6.3) |

---

## 9. Reddedilen iyileştirme — kayda değer bir denge

#6 (tablo döngüleri PIPELINE II=4) gecikmeyi p=2'de **37,28 → 26,65 ms
(−%28,5)** düşürüyor, dört kaynak da bütçede kalıyor ve **zamanlama tutuyor**.
Yine de **reddedildi**:

| | post-syn → post-route | Marj |
|---|---|---:|
| Kabul edilen tasarım | 9,171 → 9,122 (iyileşti) | **+0,878 ns (%8,8)** |
| #6 | 9,171 → 9,878 (kötüleşti +0,707) | **+0,122 ns (%1,2)** |

Gerekçe: marj 7 kat azalıyor, yönlendirme zamanlamayı **bozuyor** (tıkanıklık
işareti), koşum süresi 3 katına çıkıyor (13→37 dk), ve Faz 5'te eklenecek PS
entegrasyonu + AXI bu marjı tüketir. Hızlanma iddiası zaten yapılamadığı için
kazanç hiçbir kabul ölçütünü değiştirmiyordu.

Karar ölçütü **sayı görülmeden önce** ilan edildi (post-route ≤9,4 ns → kabul,
≥9,7 ns → ret). Ayrıntı:
[ADR 0009](decisions/0009-paralellik-turu-kapatildi.md).

### 9.1 Parite bankalama — kartta ÖLÇÜLMEDİ (13 Ara)

Karıştırıcıyı II=2'den **II=1**'e indiren varyant. csynth'te p=3 için
5.375.327 → **3.769.599** çevrim (1,43×), BRAM ve DSP aynı; C-sim eski yolla bit
bit aynı, n=8 cosim PASS, post-route 9,122 ns. Bitstream üretildi
(`qir_20261213_1fbf5f6`) ama **karta yüklenmedi**.

⛔ Bu belgedeki bütün kart ölçümleri **eski** çekirdeğe (II=2) aittir. Parite
için gecikme ya da enerji yazılamaz; yalnız sentez çevrimi, "sentez" diye
etiketlenerek yazılır. Durum: [ADR 0011](decisions/0011-parite-bankalama.md)
(Önerildi).

---

## 10. Üretilebilirlik

Bütün sayılar yeniden üretilebilir; hiçbiri elle yazılmadı.

```bash
wsl -d Ubuntu -e bash hls/build_and_run.sh        # doğruluk (Vitis gerekmez)
wsl -d Ubuntu -e bash hls/run.sh csynth           # sentez
wsl -d Ubuntu -e bash hls/run.sh impl             # gerçek kaynak + zamanlama
QIR_N=8 wsl -d Ubuntu -e bash hls/run.sh cosim    # RTL eşdeğerliği
```

```bash
.venv\Scripts\python.exe scripts\cpu_reference_time.py
```

Adım adım ve beklenen çıktılarla:
[quickstart.md](../specs/002-fpga-statevector-cekirdegi/quickstart.md).
Ölçüm dosyaları docs/measurements/ altında tarih + git hash + konfigürasyon
damgasıyla saklanır.
