---
description: "Faz 5 görev listesi — Zynq PS + Kartta Koşum"
---

# Tasks: Faz 5 — Zynq PS + Kartta Koşum

**Input**: `specs/003-zynq-ps-kartta-kosum/` altındaki tasarım belgeleri

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md)

## SIRADAKİ

**Hedef (tek cümle)**: Öbek 4, 5 ve 6 kartta bitti (enerji 8 Eki); matris
betiği hazır (T051–T054, 16 Eki). Sıradaki: **priz/pil kontrol ölçümü**
(kullanıcı, ~45 dk) → **T055/T069** resmî matris (`--yaz --kontrol`) + yorum
→ faz kapanışı (T062–T063; T056–T061 22 Ara'da bitti).

**Dokunulacak dosyalar**: `scripts/build_comparison_matrix.py` (yalnız
`--yaz --kontrol` ile koşulur), `docs/olculen-degerler.md` (yorum)

**Bilinen tuzak**: Kart enerjisinin kapsamı **kartın 5 V girişi** (giriş
regülatörü hariç) ve F2 tam çağrı / P2 yalnız çekirdek — matrise bu iki
notla girer. Kart şu an enerji düzeninde (JP5 köprüsü çıkarılmış, INA219
REG→orta). Ayrıntı ve donanım durumu: [SIRADAKI.md](SIRADAKI.md)

**Son güncelleme**: 2026-12-22, kapanış belgeleri T056–T061 yazıldı

Donanım durumu, ölçülmüş değerler ve onaylanan K1/K2/K3 kararları:
[SIRADAKI.md](SIRADAKI.md)

---

**Testler**: Yalnız konak kodlayıcı için test görevi var (madde H-5 şart koşuyor —
kartsız doğrulama kapısı). Kart tarafı "test" değil **ölçüm**dür.

**Organizasyon**: Görevler plan.md'deki **8 iş öbeğinin sırasını korur**.
Öbek 0 → Faz 1, öbek 1–3 → Faz 2 (temel), öbek 4–7 → Faz 3–6 (US1–US4).

## Format: `[ID] [P?] [Story] Açıklama`

- **[P]**: Paralel koşabilir (farklı dosya, tamamlanmamış göreve bağımlı değil)
- **[Story]**: US1/US2/US3/US4 — yalnız kullanıcı hikâyesi fazlarında

## Yol kuralları

- Donanım **kaynağı**: `fpga/` (yeni üst dizin, karar K3)
- Servis tarafı: `agent/`
- Yapıtlar: `artifacts/bitstream/` — git'e girmez
- Ölçümler: `docs/measurements/` — damgalı JSON

---

## ⚠️ Her kart görevinden önce

**Kart şu an kapalı.** Açıldığında DHCP adresi değişebilir — `192.168.1.2`
bir varsayımdır, sabit değil. Seri konsoldan (COM3, 115200 8N1) `hostname -I`
ile doğrulanmadan hiçbir `ssh`/`scp` komutu koşulmaz.

⛔ **Besleme düzenine dokunulmaz**: adaptör + **JP5 = REG**, boot kaynağı
**JP4 = SD**. Enerji ölçümlerinin karşılaştırılabilirliği buna bağlı.

---

## Phase 1: G0 — `.hwh` uyumluluk denemesi (öbek 0) ⚠️ İLK, BLOKLAYICI

**Amaç**: PYNQ 2.5'in Vivado 2025.2 `.hwh`'sini ayrıştırıp ayrıştıramadığını
öğrenmek — yani öbek 4'ün konak kodunun **A yoluna mı B yoluna mı** göre
yazılacağını.

**Neden ilk**: Cevap sonradan öğrenilirse yazılan konak kodu çöpe gider.
Sentez beklemeye gerek yok — `.hwh`, BD çıktı ürünleri üretilirken yazılır.

> 🎁 **KISAYOL (2026-09-19 bulundu)**: Vitis `-flow impl` koşarken kendi blok
> tasarımını kuruyor ve bir `.hwh` bırakıyor. T002'nin üretmeye çalıştığı dosya
> **zaten var** ve kurtarıldı: `artifacts/ip/bd_0_20260917_15931cc.hwh`
> (`VIVADOVERSION 2025.2`, `MODULE qir_kernel`). Karta kopyalayıp `probe_test.py`
> koşmak **5 dakikada** A/B/kısmi cevabını verir — T001–T005'i beklemeden.
> T001–T007 yine yapılır (gerçek BD'de PS ve adres ataması olacak) ama kod hangi
> yola göre yazılacak, bugünden bilinebilir. Bkz. [research.md](research.md) §R1.
>
> ⚠️ Dosya `qir_hls_prj/` altındaydı; orası gitignore'da ve `open_solution -reset`
> onu siliyor. `artifacts/ip/` kopyası kalıcıdır.

- [X] T001 [P] IP paketini Vivado IP deposuna aç: `artifacts/ip/qir_kernel_ip_20260917_15931cc.zip` → `artifacts/ip/repo/qir_kernel_v0_1/`; BD betikleri buraya `set_property ip_repo_paths` ile bakacak
- [X] T002 [P] `fpga/bd/probe_hwh.tcl` yaz — kukla blok tasarım: `processing_system7` (PS preset **elle**, board files yok) + **gerçek `qir_kernel` IP** + `axi_smartconnect` + `proc_sys_reset`. `validate_bd_design` ve `generate_target all` ile `.hwh` üretilir; `launch_runs`/sentez/implementasyon **KOŞULMAZ**
- [X] T003 [P] `fpga/bd/probe_test.py` yaz — boş `ip_dict`'i **başarı saymaz**: `assert len(h.ip_dict) > 0` ve `assert any('qir' in k.lower() for k in h.ip_dict)`; ayrıca her IP'nin `phys_addr` ve `registers` sayısını yazdırır (register haritası da okunabiliyorsa A yolu **gerçekten** açık)
- [X] T004 [P] Kartı aç; JP4=SD ve JP5=REG doğrula, adaptörle besle. Seri konsoldan (COM3, 115200 8N1) `hostname -I` ile **gerçek IP'yi öğren** ve `specs/003-zynq-ps-kartta-kosum/SIRADAKI.md` donanım tablosuna yaz. DONE LED sönükse önce microSD yuvasına bak (bilinen arıza)
- [X] T005 `fpga/bd/probe_hwh.sh` yaz ve koş (`wsl -d Ubuntu -e bash fpga/bd/probe_hwh.sh`) — `LC_ALL=en_US.UTF-8` şart, `/opt/Xilinx/2025.2/Vivado` kullanılır; çıktı `artifacts/bitstream/probe.hwh`
- [X] T006 `probe.hwh` ve `probe_test.py` dosyalarını karta kopyala (T004'teki doğrulanmış IP ile) ve `probe_test.py`'yi koş. `pynq.pl_server.hwh_parser` içe aktarma yolu PYNQ 2.5'te **doğrulanmalı** — farklıysa `python3 -c "import pynq, os; print(os.path.dirname(pynq.__file__))"` ile modül aranır
- [X] T007 Sonucu [research.md](research.md) §R1'e **tarih damgasıyla** işle: A yolu (ip_dict + register'lar okundu), **kısmi başarı** (ip_dict dolu, register'lar boş → taban adres `.hwh`'den, erişim `MMIO` ile) veya B yolu (ayrıştırıcı hata verdi). `plan.md` öbek 0 satırını da güncelle

**Checkpoint**: A mı B mi belli. Bu bilgi olmadan T025 yazılamaz.

---

## Phase 2: Temel (öbek 1, 2, 3) — tüm kullanıcı hikâyelerini bloke eder

**⚠️ KRİTİK**: Bu faz bitmeden hiçbir kullanıcı hikâyesi başlayamaz.

Öbek 1 ve 3 **donanım gerektirmez** (Prensip V) ve G0 beklerken ilerleyebilir.

### Öbek 1 — `fpga/` dizini ve belge güncellemeleri (karar K3)

Yeni üst dizin açmanın bedeli **aynı değişikliğe dahildir**.

- [X] T008 [P] `fpga/README.md` yaz — dizinin kapsamı ve `hls/` ile sınırı: HLS `artifacts/ip/`'te biter, Vivado orada başlar
- [X] T009 [P] `docs/repo-conventions.md` §2 dizin listesine `fpga/` satırı ekle — "Vivado blok tasarım, kısıtlar, elle yazılan RTL (Faz 5)"
- [X] T010 [P] `CLAUDE.md` Depo haritası tablosuna `fpga/` satırı ekle (§2 ile aynı ifade)
- [X] T011 [P] `fpga/rtl/.gitkeep` oluştur — elle yazılacak Verilog için dizin **şimdiden ayrılır**; RTL `hls/` altına konamaz
- [X] T012 [P] `.gitignore`'a Vivado ara çıktılarını ekle: `fpga/bd/*.log`, `fpga/bd/*.jou`, `fpga/bd/vivado_prj/`. `artifacts/bitstream/*` zaten yok sayılıyor (satır 46) — `fpga/` kaynak dizini olarak **commit edilir**

### Öbek 2 — Blok tasarım ve bitstream (EMIO I2C dahil, karar K2)

- [X] T013 `fpga/bd/qir_bd.tcl` yaz — gerçek BD: `processing_system7` **elle preset** (DDR `MT41J256M16 RE-125`, PS ref saat 33,333 MHz, **FCLK0 = 100 MHz**), `qir_kernel` IP, `axi_smartconnect`, `proc_sys_reset`. AXI-Lite taban adresi **`0x43C0_0000` olarak sabitlenir** (B yolunun tek doğruluk kaynağı)
- [X] T014 `fpga/bd/qir_bd.tcl` içine **PS I2C0'ı EMIO ile** dışarı ver (karar K2) — US3 için; şimdi ~10 dk, sonra bir sentez turu artı US1/US2 ölçümlerinin tekrarı demek
- [X] T015 `fpga/bd/qir_constraints.xdc` yaz — EMIO I2C hatlarını PYNQ-Z2 PMOD pinlerine bağla (`PACKAGE_PIN` + `IOSTANDARD LVCMOS33`)
- [X] T016 `fpga/bd/build.sh` yaz — BD → sentez → implementasyon → `write_bitstream` → `.bit`/`.hwh` dosyalarını `artifacts/bitstream/qir_<tarih>_<git-hash>.{bit,hwh}` olarak kopyalar; WNS değerini stdout'a basar
- [X] T017 `wsl -d Ubuntu -e bash fpga/bd/build.sh` koş ve **WNS ≥ 0 doğrula**. ⛔ Zamanlama tutmazsa **FCLK DÜŞÜRÜLMEZ** — faz durur ve neden araştırılır (100 MHz, Faz 2'nin tüm ölçümlerinin dayanağı)
- [X] T018 `artifacts/bitstream/README.md` yaz — `artifacts/ip/README.md` kalıbıyla: SHA-256, üretim komutu, araç sürümü (`Vivado 2025.2`), kaynak git hash, kullanılan IP paketi adı ve **AXI taban adresi**. FR-016 / SC-010 böyle karşılanır

### Öbek 3 — Konak kodlayıcı (**kart olmadan** doğrulanır, Prensip V)

Sözleşme: [contracts/host-encoder.md](contracts/host-encoder.md)

- [X] T019 [P] `agent/encoder.py` — sabit-nokta paketleme: `real_t` Q1.17 (`round(x * 2**17)`, `[-2**17, 2**17-1]` aralığına kırp, `& 0x3FFFF` ile maskele, **işaret genişletmesi yok**); `phase_t` ap_uint<18> TUR cinsinden (`round((açı/(2π)) mod 1 * 2**18) mod 2**18`)
- [X] T020 [P] `agent/encoder.py` — ölçekleme protokolü (madde H-1, H-2, H-6): `S = 1.001 * max(|h|, |J|)` (kenar payı — `AP_SAT` tam `1,0`'ı kırpar), `h' = h/S`, `J' = J/S`, `beklenen_deger = beklenen_deger_ham * S`. `S` her koşumla **kaydedilir**; ham ve ölçekli değerler **ayrı** saklanır
- [X] T021 [P] `agent/encoder.py` — madde H-3: aralık dışı katsayıda **istisna fırlat**, sessizce doyurma. Sessiz kırpma bu fazın en olası gizli hatasıdır
- [X] T022 [P] `agent/encoder.py` — dizi düzeni ([contracts/axi-register-map.md](contracts/axi-register-map.md)): `cost[0..15] = h[k]`, `cost[16..271] = J[a][b]` (`16 + 16*a + b`); `phases[r*272 + 0..15] = phases[r].h[k]`, `phases[r*272 + 16..271] = phases[r].J[a][b]`, `r = 0..2`. `J`'nin yalnız `a < b` üçgeni okunur ama **256 word'ün tamamı yazılır**, kullanılmayanlar sıfırlanır
- [X] T023 [P] `agent/cost_vectors.py` — madde H-7: **sabit tohumlu** RNG ile ≥20 bağımsız `cost` vektörü üret, `[-1, 1)` içinde, `J`'nin yalnız `a < b` üçgeni doldurulur. Hepsi sıfır olan veya birbirinin katı olan vektörler **elenir** — bağımlı vektörler bağımsız kısıt üretmez
- [X] T024 [P] `agent/tests/test_encoder.py` — paketleme (Q1.17 ve TUR sınır değerleri), ölçekleme geri dönüşü, madde H-3 istisnası, dizi düzeni (816 ve 272 word sayıları), `cost` vektörü bağımsızlığı
- [X] T025 G2 kapısı: `python -m pytest agent/tests/test_encoder.py -v` geçsin, ardından C-sim eşdeğerlik kapısı — aynı girdi kodlayıcıdan ve altın referanstan geçirilir, beklenen değerler Faz 2 fidelity bütçesi içinde uyuşur. **Kart hiç gerekmez**

**Checkpoint**: G1 ve G2 geçti. Artık kartta çıkacak her uyuşmazlık
**donanıma izole** — "donanım mı, kodlayıcı mı" belirsizliği yok.

---

## Phase 3: User Story 1 — Çekirdek kartta koşuyor ve çıktısı doğru (P1) 🎯 MVP

**Goal**: Sentezlenmiş çekirdek PYNQ-Z2'de koşuyor ve çıktısı altın referansa
karşı doğrulanmış durumda. Tek başına savunulabilir bir sonuç: *"16 kübitlik
statevector emülatörü FPGA'da çalışıyor ve doğrulandı."*

**Independent Test**: Kart bağlanır, bitstream yüklenir, n=16 p=2 devresi
≥20 `cost` izdüşümüyle koşulur, hepsi C-sim ile birebir tutar. Gecikme veya
enerji ölçümü gerekmez.

**Bağımlılık**: Phase 1 (T007 — A/B yolu kararı) + Phase 2 tamamı.

- [X] T026 [US1] `agent/board.py` — register haritası sabitleri (`xqir_kernel_hw.h`'den birebir): `AP_CTRL 0x0000`, `P 0x0048`, `BEKLENEN_DEGER 0x0050`, `BEKLENEN_DEGER_CTRL 0x0054`, `COS_BETA 0x0020` (3), `SIN_BETA 0x0030` (3), `PHASES 0x1000` (816), `COST 0x2000` (272); MMIO uzunluğu `0x10000`. Eleman adresi: `taban_ofset + 4*n`
- [X] T027 [US1] `agent/board.py` — iki erişim yolu: A (`Overlay`) ve B (`Bitstream(...).download()` + `MMIO(taban, 0x10000)`). **Varsayılan T007'nin sonucuna göre seçilir**, diğeri yedek olarak kalır. Taban adres **sabit** olarak tutulur (`board.AXI_TABAN = 0x43C00000`) ve A yolunda `ip_dict['phys_addr']` ile **çapraz doğrulanır**. ⚠️ Görev metni README'den okumayı söylüyordu; düzyazı ayrıştırmak kırılgan, sözleşme + çalışma zamanı çapraz kontrolü daha sağlam. Uyuşmazlıkta istisna atılır
- [X] T028 [US1] `agent/board.py` — çağrı sırası (maddeler A-1…A-6): `ap_idle` (bit2) **doğrulanır** → `cost`+`phases`+`cos_beta`+`sin_beta`+`p` yazılır (**1.095 yazma**) → `ap_start` (bit0) ← 1 → `ap_done` (bit1) yoklanır (**5 sn zaman aşımı**) → `0x0050` ham 32-bit okunur ve `struct.unpack('<f', ...)` ile yorumlanır (kesme/cast **yok**, bit deseni korunur)
- [X] T029 [US1] `agent/board.py` — zaman aşımı davranışı (madde A-4): `ap_done` 5 sn içinde gelmezse koşum `gecerli=false` işaretlenir ve **hiçbir seride sayılmaz**; kısmî sonuç ölçüm sayılmaz
- [X] T030 [US1] `agent/board.py` — izdüşüm kısa yolu: yalnız `cost` (272 word) yeniden yazılır, `phases`/`cos_beta`/`sin_beta`/`p` yerinde kalır. ⚠️ **Bu kısa yol gecikme ölçümünde KULLANILMAZ** — karıştırılırsa `T_yazma` olduğundan küçük raporlanır
- [X] T031 [US1] `agent/run_board.py` — `--n 16 --p 2 --izdusum 20 --tohum 42`; `cost_vectors.py`'den vektörleri alır, her biri için koşar, C-sim çıktılarıyla karşılaştırır, `IzdusumSerisi` üretir
- [X] T032 [US1] Bitstream'i karta yükle ve **yüklemenin başarılı olduğunu doğrula** (FR-001) — `ap_idle` okunabiliyor ve 1 dönüyor mu. "Yükledim, koşuyordur" varsayımı yetmez. ✅ 2026-09-27: `AP_CTRL=0x04` (ap_idle=1). ⚠️ İlk denemede FCLK koruması **durdurdu**: overlay FCLK0'ı **62,5 MHz** yaptı (`qir_bd.tcl` kristali 33,333, PYNQ-Z2'ninki 50 MHz). `board.py` artık frekansı ayarlayıp doğruluyor
- [X] T033 [US1] G3 koş (p=2): **20 izdüşümün hepsi** kart ↔ C-sim **birebir** tutmalı (SC-003). Biri bile saparsa kapı kapalı — hangi `cost` vektörlerinde saptığı hatayı `h` yoluna mı `J` yoluna mı daralttığını gösterir
- [X] T034 [US1] Belirlenimcilik (SC-002, madde A-5): aynı girdiyle iki ardışık koşum **bit düzeyinde aynı** çıktı vermeli
- [X] T035 [US1] Durumsuzluk (FR-005, madde K-4): kart yeniden başlatılıp çekirdek yeniden yüklendiğinde aynı sonuç alınmalı; önceki koşumun kalıntısı taşınmamalı
- [X] T036 [US1] Sınır davranışı (madde A-3): `p=0` ve `p=4` → çekirdek koşmaz ve `0x0050` **değişmez**. Bu bir hata değil, test edilecek bir davranıştır
- [X] T037 [US1] Aynı doğrulamayı **p=1** için tekrarla — SC-001 hem p=1 hem p=2 için ayrı ayrı doğrulama istiyor
- [X] T038 [US1] `docs/measurements/kart-dogrulama_<tarih>_<git-hash>_n16_p{1,2}.json` yaz — `IzdusumSerisi` alanları: `devre` özeti (tüm izdüşümlerde aynı olmalı), `tohum`, `izdusum_sayisi` (**≥20**), `kosumlar`, `csim_degerleri`, `sapan_izdusumler` (**boş olmalı**), `bitstream_sha256`

**Checkpoint**: US1 tamam ve bağımsız savunulabilir. Ölçüm fazları başlayabilir.

> ✅ **2026-09-27 — US1 KARTTA GEÇTİ.** p=2 ve p=1 için 20/20 izdüşüm C-sim ile **bit bit** aynı; belirlenimcilik (5 ardışık tam çağrı), durumsuzluk (yeniden başlatma), p=0/p=4 sınırı geçti. Koşum boyunca XADC: VCCINT ≥ 1,0151 V (USB beslemede düşüş yok). Kayıt: [kart-dogrulama p2](../../docs/measurements/kart-dogrulama_20260927_67165a7_n16_p2.json), [p1](../../docs/measurements/kart-dogrulama_20260927_67165a7_n16_p1.json)

> ⚠️ **Uyuşmazlık hâlinde**: Bu bir tasarım krizi değil **doğrulama krizidir**.
> Hangisinin doğru olduğu altın referansla belirlenir; fark kapanmadan
> **hiçbir hız/enerji rakamı raporlanmaz**. Sapma deseni yine de neden
> vermezse — ve yalnız o zaman — genlik penceresi varyantı (kapsam **İ**)
> devreye alınır ([research.md](research.md) §R3).

---

## Phase 4: User Story 2 — Gecikme kartta ölçülüyor (P2)

**Goal**: Faz 2'nin 37,28 ms'lik HLS **tahmini**, kartta alınmış gerçek bir
ölçüme dönüşsün.

**Independent Test**: Kartta koşum süresi ≥10 tekrarla ölçülür; medyan ve
yayılım raporlanır. Enerji düzeneği gerekmez.

**Bağımlılık**: US1 (T033 geçmiş olmalı).

- [X] T039 [US2] `docs/measurements/kart-olcum-protokolu.md` yaz ve **dondur** (✅ 2026-09-27: **v1.0 donduruldu**, kullanıcı onayı; onaylanan metin commit `201475a`, blob `fc8c570`) — ⚠️ İLK ÖLÇÜMDEN **ÖNCE** (FR-011, SC-009): koşum sayısı, ısınma turu sayısı, üç kapsamın tanımı, termal plato ölçütü, dışlama kuralları. Sonuca bakıp protokol ayarlanamaz
- [X] T040 [US2] `agent/measure_latency.py` — **üç kapsam ayrı ayrı** (FR-007): `T_cekirdek` (`ap_start` yazımı → `ap_done` görülmesi), `T_yazma` (1.095 register yazımı), `T_uctan_uca` (kodlama + yazma + koşum + okuma). `time.perf_counter()` kullanılır; ayrı zamanlayıcı IP'si yok
- [X] T041 [US2] `agent/measure_latency.py` — `ap_done` yoklama periyodunu ölç ve **kaydet**: yoklama `T_cekirdek`'e üst taraftan hata ekler ve bu hata raporlanmalı
- [X] T042 [US2] `agent/measure_latency.py` — **termal plato doğrulaması** (CPU tarafındaki turbo/plato ayrımının kart karşılığı): ilk N koşum ile son N koşum **ayrı** raporlanır, platonun oturduğu gösterilir, koşum sırası kaydedilir. Isınma/kısılma ardışık koşumları yavaşlatabilir
- [X] T043 [US2] `agent/measure_latency.py` — seri istatistiği: **medyan ve yayılım (IQR) birlikte**; `min`/`max` de saklanır. ⛔ `kosum_sayisi < 10` olan seri **serileştirilmesin, hata versin** (SC-004'ün kod düzeyindeki karşılığı). Tek koşum rakamı hiçbir yere yazılmaz
- [X] T044 [US2] Ölçümleri koş (n=16, p=2 ve p=1, **≥30 tekrar**) → `docs/measurements/kart-gecikme_<tarih>_<git-hash>_n16_p{1,2}.json`; her kapsam için ayrı `OlcumSerisi`. **Ortalama değil dağılım raporlanır**: p50 / p95 / p99 / maks ve jitter (maks−min). FPGA'da jitter **yapısı gereği sıfırdır** (3.728.217 çevrim, her seferinde); CPU ve GPU'da kuyruk vardır. Gerçek zamanlı bir denetim döngüsünde önemli olan en kötü durumdur — ek ölçüm değil, aynı veriden farklı bir tablo (bkz. [neden-fpga.md §2.3](../../docs/neden-fpga.md))
- [X] T045 [US2] HLS tahminiyle karşılaştır (p=2 için **37,28 ms**) ve sapmayı **gizlemeden** kaydet; nedeni araştır, bulunamazsa **bulunamadığı yazılır** (FR-014). `T_yazma`'nın CPU tarafında **karşılığı olmadığı** ayrıca not edilir. 🔵 2026-09-27: **kıyas kaydedildi** — ölçülen modelin altında: p=2 **−70.428 çevrim (−%1,89)**, p=1 **−42.599 (−%2,05)**; katman başına ~27.800, sabit ~14.800 çevrim. ✅ **Neden** (27 Eyl): model HLS raporunun **en kötü durum** gecikmesiydi — `apply_cost_layer` (295.184–598.288) ve `expectation_scaled` (318.289–368.465) değişken; kaynak **üçgen döngüler** (iç tur sayısı dış değişkene bağlı, HLS her turda en kötüsünü varsayıyor; belirlenimci). **RTL simülasyonu** (n=16 cosim, aynı kaynak) çağrıyı **36,5464 ms**'de bitiriyor; kart medyanı 36,5779 → fark 31 µs = ölçüm yükü. Kart RTL'i koşuyor; %2 fark rapor↔RTL arasında. ⬜ Kalan: raporun döngü formülleri katman başına 48.640 kazanç öngörüyor, ölçülen 27.829 — alt döngü çağrı maliyeti eksik sayılıyor olabilir, doğrulanmadı (manşeti değiştirmez). Ayrıntı: olculen-degerler.md §5.1

- [X] T045b [US2] **PS↔PL tabanı — projenin adını belirleyen ölçüm.** Aynı hesabı kartın **kendi ARM'ında** (Cortex-A9, 650 MHz — bu oturumda ölçüldü) koş ve zamanla: `hls/src/qir_kernel.cpp`, `-DQIR_NO_VITIS` ile ARM üzerinde derlenir (C-sim yolunun aynısı). **≥10 tekrar**, T039 protokolünün aynısı, medyan + IQR. Sonuç `docs/measurements/ps-pl-hizlanma_<tarih>_<git-hash>.json`. ✅ ARM tarafı 21 Eyl (84,13 ms); FPGA tarafı 27 Eyl kartta ölçüldü (36,578 ms) → **2,30×** (iki taraf da ölçüm; 21 Eyl'deki 2,26× FPGA tahminiyle hesaplanmıştı)

  **Neden zorunlu**: Faz 2'nin CPU tabanı bir **dizüstü i7**'sidir ve o karşılaştırma *"dizüstüm yerine PYNQ mı alsam"* sorusunu cevaplar — mimari olarak anlamsız bir soru. SoC hızlandırmasında doğru taban, **aynı çipteki PS**'tir: *"çekirdeği PS'ten PL'e taşımak neye değer?"* Bu, `donanım hızlandırmalı` ifadesinin ölçümle desteklenip desteklenmediğini belirleyen **tek** ölçümdür — dizüstü tabanına karşı desteklenmiyor (başabaş, [§18](../../docs/measurements/faz2-sentez.md)).

  ⛔ Sonuç ne çıkarsa çıksın raporlanır ve proje adı ona göre düzeltilir. ARM belirgin şekilde yavaşsa *"donanım hızlandırmalı"* **ölçülmüş** bir ifade olur; değilse isimden **çıkarılır**. Bkz. [neden-fpga.md](../../docs/neden-fpga.md), [CLAUDE.md tez çerçevesi](../../CLAUDE.md).

**Checkpoint**: Gecikme ekseni ölçüldü; US3 olmadan da yayımlanabilir.

---

## Phase 5: User Story 3 — Enerji kartta ölçülüyor (P3)

**Goal**: Bir devre koşumunun joule maliyeti ölçülsün. **Fazın asıl beklenen
sonucu bu eksende** — gecikmede başabaş bekleniyor.

**Independent Test**: Düzenek kalibre edilir, boştaki ve yük altındaki güç
ayrı okunur, koşum başına joule hesaplanır.

**Bağımlılık**: US1 + INA219 (elde) + EMIO I2C (T014'te blok tasarıma girdi).

- [X] T046 [US3] ✅ **8 Eki — JP5 yolu** ([protokol v1.3 §13](../../docs/measurements/kart-enerji-protokolu.md), 🔒 `47b15b1`): REG pini → INA219 VIN+ → VIN− → orta pin (12 V hattı için DC jak klemensleri yoktu); micro-USB çıkarıldı; Δ6 süreklilik denetimi geçti (REG↔VIN+, orta↔VIN− bağlı; USB ve GND'ye açık); kör ön denetim **GEÇTİ** (kart girişi 4,92 V). Kapsam **kartın 5 V girişi** (giriş regülatörü hariç). — Geçmiş: ⏳ **4 Eki: vidalı klemensli DC jak adaptörleri (dişi + erkek) yok — temin bekleniyor.** INA219'u kartın **12 V hattına seri** bağla (standart 0,1 Ω şönt doğru: PYNQ ~0,3 A çeker, ~1,2 mW çözünürlük verir). ⚠️ Adaptörün orijinal kablosu **KESİLMEZ** — namlu jak uzatma kablosu araya alınır, ölçüm bitince çıkarılır. ⛔ JP5=REG ve adaptör beslemesi **değiştirilmez**
- [X] T047 [US3] ✅ **4 Eki, lehim sonrası yeniden doğrulandı**: lehimden sonra `0x40` cevap vermiyordu — multimetre (diyot kademesi) **VCC pininin lehiminin açık** olduğunu gösterdi (GND→SCL/SDA 0,62 V, GND→VCC açık; çip enerjisizdi, hatlar FPGA'nın iç pull-up'larıyla yukarıdaydı). Yeniden lehimlenince `0x40` + `0x399F`; SCL/SDA kartın **etiketlerine göre düz** (XDC: P15 = SCL, P16 = SDA — yorum düzeltildi). Sürücü (`agent/ina219.py`, ham `/dev/i2c-0`) kartta sınandı: `0x17FF` yazılıp geri okundu, 5 Hz örnekleyici çalışıyor. — EMIO I2C yolunu kartta doğrula: özel bitstream yüklüyken I2C veri yolu görünüyor mu (`i2cdetect`), INA219 adresi (varsayılan `0x40`) okunuyor mu. Base overlay'in Pmod IOP'si bizim bitstream'imizde **yok** — bu yüzden EMIO gerekiyordu. ✅ 2026-09-27: `0x40` cevap verdi, yapılandırma yazmacı **`0x399F`** (INA219 açılış değeri) — bitstream'deki pin seçimi (P15/P16), EMIO yolu ve Linux sürücüsü (`/dev/i2c-0`, Cadence @ 0xE0004000) doğrulandı. Önce/sonra: kablolar takılmadan tam tarama boştu. ⚠️ Modülün pin başlığı **lehimsiz** (bastırarak temas): 240 denemede 7 cevap — yol doğru, temas aralıklı. T046'dan önce **lehim şart**. ⚠️ `i2cdetect` **`-r`** ile koşulmalı: sürücü quick write desteklemiyor, bayraksız 0x40 aralığı hiç denenmiyor
- [X] T048 [US3] ✅ **8 Eki — protokol v1.2 ile KALİBRE**: etkin şönt **R_etkin = 0,12896 Ω** ([K4](../../docs/measurements/kalibrasyon_20261007_dbb3884_K4.json), 3 × 30 sn, yayılım %0,000), bağımsız doğrulama [K5](../../docs/measurements/kalibrasyon_20261007_dbb3884_K5.json) %0,03 ve [K6](../../docs/measurements/kalibrasyon_20261007_dbb3884_K6.json) %0,23 (16,7–34,6 mA); V1–V4 tuttu; `measure_energy` denetimi kabul etti. ⚠️ Ölçüm akımında (0,2–0,8 A) doğrulanmadı. — Geçmiş: ❌ **7 Eki: K1 KALDI — sapma %30,2** ([kalibrasyon_20261006_fd100e5_K1](../../docs/measurements/kalibrasyon_20261006_fd100e5_K1.json), protokol v1.1: 3,3 V, 200 Ω ∥ 220 Ω = 105,35 Ω, V = 3,25 V). Gerilim kanalı −%0,06 ✅, akım +%30,3 ❌ (40,2 mA okundu, 30,85 mA bekleniyordu). Teşhis (multimetre, 200 mV): VIN+ ↔ VIN− başlık pinleri arası 30,3 mV, sonra 5,4 mV — **dirençli ve kararsız lehim**; R100'ün kendi uçlarında tutarlı 1,5–1,6 mV. Düzeltme katsayısı UYGULANAMAZ (bağlantı dokunuşla değişiyor). K2 (yalnız bastırarak yeniden oturtma, lehim değişmedi): **%29,3, KALDI** ([K2](../../docs/measurements/kalibrasyon_20261006_51aa2c0_K2.json)). Teşhis kaydı ([ina219-teshis](../../docs/measurements/ina219-teshis_20261006_51aa2c0.txt), 3 dk canlı okuma): yük çıkarılınca −0,1 mA (ek yük YOK); yük takılıyken 40,4 mA sabit (V/R = 31,0 mA) → akım kanalında ~%30 **sabit kazanç hatası**; yükte gerilim 3,300 → 3,264 V (yolda ~1 Ω); pinlere bastırınca okuma zıplıyor (gerilim bir an 0,17 V). Sonuç: lehim (VIN+/VIN−, belki R100'ün kendi lehimleri) kazanç hatası yaratıyor ve mekanik olarak kararsız; düzeltme katsayısı UYGULANMAZ. K3 (8 Eki, VIN+/VIN− **yeniden lehimlendi**, kısa devre kontrolü geçti, R = 104,7 Ω, V = 3,28 V): **%28,8, KALDI** ([K3](../../docs/measurements/kalibrasyon_20261007_0050434_K3.json)). **Düzeltme**: K2 sonrası yorum ("kararsız lehim") %30'un nedeni DEĞİLMİŞ — INA219/gerçek akım oranı K1–K3'te 1,303 / 1,299 / 1,290 (oturtma ve yeniden lehimden bağımsız, gerilim kanalı hep ±%0,5) → **modüle özgü sabit kazanç hatası** (INA219 ~0,13 Ω görüyor; ölçüm noktaları muhtemelen şönt dışında PCB yolu içeriyor). Kalibrasyon geçmeden enerji ölçümü yok; **alet kararı kullanıcıda**: (1) ikinci INA219 modülü, (2) v1.2 ile etkin şönt direnci + bağımsız doğrulama, (3) başka alet. — Önceki not: **Gerekli: yeniden lehim ya da yedek modül** → K3. — Geçmiş: 📝 **4 Eki: kod yazıldı** (yöntem: kartın 5 V pininden bilinen direnç, V²/R — DC jak adaptörü **gerektirmez**); [kart-enerji-protokolu v1.0](../../docs/measurements/kart-enerji-protokolu.md) 🔒 donduruldu (`be2abfc`, 4 Eki). `agent/calibrate_ina219.py` — bilinen bir yükte kalibrasyon; sapma **< %5** olmalı (SC-005). `Kalibrasyon` alanları (`bilinen_yuk_w`, `okunan_w`, `sapma_yuzde`, `zaman_damgasi`) kaydedilir. ⛔ Sapma ≥ %5 ise o aletle alınan **hiçbir** enerji ölçümü geçerli sayılmaz
- [X] T049 [US3] ✅ **8 Eki — v1.3 koduyla koşuldu** (`47b15b1`: kart girişi ≥ 4,6 V denetimi, kör ön denetim `agent/on_denetim.py`; P2 ikilisi 21 Eyl kaynaklarından — [derleme kaydı](../../docs/measurements/kart-enerji_20261008_47b15b1.arm-derleme.txt)). — Geçmiş: 📝 **4 Eki: kod yazıldı** (F2 PL + P2 ARM, ABAB, 170 sn pencereler, ayrı süreçte 5 Hz örnekleme; testler konakta, sürücü kartta sınandı). `agent/measure_energy.py` — delta yöntemi (FR-009c, FR-009d): boş güç ve yük altındaki güç **ayrı ayrı** okunur; iş yükü **≥60 sn** döngüye alınır (tek koşum ~37 ms, hiçbir güç ölçerde görünmez); `enerji_j_kosum = (yuk_guc_w - bos_guc_w) * sure_s / kosum_sayisi`
- [X] T050 [US3] ✅ **8 Eki — ölçüldü, 4/4 seri geçerli** ([kart-enerji_20261008_47b15b1](../../docs/measurements/kart-enerji_20261008_47b15b1.json), [olculen-degerler §6.4](../../docs/olculen-degerler.md)): boşta **1,446 W**; koşum başına ek enerji F2 **0,01715 J**, P2 **0,01493 J** → E(P2)/E(F2) **0,87** (B4 ❌ — PL yolu %15 fazla; boştaki güç dahil 1,54× az, ön kayıtlı değil); B1 ❌ (1,446 W, kapsam daraldı), B7 P2'de ❌ (%13,8); B2, B3, B6 ✅. ⚠️ Kapsam v1.3'te **"kartın 5 V girişi"** oldu ("tüm kart" değil). — Plan: Ölçümü koş → `docs/measurements/kart-enerji_<tarih>_<git-hash>.json`; kapsam **"tüm kart"** olarak yazılır (yalnız PL değil). CPU tarafının kapsamı "tüm dizüstü" — asimetri değil, **aynı yöntem** (delta), rapora böyle geçer

**Checkpoint**: İki eksen de ölçüldü; kıyas matrisi yazılabilir.

> **Modül gelmez / yanarsa**: Enerji ekseni düşer. Gecikme ekseni tek başına
> raporlanır ve enerjinin **neden** ölçülemediği yazılır (FR-014, SC-008).
> Tahminle doldurulmaz.

---

## Phase 6: User Story 4 — Kıyas matrisi ve nihai rapor (P3)

**Goal**: FPGA ve CPU sonuçlarını aynı problem ve aynı parametreler üzerinde
yan yana koyan, her hücresi izlenebilir bir tablo.

**Independent Test**: Toplanmış ölçümlerden tablo üretilir; her hücrenin
kaynağı (tarih, koşum sayısı, konfigürasyon) izlenebilir.

**Bağımlılık**: US2 + US3.

- [X] T051 [US4] ✅ **16 Eki — tasarım v1** (kullanıcı onayı 16 Eki): her hücre bir kayıttan okunur ve kaynağını (dosya + alan) taşır; betikte ölçüm sayısı **yok** (`scripts/tests` bunu denetler). — `scripts/build_comparison_matrix.py` — `KiyasSatiri` üretir. ⛔ Hiçbir hücre elle doldurulamaz; her hücre bir `OlcumSerisi` veya `EnerjiOlcumu` **kimliğine işaret eder** (SC-007)
- [X] T052 [US4] ✅ **16 Eki**: n, p ve problem kimliği **her kayıttan okunur** — referans adı ya da çalışma anında referansa bağlanan çıktı parmak izi (ARM/CPU float `beklenen_deger`); FPGA bit deseni `3204875187` hiçbir kayıtta referans adıyla birlikte geçmediği için **"beyan"** işaretli. — `scripts/build_comparison_matrix.py` — konfigürasyon denetimi (FR-012): iki taraf da **aynı n, aynı p, aynı problem** üzerinde koşmuş olmalı; değilse satır üretilmez
- [X] T053 [US4] ✅ **16 Eki**: oranlar **FPGA'ya göre**, çeyrek ya da tekrar aralığıyla; enerji oranı yalnız **aynı kapsamda** (kart ↔ kart), kapsamlar arası oran yok (onay 16 Eki); güvenilmez seri oran üretmez. — `scripts/build_comparison_matrix.py` — `hizlanma` yalnız **iki taraf da doluysa** ölçülmüş değerlerden hesaplanır ve yayılımla birlikte verilir; aksi hâlde `null` kalır ve `not` alanı **zorunlu** olur (SC-008)
- [X] T054 [US4] ✅ **16 Eki — YENİDEN TANIMLANDI**: taban **"aynı algoritma"** katmanından bağlanır — ARM `ps-pl-hizlanma` + kart-enerji P2; dizüstü CPU `adil-cpu-tabani` + E4; GPU T067 G32-2 + E3 (güvenilmez, oran yok). Aer katmanı (T067 seri A, E1/E2) **ayrı tabloda**, FPGA'yla kıyaslanmaz. Aşağıdaki Faz 2 Aer tabanı **geçersiz** — matrise girmez. — Eski metin: CPU tarafı referanslarını bağla — **yeniden ölçülmez**: turbo **32,75 ms**, plato **41,93 ms**, enerji **0,644 J/koşum** (batarya delta yöntemi, 2026-09-19 temiz ölçüm). ⚠️ Eski 77,6/92,7 ms rakamları **geçersizdir**
- [ ] T055 [US4] 📝 **16 Eki**: betik hazır, kuru koşu kayıtlarla aynı (ARM 2,30× / CPU 11,2× / GPU 36,7×; enerji ARM↔FPGA "FPGA %15 fazla"). Resmî dosya **kontrol ölçümünden sonra**, temiz ağaçta (`--yaz --kontrol priz-pil-kontrol_<tarih>_<git>.json`); betik kirli ağaçta yazmayı reddeder. ⚠️ Aşağıdaki "başabaş" beklentisi Aer tabanına dayanıyordu — geçersiz. — Matrisi üret → `docs/measurements/kiyas-matrisi_<tarih>_<git-hash>.json`. ⚠️ Gecikmede başabaş bekleniyor (FPGA 37,28 ms, CPU turbo 32,75 / plato 41,93 ms) — `hizlanma < 1` çıkması **hata değil bulgudur** ve öyle raporlanır. ⚠️ Bu matris **GPU sütunu olmadan nihai değildir** — bkz. Phase 6B (T069 onu yeniden üretir)

**Checkpoint**: Tüm kullanıcı hikâyeleri tamam.

---

> 🔒 **MVP'den sonra** — kapsam 2026-09-21'de donduruldu; öbek 4 (T026–T038) bitmeden başlanmaz.

## Phase 6B: GPU tabanı (US4 eki) — **2026-09-21'de kapsama alındı**

**Neden eklendi**: Faz 2'de GPU *"kapsam dışı; kıyas tek çekirdekli CPU'ya
karşı"* diye elenmişti — ama gerekçe daireseldi ve **makinede RTX 4060 var**.
Elinde GPU varken onu ölçmeden "FPGA üstün" demek savunulamaz; bilgisayar
mimarisi okuyan bir değerlendiricinin soracağı ilk soru budur.

**Beklenti (ölçülmemiş, bu yüzden görev var)**: GPU hızda muhtemelen iki-üç
kat büyüklük önde olur — n=16 yalnızca 65.536 genlik, ~1 MB, bir L2
önbelleğine sığar. **Enerjide bile önde olabilir.** Bu bir sorun değil, bir
bulgudur; FPGA'nın savunması hız değil **dağıtım zarfıdır** (12 V/2 A uç
cihaz; RTX 4060 o zarfa girmez).

⛔ **Sonuç ne çıkarsa çıksın raporlanır.** "GPU kazandı" çıkması bu öbeğin
başarısızlığı değil, tam da varlık sebebidir.

**Bağımlılık**: US4 (T051–T055). Kart **gerekmez**.

- [X] T064 WSL2 + CUDA üzerinde `qiskit-aer-gpu` kur ve doğrula: — ✅ **27 Eyl**: `/root/qir-gpu-venv` (repo dışı), `qiskit-aer-gpu` **0.15.1** + `qiskit` 1.4.6 (PyPI'da 0.17 GPU tekeri yok → Qiskit 1.x zorunlu). `available_devices()` = `('CPU', 'GPU')`, duman testinde metadata `device: GPU`, CPU ile fidelity 1,0. ⚠️ Windows `.venv` (qiskit 2.5.2 / aer 0.17.2) ile sürüm farkı → CPU tarafı bu venv'de yeniden ölçülmeli. Runbook: [gpu-aer-wsl.md](../../docs/runbooks/gpu-aer-wsl.md). Asıl metin: `AerSimulator(method="statevector").available_devices()` çıktısında **`GPU` görünmeli**. ⚠️ `qiskit-aer-gpu` tekerleri Linux'tur, Windows'a doğrudan kurulmaz; `/dev/dxg` mevcut olduğu için WSL yolu açık. **Kurulamazsa uydurma yapılmaz**: `dead-ends.md`'ye yazılır ve öbek burada durur
> 📌 **27 Eyl — yöntem kararı ([ADR 0010](../../docs/decisions/0010-gpu-tabani-iki-katman.md))**:
> GPU tabanı **iki katman**. (1) Aer: CPU ve GPU aynı WSL venv'inde, yalnız
> cihaz değişir — FPGA'yla **kıyaslanmaz** (384 kapı, hata #5). (2) Aynı
> algoritma: çekirdeğin GPU gerçeklemesi (T065b) — FPGA'yla kıyaslanabilen
> tek GPU sayısı. Aer'de tek `Diagonal` ile kurmak denendi, GPU'da OOM
> ([dead-ends.md](../../docs/decisions/dead-ends.md)).

- [X] T065 `scripts/cpu_load_loop.py`'ye `--device {CPU,GPU}` ekle. — ✅ **27 Eyl**: `--device`; iş gerçekten istenen cihazda mı koştu metadata'dan denetleniyor (değilse durur); JSON'a `damga` (git, kirli), `ortam` (qiskit/aer sürümü, precision, cuStateVec, fusion, nvidia-smi) ve `transpile_sonrasi` kapı sayımları. Çıktı `cpu-`/`gpu-yuk-dongu_*`. GK-01: iz her 10 sn penceresinde `*.kismi.jsonl`'a fsync (bitince silinir). 12 sn duman testi WSL venv'inde CPU ve GPU'da geçti (çıktılar silindi, ölçüm değil). ⚠️ WSL'de `nvidia-smi` güç sınırını `[N/A]` veriyor. ⚠️ Gerçek ölçüm **temiz ağaçta** koşulmalı (duman testinde `git_dirty: true`). Asıl metin: ⛔ **Ayrı betik YAZILMAZ** — farklı koşum hattı rakamları kıyaslanamaz kılar; aynı döngü, aynı zamanlama, aynı turbo/plato ayrımı kullanılmalı (FR-012)
- [X] T065b ✅ **30 Eyl** — `scripts/gpu_ayni_algoritma.py`: `qir_kernel`'in CUDA karşılığı (CuPy 14.2 RawModule, NVRTC; her çekirdek C++'taki bir fonksiyonun satır satır karşılığı: init_uniform, cost_tables, cost_amp, rx, exp_tables/exp_amp), FP32 ve FP64. Girdiler `bench_kernel.cpp` yoluyla (tura_cevir, cos/sin β, ham h/J), zamanlamadan önce GPU'da. **Aynı algoritma kanıtı**: FP32 fidelity **0,999999897** = CPU `bench_kernel` float ile 9 basamak aynı; çıktı skaleri CPU float modelininkiyle **aynı float32** (p=2 −3950,98999, p=1 −9799,875); GPU skaleri ile aynı durumdan NumPy ⟨E⟩ farkı ≤ 5·10⁻⁴ (float32 yuvarlaması). `scripts/g_serileri.sh` katman 2 çalıştırıcısı (4 doğrulama kaydı + G32-2, G64-2, G32-1, G64-1). ⚠️ Kirli ağaç koruması sıkılaştırıldı: v1.1 Δ1'in `--untracked-files=no` kuralı eklenmemiş yeni betiği 'temiz' saydı ve bir deneme `docs/measurements`'a yazdı (dosya silindi); artık izlenen her değişiklik + `docs/measurements/` dışındaki izlenmeyen dosyalar kirli (Δ1'den **sıkı**). ⚠️ Görülen deneme değeri: 10 sn FP32 p=2 medyan 0,728 ms (p99 5,8, maks 24,5) — ölçüm değil. Asıl metin: **Aynı algoritma GPU'da** (ADR 0010, katman 2): çekirdeğin algoritması — katman başına tek köşegen faz çarpımı + 16 RX — CuPy ile GPU'da yazılır; girdiler `bench_kernel.cpp` ile **aynı** (aynı referans, aynı fazlar/açılar). `bench_kernel.cpp`'nin GPU karşılığıdır: float32 ve float64 iki varyant (CPU'daki `float_yerel` 3,273 ms ile kıyas float32'yle). ⛔ Zamanlama `cupy.cuda.Event` ya da `synchronize()` sonrası `perf_counter` — senkronsuz zamanlama çekirdek başlatmayı ölçer, hesabı değil. ⛔ T066'dan geçmeden süre kaydedilmez
- [X] T066 ✅ **30 Eyl, iki katman**: resmi katman 2 kayıtları `gpu-ayni-algoritma-dogrulama_20260930_14a59ee_fp{32,64}_p{1,2}.json` (temiz ağaç); 8 protokol serisinin her biri başta ayrıca doğruladı, sonda bit bit aynı. Geçmiş: **Aer katmanı ✅ (27 Eyl); katman 2 doğrulandı (30 Eyl, deneme, `/tmp`)**: FP32/FP64 × p=1/2 dördü de H'yi geçti — p=2 fidelity 0,999999897349 (FP32 ve FP64 aynı → G4 'FP64 belirgin iyi değil' tutuyor; taban faz/LUT), p=1 0,99999994864; P_opt referansla ~%0,06 içinde. Resmi kayıtlar `g_serileri.sh` başında temiz ağaçta yazılacak. Önceki durum: **Aer katmanı ✅ (27 Eyl), T065b katmanı bekliyor** — Aer, WSL venv (Qiskit 1.4.6 / Aer-GPU 0.15.1), altın referans `c6ad872`: CPU ve GPU, p=1 ve p=2, **dördü de fidelity 1,000000000000000** (1−F ≈ −4·10⁻¹⁶, yuvarlama); optimum olasılığı referansla aynı (2,380275·10⁻⁵ / 8,561201·10⁻⁶); en büyük genlik farkı p=1 5·10⁻¹⁷, p=2 5,2·10⁻¹² — sürüm/ayrıştırma farkı, CPU ve GPU'da birebir aynı. Ön kayıtlı kriter (≥0,999) ve beklenti (≲1e-10) karşılandı. Kayıt: `docs/measurements/aer-dogrulama_20260927_f9a8ace_{CPU,GPU}_p{1,2}.json` (⚠️ kirli ağaçta — doğrulanan betik henüz commit'lenmemişti; T067'nin her ölçüm dosyası kendi `dogrulama` alanını temiz ağaçta yeniden taşıyacak). `cpu_load_loop.py` artık zamanlamadan önce her koşuda doğruluyor, H altında durur. **Önce doğruluk**: GPU statevector'ü aynı altın referansa karşı koşulur, fidelity Faz 2 bütçesi içinde olmalı. ⛔ Hızlı ama yanlış bir sonuç taban değildir — doğrulanmadan hiçbir süre kaydedilmez (Anayasa Prensip IV)
  - 📋 **Ön kayıt (27 Eyl, koşudan ÖNCE yazıldı)** — Aer katmanı: yükleme döngüsünün devresi altın referansın **optimize** parametreleriyle kurulur (önceden tohum-42 rastgeleydi → referansa karşı doğrulanamazdı). **Kriter**: CPU ve GPU'da fidelity ≥ 0,999 (H); geçmeyen cihazda zamanlama başlamaz (betik durur). **Beklenti (kriter değil)**: ikisi de double → 1−F ≲ 1e-10; referans Qiskit 2.x/Aer 0.17.2'de, bu ortam 1.4.6/0.15.1 — ayrıştırma farkı olsa bile aynı birimsel (küresel faz fidelity'yi etkilemez). 1e-10'dan büyük bir sapma geçse bile **açıklanmadan** T067'ye geçilmez. T065b katmanı kendi doğrulamasıyla ayrı
- [X] T067 ✅ **30 Eyl 22:30–00:21, protokol v1.1, git `14a59ee`, 8/8 seri geçerli** — [olculen-degerler §6.1](../../docs/olculen-degerler.md). Tarama → T=4 (31,7 ms). Aer p=2: CPU 36,23 / GPU 29,94 ms (1,21×); p=1: 22,42 / 17,81 (1,26×). Aynı algoritma GPU FP32: p=2 **0,997 ms** (FPGA'dan **36,7×**), p=1 0,515 ms (39,6×); FP64 +%9–14. FPGA p99/medyan 1,0004, GPU 20; GPU en kötü koşumu 126,6 ms > FPGA 36,6 ms. Beklentiler: A1 ✅ A2 ◐ A3 ❌ A4 ✅ A5 ✅ · T1 ✅ T2 ◐ T3 ✅ · G1 ✅ (kıl payı) G2 ✅ G3 ✅ G4 ✅. Hiçbir seride plato oturmadı. Hata kaydı #11. Ham izler 1 Eki'de kayıpsız `.ham.json.gz`'ye ayrıldı (`scripts/ham_iz_ayir.py`, 15/15 yedekle birebir; 36 → 7,5 MB); yeni seriler zaten böyle yazıyor. Geçmiş: 🔒 **Protokol v1.0 donduruldu (28 Eyl)**, kullanıcı onayı — [gpu-taban-olcum-protokolu.md](../../docs/measurements/gpu-taban-olcum-protokolu.md), onaylanan metin `65b9169`, blob `b4b96bd`. **K1 = (a)**: `.wslconfig` `processors=6 → 16` (bellek 8 GB aynı; ölçümden sonra 6'ya geri alınabilir), `nproc` = 16 doğrulandı. Kod protokole uyduruldu: `cpu_load_loop.py` (ilk 3 koşum atılır, kart §8'in **aynı kodu** — `measure_latency.olcum_serisi`/`ilk_ve_son` artık kapsam ve sürüm parametresi alıyor, kart davranışı aynı, 95 test geçiyor; pencere başına `nvidia-smi`; Windows güç planı/modu/şebeke; sonda bit bit; kirli ağaçtan `docs/measurements`'a yazmaz; adda git hash) + `scripts/aer_serileri.sh` (4 seri, sabit sıra, 5 dk soğuma). ⚠️ **Dondurmadan sonra kod denemesi**: 70 sn CPU ve GPU, `/tmp`'ye, ölçüm değil (değerleri görüldü, raporda beyan edilecek). Seriler temiz ağaçta koşulacak. **v1.0 koşusu (28 Eyl 00:23)**: A-CPU geçerli bitti — medyan 42,66 ms, IQR 11,80, p99 **525 ms**, maks **1.338 ms**, 264/4.214 koşum > 200 ms → 16 iş parçacığında **VM aşırı abonelik** belirtisi (K1'in gerekçesi ters çalıştı). A-GPU **başlamadı**: kirli ağaç kontrolü A-CPU'nun kendi çıktısını (izlenmeyen dosya) saydı — kod hatası. → **Protokol v1.1** (kullanıcı kararı, §12, ⚠️ sonuç görüldükten sonra): Δ1 temiz ağaç = izlenen dosyalar; Δ2 ön kayıtlı iş parçacığı taraması (T ∈ 1,2,4,6,8,10,16; sıra 6,16,1,10,2,8,4; 60 sn; seçim: en düşük medyan, %1 içinde en küçük T) ve seçilen T dört seride; Δ3 dört seri baştan. v1.0 A-CPU raporda ayrı satır olarak kalır. Kod: `--is-parcacigi`, `aer_is_parcacigi_sec.py`, `aer_serileri.sh` iki aşamalı (~65 dk). ⚠️ Görülen sınama değeri: 12 sn T=4 → 48,6 ms (ölçüm değil). GPU gecikmesini **CPU ile aynı protokolle** ölç: ≥60 sn döngü, ≥30 koşum, turbo/plato ayrımı, platonun oturduğu doğrulanır (T042/T044 ile aynı ölçütler). Protokol **ölçümden önce** yazılır (FR-011)
- [X] T068 ✅ **3 Eki — v1.1 koşuldu (`f15dd47`)**: E1 Aer CPU **0,243** ve E4 CPU tek iş parçacığı **0,0217 J/koşum** geçerli; E2 Aer GPU 0,282 ve E3 GPU aynı algoritma 0,0127 J **güvenilmez** (A/B > %10; kullanıcı kararıyla yeniden koşulmadı, B ile yön aynı). N5 (ters: pilde 3,5× hızlı) ve N6 tutmadı. ⚠️ Açık iş: iş yükleri pilde prizdekinden (T067) hızlı — 36,7× buna bağlı. [olculen-degerler §6.2](../../docs/olculen-degerler.md). — Geçmiş: ⛔ **3 Eki — v1.0 donduruldu (`38f85b3`), ilk koşu GEÇERSİZ** (çalıştırıcı yük penceresine sahte kaydedici bağladı, E4 başlamadı — hata #12); 📝 **v1.1 taslağı onay bekliyor** (protokol §9: kip denetimi, WSL ölçüm boyunca açık, ikili /root'ta; geçersiz koşuda görülen boş güçler ve pildeki verimler beyan edildi, N5 artık kör değil). Yeniden koşu için batarya ≥ %80. — Önceki durum: 1 Eki — protokol taslağı + kod hazır: [gpu-enerji-protokolu.md](../../docs/measurements/gpu-enerji-protokolu.md) — 4 seri (E1 Aer CPU, E2 Aer GPU, E3 aynı algoritma GPU FP32, E4 aynı algoritma CPU tek iş parçacığı; p=2), her biri [boş 180 sn][yük 180 sn], N1–N6 ön kayıtlı beklentiler. Kod: `scripts/enerji_serileri.ps1` (kaydedici Windows'ta, iş yükü WSL'de; `-Deneme` kipiyle fişte uçtan uca sınandı), `battery_energy.py --ad/--protokol/--is-yuku/--cikti-dizini` (varsayılan kip 19 Eyl sonucunu birebir üretiyor), `bench_kernel --saniye`. Ölçüm **fişten çıkık** koşulur (kullanıcı), batarya ≥ %80, ~26 dk. Asıl metin: GPU enerjisini **aynı batarya-delta yöntemiyle** ölç (FR-009c). Alet ve yöntem CPU ölçümüyle birebir aynı olmalı; yalnız iş yükü değişir. ⚠️ Boş güç ölçümü GPU boştayken **yeniden** alınır — CPU'nunki kullanılamaz, GPU boşta da güç çeker
- [ ] T069 📝 **16 Eki**: GPU ve ARM sütunları betikte (tasarım v1); kalan: kontrol ölçümü → resmî matris → yorum. — Kıyas matrisini **üçüncü sütunla** yeniden üret (T055'in çıktısı güncellenir) ve yorumu yaz: hangi eksende kim önde, ve FPGA'nın savunmasının **dağıtım zarfı** olduğu — hız değil. `docs/olculen-degerler.md`'ye işle

⚠️ **GK-01 riski**: makine `nvlddmkm.sys` yüzünden günde ~1 çöküyor
([risk-register.md](../../docs/risk-register.md)). GPU'ya yük bindirmek bunu
tetikleyebilir; ölçüm serisi **koşum başına** diske yazılmalı. Aynı zamanda
teşhis fırsatı: GPU hesabı düzenli çökertiyorsa sürücü sorununun kapsamı
netleşir.

**Checkpoint**: Kıyas üç sütunlu ve her sütun ölçülmüş.

---

> 🔒 **MVP'den sonra** — kapsam 2026-09-21'de donduruldu; öbek 4 (T026–T038) bitmeden başlanmaz.

## Phase 6C: Sayısal genişlik Pareto eğrisi — **FPGA'ya özgü katkı**

> ⛔ **27 Eyl — aşağıdaki "Neden" paragrafının kesişim iddiası 6C'nin kendi
> ölçümüyle düştü** (16 bit de H'yi geçiyor, BRAM doğrusal 8W). Tarihsel
> olarak bırakıldı; güncel anlatı [neden-fpga.md §2.2b](../../docs/neden-fpga.md),
> hata kaydı #10.

**Neden**: Bu, projenin GPU'da **karşılığı olmayan** tek sonucudur. 18 bit,
iki bağımsız kısıtın tam kesişimidir — yukarıdan doğruluk (H eşiğini geçen en
dar format Q1.17), aşağıdan donanım (BRAM36'nın azami kelime genişliği 36 bit,
re+im = 2×18 tam oturuyor, sıfır israf). GPU'da ne 18 bitlik reel vardır ne de
"bellek kelimesine hizalama" diye bir kavram. Gerekçe:
[neden-fpga.md §2.2b](../../docs/neden-fpga.md).

**Elde olan**: fidelity × genişlik tablosu (Q1.13…Q1.23, `format_fidelity.py`).
**Eksik olan**: her genişlikte **donanım maliyeti**.

⚠️ **Kübit sayısına DOKUNULMAZ.** Süpürülen tek şey `real_t` genişliğidir;
`N_QUBITS` hep 16 kalır. ("18 bit" hassasiyettir, kübit sayısı değil.)

**Bağımlılık**: yok — kart **gerekmez**, GPU tabanıyla (Phase 6B) paralel koşar.

- [X] T070 `hls/src/qir_types.hpp`'de genişliği derleme zamanı parametresi yap: `QIR_REAL_BITS` (varsayılan **18**). Türev tipler birlikte ölçeklenir: `acc_t` = `ap_fixed<2*W, 2>`, `sum_t` buna göre. ⚠️ `phase_t` **bağımsızdır** (TUR çözünürlüğü, ayrı karar) — dokunulmaz. ⛔ **Kapı**: varsayılan genişlikte üretilen ikili bugünküyle **bit bit aynı** sonuç vermeli; `ci_fidelity_gate.py` 4/4 geçmeli. Geçmezse refaktör bozuktur, süpürme başlamaz — **27 Eyl, `29b253c`**: kapı geçti (4 döküm bit bit aynı, CI kapısı 4/4). Trig tablosu artık kesin double saklıyor, niceleme derleme zamanında `real_t`'ye → 18'de 8192/8192 ham bit aynı. `sum_t = ap_fixed<W+30, 8>`. Mock'un kesinliği `2W ≤ 53` ister → `static_assert` 10..26
- [X] T071 Her genişlik için (14, 16, **18**, 20, 24) trig LUT'u yeniden üret (`gen_trig_lut.py` 18 bite göre yazılmış) ve **C-sim koş**. Ölçülen fidelity, `format_fidelity.py`'nin sayısal modeliyle uyuşmalı. ⛔ **Uyuşmayan genişliğin donanım rakamı çizilmez** — bozuk bir tasarımın maliyetini raporlamak, eğriyi tamamen değersizleştirir — **27 Eyl**: `hls/genislik_tarama.sh`. p=2: 14→0,994508, 16→**0,999656**, 18→0,999978, 20→0,9999985, 24→0,9999999. Ön kayıtlı K1–K4 geçti (tekdüze, 18 = tarihsel değer, çekirdek modelden **iyi** — ~3,8×, model her kapıda yuvarlıyor). Her 2 bit ~16× (kuramsal 4^2); 24'te ~1e-7 tabanı (20'de değil — tahminimin yarısı yanlış). ⚠️ **Bulgu: 16 bit de H'yi geçiyor** → "H'yi geçen en dar Q1.17" iddiası modelden geliyordu, düştü
- [X] T072 Her genişlikte `csynth` koş ve topla: **BRAM_18K, DSP, LUT, FF, II, toplam çevrim, tahmini periyot**. Damgalı JSON: `docs/measurements/genislik-pareto_<tarih>_<git-hash>.json`. ⚠️ HLS'in LUT tahmini **2× şişik** (ölçülen oran 0,39–0,50× ve **sabit değil**) — eğride LUT sütunu *tahmin* olarak etiketlenir, gerçek sayı yalnız implementasyondan gelir — ✅ **27 Eyl**: `hls/genislik_sentez.sh` + `scripts/genislik_pareto.py` → [genislik-pareto_20260927_924216e.json](../../docs/measurements/genislik-pareto_20260927_924216e.json). BRAM 152/169/187/204/238 (14/16/18/20/24), DSP 36/36/36/30/33, çevrim hepsinde ~3.728.217, periyot 7,20–7,28 ns, II 2/1 hepsinde. 18'in tarama koşusu asıl raporla **AYNI**. Statevector BRAM'i tam 8W. W=14 ilk koşuda `vitis-run` sessizce boş döndü (neden bulunamadı), tek başına yeniden koşuldu; betik artık başarıyı rapor varlığıyla ölçüyor. ⚠️ **Bulgu: BRAM'de 19. bitte uçurum YOK** (bit başına ~9 blok düzgün), DSP'de 18 üstünde sıçrama yok
- [X] T073 Pareto figürünü üret (`docs/figures/`) ve `docs/neden-fpga.md` §2.2b'yi **ölçülmüş** tabloyla güncelle. ~~Anlatı: dirseğin 18 bitte olması ve o noktanın GPU'da **seçilemez** olması.~~ ⚠️ **27 Eyl — anlatı değişti**: ölçümde dirsek **yok** (T071/T072). Yeni anlatı: genişlik ölçülmüş maliyet/doğruluk eğrisi olan **serbest bir parametre**, GPU menüsünde (fp16/bf16/fp32) bu serbestlik yok; 18 bir seçim, zorunluluk değil. ⛔ "18 bit fp16'dan daha doğru" **yazılmaz** — iddia doğruluk üstünlüğü değil, ifade edilebilirlik ve sığmadır. ⛔ "18, H'yi geçen en dar" **artık yazılmaz** — ✅ **27 Eyl**: `scripts/genislik_figur.py` (bağımlılıksız SVG, JSON'dan) → [genislik-pareto_20260927_dfe3eff.svg](../../docs/figures/genislik-pareto_20260927_dfe3eff.svg): (a) BRAM × (1−F) log, çekirdek ve Faz 2 modeli; (b) BRAM × W, ölçülen toplam + statevector (8W) ve Faz 2 el hesabı (19. bitte ×2, yanlışlandı). `genislik_pareto.py` artık `BRAM_statevector`'ü rapordaki Memory tablosundan okuyor (4 bellek × 32768 × W olduğunu doğrulayarak). §2.2b yeniden yazıldı: ölçülmüş tablo, "hedef hata → yeten genişlik" tablosu, jüri cevabı "neden 16 değil 18". `mimari-gerekce.md` özet cümlesi yeniden yazıldı

**Checkpoint**: Projenin FPGA'ya özgü katkısı ölçülmüş bir eğriyle ortada. — ✅ **27 Eyl 2026, 6C kapandı** (4/4). Katkı beklenenden farklı çıktı: "18'de dirsek" değil, **dirseksiz, bedeli ölçülmüş sürekli bir eksen**.

---

> 🔒 **MVP'den sonra** — kapsam 2026-09-21'de donduruldu; öbek 4 (T026–T038) bitmeden başlanmaz.

## Phase 6D: Sıcak başlangıç — optimize edici döngüsünü kısaltma

**Neden**: Süreyi domine eden şey tek çağrı değil, **klasik optimize edici
döngüsüdür**. Referansta `optimizer_iterations = 99` (COBYLA), yani bir alt
problem = 99 FPGA çağrısı = **3,69 s**. Gecelik toplu işte sorun değil, ama
**artımlı güncelleme yolunda** (adres değişikliği, kullanıcı bekliyor) doğrudan
gecikmedir ([sistem-mimarisi.md §3, §7](../../docs/sistem-mimarisi.md)).

**Bağımlılık**: yok — **kart ve FPGA gerekmez**. Tamamen Qiskit referans
yolunda ölçülür; sonuç iterasyon sayısıdır, donanım süresi değil.

⛔ **Tek başına iterasyon sayısı ölçüt DEĞİLDİR.** 5 adımda yakınsayıp daha
kötü bir tura oturan bir başlangıç, iyileştirme değil gerilemedir. Her
görevde **iterasyon ve çözüm kalitesi birlikte** raporlanır.

- [X] T074 ✅ **3 Eki — koşuldu, geçerli** ([kayıt](../../docs/measurements/sicak-baslangic_20261003_f15dd47.json), [olculen-degerler §5.2](../../docs/olculen-degerler.md)): referans ayarında (R) QAOA rastgele düzeyinde — P_opt düzgünün 0,62×'i, çağrı medyanı 66,5; γ/s ile (N) P_opt **121×**, ama p=2'de hepsi 100'lük tavanda. Hata #13. — Geçmiş: 2 Eki — protokol taslağı + kod hazır: [sicak-baslangic-protokolu.md](../../docs/measurements/sicak-baslangic-protokolu.md), yürütücü `scripts/sicak_baslangic.py` (T074–T077 tek koşu, ~10 dk tahmini). ⚠️ Ön bulgu (protokol §2): referans normalize edilmemiş H'de γ'yı [0, π]'den başlatıyor; bu ölçekte ⟨E⟩(γ) sözde rastgele (4001 noktada 2889 uç), COBYLA yolu 1e-11'lik farka duyarlı → R (ham) ve N (γ/s) iki rejim. Qiskit yolu 1–2 s/değerlendirme → amaç fonksiyonu çekirdeğin Python ikizi (kapı G1–G5). Taban dağılımı: ≥20 farklı problem örneğinde soğuk başlangıçla (rastgele γ/β) COBYLA koş; **iterasyon sayısı** ve `optimal_probability`/`best_energy` dağılımını çıkar. Tek örnekten (99) genelleme yapılmaz — dağılım gerekir
- [X] T075 ✅ 3 Eki: N, p=1'de çağrı 57 → 42 (−%26), kalite aynı; N, p=2'de tasarruf yok (tavan), r 0,801 → 0,825 (p 0,03); R'de bilgi taşımıyor. — Sıcak başlangıç: bir önceki çözümün (γ, β) değerleriyle başla ve **az değişmiş** bir problem üzerinde koş (artımlı yolun benzetimi — bir durağın adresi değiştirilir). İterasyon sayısı **ve** çözüm kalitesi T074 tabanıyla karşılaştırılır
- [X] T076 ✅ 3 Eki: N, p=1'de **1 çağrı** (türetilmiş ~37 ms), P_opt 8,4e-4 — 20 test probleminin 20'sinde soğuk COBYLA medyanından iyi/eşit; N, p=2'de çöküyor (r −1,88). — Sabit açı QAOA: literatürden/önceden belirlenmiş γ/β ile optimize ediciyi tamamen kaldır (**99 → 1 çağrı**). ⚠️ Beklenen bedel çözüm kalitesindedir; **ne kadar** kaybedildiği ölçülür. Kabul edilebilirse artımlı yol saniyenin altına iner
- [X] T077 ✅ 3 Eki: kayıt yazıldı, sistem-mimarisi §7 ölçülen tabloyla güncellendi. — Sonucu `docs/measurements/sicak-baslangic_<tarih>_<git-hash>.json` olarak yaz ve [sistem-mimarisi.md §7](../../docs/sistem-mimarisi.md) tablosunu **ölçülmüş** değerlerle güncelle. Hiçbiri kazanmazsa bu da sonuçtur ve öyle yazılır

**Checkpoint**: Artımlı yolun gerçek gecikmesi biliniyor. — ✅ **3 Eki 2026, 6D kapandı** (4/4): saniye altı yalnız p=1 normalize sabit açıyla; asıl kaldıraç ölçekleme.

---

## Phase 7: Faz kapanışı ve çapraz kesen işler

- [X] T056 [P] ✅ **22 Ara** — Faz 5 ölçümleri zaten §2.1, §5.1, §6.1–6.4'teydi; deney koşulları tablosu ve bayat ifadeler güncellendi, §9.1 parite (kartta ölçülmedi) eklendi. Matris yorumu T069'da girer — `docs/olculen-degerler.md`'ye Faz 5 ölçümlerini işle — tez/makale için **tek referans** orası
- [X] T057 [P] ✅ **22 Ara** — §7.1. ⛔ (a) maddesi düzeltildi: cosim yalnız çıkış skalerini karşılaştırır, faz kanıtı **değildir** — `docs/olculen-degerler.md` — **kapsam sınırlarını açıkça yaz**: (a) faz ekseni bu fazda **hiç ölçülmedi**, Faz 2'nin n=8 cosim PASS'inden geliyor; (b) genlik fidelity'si **devralınan çıkarım**, ölçülmüş değil; (c) ölçümler sistem düzeyinde, bileşen düzeyinde değil
- [X] T058 [P] ✅ **22 Ara** — ADR [0012](../../docs/decisions/0012-coklu-izdusumle-kart-dogrulama.md), [0013](../../docs/decisions/0013-emio-i2c-ilk-bitstreamde.md), [0014](../../docs/decisions/0014-fpga-ust-dizini.md) — `docs/decisions/` altına ADR yaz — K1 (çoklu izdüşüm), K2 (EMIO I2C erken), K3 (`fpga/` üst dizini). Şablon: `docs/decisions/ADR-TEMPLATE.md`
- [X] T059 [P] ✅ **22 Ara** — SK-07 olarak eklendi ve kapalı işlendi — `docs/risk-register.md` güncelle — PYNQ 2.5 / Vivado 2025.2 `.hwh` riskini T007'nin sonucuna göre **kapat veya yeniden derecelendir**
- [X] T060 [P] ✅ **22 Ara** — dört yol da yazıldı — `docs/decisions/dead-ends.md` — elenen yollar: PYNQ 3.x imajı, `.hwh` elle yamama, board files indirme, ayrı AXI Timer IP'si
- [X] T061 [P] ✅ **22 Ara** — paragraf yenilendi; faz kapanınca tek cümle daha değişecek — `CLAUDE.md` "Şu anki faz" paragrafını Faz 5 sonuçlarıyla güncelle
- [ ] T062 `specs/003-zynq-ps-kartta-kosum/SIRADAKI.md` güncelle ve `docs/faz-sonu-kontrol.md` listesini geç
- [ ] T063 `specs/003-zynq-ps-kartta-kosum/quickstart.md` faz kapanış kapısındaki **tüm kutuları** doğrula — G0'dan G6'ya hepsi geçildi mi — 📝 **22 Ara**: 8/11 kutu geçti; kalan üçü matrise bağlı

---

## Dependencies & Execution Order

### Faz bağımlılıkları

- **Phase 1 (G0, öbek 0)**: Bağımlılık yok — **ilk koşulur**, öbek 4'ü bloke eder
- **Phase 2 (öbek 1–3)**: Öbek 1 ve 3 bağımsız; öbek 2 öbek 1'e bağlı
- **Phase 3 (US1)**: Phase 1 **ve** Phase 2 tamamlanmalı
- **Phase 4 (US2)**: US1'e bağlı
- **Phase 5 (US3)**: US1 + INA219'a bağlı; **US2'yi beklemez**
- **Phase 6 (US4)**: US2 + US3'e bağlı
- **Phase 6B (GPU tabanı)**: US4'e bağlı; **kart gerekmez**, US1–US3 ile paralel koşabilir
- **Phase 6C (genişlik Pareto)**: bağımlılık **yok**; kart gerekmez, her an koşabilir
- **Phase 6D (sıcak başlangıç)**: bağımlılık **yok**; kart ve FPGA gerekmez, saf Qiskit
- **Phase 7**: Hepsine bağlı

### Kullanıcı hikâyesi bağımlılıkları

- **US1 (P1)**: Phase 1+2 sonrası başlar. Diğer hikâyelere bağımlı değil — **MVP**
- **US2 (P2)**: US1'e bağlı (doğrulanmamış çekirdekte ölçüm anlamsız)
- **US3 (P3)**: US1'e bağlı; US2'den **bağımsız** — paralel koşabilir
- **US4 (P3)**: Birleştirme adımı; US2 **ve** US3 gerekli

### Zorunlu sıralamalar (pazarlıksız)

| Kural | Neden |
|---|---|
| T001–T007 (G0) **her şeyden önce** | Sonradan öğrenilirse öbek 4'ün konak kodu çöpe gider |
| T025 (G2) **T032'den önce** | Kodlayıcı kartsız doğrulanmazsa uyuşmazlık "donanım mı kodlayıcı mı" belirsizliğinde kalır |
| T039 (protokol) **T044'ten önce** | Ön kayıt (FR-011, SC-009) — sonuca bakıp protokol ayarlanamaz |
| T048 (kalibrasyon) **T050'den önce** | Kalibre edilmemiş aletin ölçümü geçersiz (SC-005) |
| T014 (EMIO I2C) **T017'den önce** | Sonra eklemek bitstream'i yeniden üretir, US1/US2 ölçümleri tekrarlanır |

### Paralel fırsatlar

- **T001–T004** birlikte: IP açma, iki betik yazımı ve kart açılışı birbirinden bağımsız
- **T008–T012** birlikte: belge güncellemelerinin hepsi farklı dosyada
- **T019–T024** birlikte: kodlayıcı parçaları ve testleri — **donanım beklemez** (Prensip V)
- **Öbek 1+3 ile G0 aynı anda**: belge işleri ve kodlayıcı, probe sonucunu beklemez
- **US2 ile US3**: ikisi de yalnız US1'e bağlı, birbirine değil
- **T056–T060** birlikte: kapanış belgeleri farklı dosyalarda

---

## Parallel Example: Phase 2, donanım beklerken

```powershell
# Belge öbeği (öbek 1) — hiçbiri karta dokunmaz
# T008 fpga/README.md · T009 docs/repo-conventions.md · T010 CLAUDE.md
# T011 fpga/rtl/.gitkeep · T012 .gitignore

# Kodlayıcı öbeği (öbek 3) — Prensip V, kart gerekmez
# T019 paketleme · T020 ölçekleme · T021 istisna · T022 düzen
# T023 cost vektörleri · T024 testler
python -m pytest agent/tests/test_encoder.py -v
```

---

## Implementation Strategy

### Önce MVP (US1)

1. **Phase 1 (G0)** — A/B yolu kararı. Bir saat.
2. **Phase 2** — öbek 1 ve 3 donanım beklemeden, öbek 2 bitstream.
3. **Phase 3 (US1)** — kartta koşum + 20 izdüşümle doğrulama.
4. **DUR ve DOĞRULA**: US1 tek başına savunulabilir bir sonuçtur.

### Artımlı teslim

1. Phase 1 + 2 → temel hazır
2. US1 → bağımsız doğrulandı → **MVP**
3. US2 → gecikme ekseni → tek başına yayımlanabilir
4. US3 → enerji ekseni → **fazın asıl beklenen sonucu**
5. US4 → birleştirme

### Tek geliştirici sırası (Prensip VI)

Paralellik burada "aynı anda iki kişi" değil, **"donanım beklerken masa başı
iş"** demektir. G0'ın Vivado adımı koşarken öbek 1 ve 3 ilerletilir; kart
kapalıyken kodlayıcı tamamen bitirilebilir.

---

## Notes

- `[P]` = farklı dosya, tamamlanmamış göreve bağımlı değil
- **Kart kapalı**: her `ssh`/`scp` öncesi IP'yi seri konsoldan doğrula (`hostname -I`)
- ⛔ Besleme düzeni (adaptör + JP5=REG) **hiçbir aşamada değişmez**
- Ölçüm disiplini: **≥10 koşum, medyan ve yayılım birlikte, tek koşum rakamı yok**
- Ölçüm rakamı elle sabitlenmez — `docs/measurements/` altına **damgalı** (tarih + git hash + konfig) yazılır
- Her görev veya mantıklı grup sonrası commit
- Sentez ara çıktıları (`.log`, `.jou`, `vivado_prj/`) commit edilmez
