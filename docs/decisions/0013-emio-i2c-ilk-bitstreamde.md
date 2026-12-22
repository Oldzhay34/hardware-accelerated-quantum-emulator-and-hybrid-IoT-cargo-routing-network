# ADR 0013 — INA219 için EMIO I2C ilk bitstream'e dahil edilir (K2)

**Tarih**: 2026-09-19 (karar), 2026-12-22 (ADR'ye yazıldı) · **Faz**: 5 · **Durum**: Kabul edildi

## Bağlam

Kart kendi gücünü INA219 ile ölçecek. PYNQ-Z2'de başlıkların I2C hatları PL
pinlerine bağlıdır; hazır `base.bit` onları sürer, bizim bitstream'imiz ise
`base.bit`'in yerini alır. I2C yolu blok tasarımda ayrıca açılmazsa sensör
okunamaz.

## Seçenekler

1. **PS I2C0'ı EMIO ile, ilk bitstream'de** dışarı vermek.
2. **Enerji ölçümü sırası gelince** eklemek.
3. **Dizüstünden USB-I2C köprüsüyle** okumak — köprünün elde olduğu
   doğrulanmamıştı; yedek yol.

## Karar

**Seçenek 1.**

## Gerekçe

Şimdi eklemek ~10 dakikaydı. Sonra eklemek yeni bir bitstream, yani doğrulama
ve gecikme ölçümlerinin baştan alınması demekti: ölçülen ikili değişirdi.

## Sonuç

- `fpga/bd/qir_bd.tcl` + `qir_constraints.xdc`: SCL **P15**, SDA **P16**
  (Arduino başlığı).
- Doğrulama (27 Eyl), gecikme (27 Eyl) ve enerji (8 Eki) **aynı** bitstream'le
  ölçüldü: `qir_20260920_d350605`. Kararın amacı buydu.
- Örnekleyici kartın ARM'ında koşar; maliyeti delta yönteminde sadeleşir
  ([olculen-degerler §6.4](../olculen-degerler.md)).

## Tekrar değerlendirilmeli mi?

Hayır. Yeni bitstream'ler de (parite, [ADR 0011](0011-parite-bankalama.md))
aynı blok tasarımdan üretildiği için I2C yolunu taşır.
