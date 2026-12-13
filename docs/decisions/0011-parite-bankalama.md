# ADR 0011 — Statevector parite bankalama: karıştırıcıda II=2 → II=1 denemesi

**Tarih**: 2026-12-13 · **Faz**: 5 · **Durum**: Önerildi — kod yazıldı, C-sim
doğrulandı; csynth/cosim/impl ve kart ölçümü **bekleniyor** (kullanıcı onayı
2026-12-13, Anayasa Prensip I)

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

_csynth / cosim / impl / kart ölçümünden sonra doldurulacak._

Sonuç gelince güncellenecek belgeler: [kart-secimi §5](../kart-secimi-ve-donanim-sinirlari.md)
("hiç sentezlenmedi ve ölçülmedi"), ADR 0008'in "Tekrar değerlendirilmeli mi?"
bölümü (XOR maddesine bu ADR'ye bağlantı), [olculen-degerler](../olculen-degerler.md).

## Tekrar değerlendirilmeli mi?

- csynth `rx_dyn_pair_loop` II=2 derse → `DEPENDENCE`/erişim yapısı incelenir;
  düzelmezse bu ADR reddedilir, `QIR_BANKING=0` ile eski yola dönülür.
- Post-route WNS < 0 → reddedilir (ADR 0009'un #6 ölçütüyle aynı mantık:
  marj ölçülmeden kazanç tercih edilmez).
- BRAM 187'yi aşarsa → durulur, raporlanır.
