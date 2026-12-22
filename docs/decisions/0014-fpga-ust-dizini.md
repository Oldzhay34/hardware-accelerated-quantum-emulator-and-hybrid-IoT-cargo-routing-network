# ADR 0014 — Vivado kaynakları ayrı `fpga/` üst dizininde durur (K3)

**Tarih**: 2026-09-19 (karar), 2026-12-22 (ADR'ye yazıldı) · **Faz**: 5 · **Durum**: Kabul edildi

## Bağlam

Faz 5 bir Vivado blok tasarımı, pin kısıtları ve yapı betikleri getirdi.
[repo-conventions §2](../repo-conventions.md) `hls/`'i "Vitis HLS kaynakları,
C-sim, Tcl akışı" diye tanımlıyor; blok tasarım bu tanıma girmiyor.

## Seçenekler

1. **`hls/` altına koymak** — yeni dizin yok, ama tanımla çelişir.
2. **Yeni `fpga/` üst dizini** — `bd/` (blok tasarım) + `rtl/` (elle RTL).

## Karar

**Seçenek 2.**

## Gerekçe

Araç zinciri zaten bölünmüştü: HLS `artifacts/ip/` içinde biter, Vivado orada
başlar. `hls/` kart gerektirmez (Prensip V); `fpga/` karta özgüdür. İkisini
karıştırmak kartsız geliştirmeyi kart ayarlarına bağlardı.

## Sonuç

- `fpga/README.md`, [repo-conventions §2](../repo-conventions.md) ve `CLAUDE.md`
  depo haritası güncellendi.
- `.bit`/`.hwh` `artifacts/bitstream/`'e gitmeye devam eder; `fpga/` yalnız
  kaynak dizinidir.
- `fpga/rtl/` şimdilik boş: elle yazılan RTL'e gerek kalmadı (SK-03 kapalı).

## Tekrar değerlendirilmeli mi?

Hayır.
