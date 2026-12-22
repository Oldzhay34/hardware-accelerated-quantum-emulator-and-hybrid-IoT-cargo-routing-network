# ADR 0012 — Kart doğrulaması çoklu `cost` izdüşümüyle yapılır (K1)

**Tarih**: 2026-09-19 (karar), 2026-12-22 (ADR'ye yazıldı) · **Faz**: 5 · **Durum**: Kabul edildi

## Bağlam

Çekirdek dışarıya tek bir sayı verir: `beklenen_deger` (float32). Statevector
çip-içi BRAM'de kalır ve AXI'den görünmez (sözleşme maddesi K-1, Anayasa
Prensip III). Fidelity genlik vektörü ister; kartta **doğrudan ölçülemez**.

## Seçenekler

1. **Tek `cost` vektörü, tek skaler** — değişiklik gerektirmez ama tek kısıttır.
2. **Çoklu izdüşüm** — aynı devre, en az 20 rastgele `cost` vektörü; her biri
   aynı statevector'ün başka bir izdüşümünü okur.
3. **Genlik penceresi portu ya da `m_axi`** — genlikler okunur, ama yeniden
   sentez gerekir ve ölçülen tasarım raporlanan tasarım olmaktan çıkar.

## Karar

**Seçenek 2.** `cost` yalnız `expectation_scaled`'i beslediği için tasarım hiç
değişmez.

## Gerekçe

Bedeli izdüşüm başına bir koşumdur (~37 ms). Seçenek 3, Faz 2'nin kaynak ve
zamanlama ölçümlerini geçersiz kılardı; ancak izdüşümler ayrışır ve neden
bulunamazsa açılacaktı. Gerek kalmadı.

## Sonuç

- 27 Eylül: p=1 ve p=2'de **20/20 izdüşüm C-sim ile bit bit aynı**, tohum 42
  ([p2](../measurements/kart-dogrulama_20260927_67165a7_n16_p2.json),
  [p1](../measurements/kart-dogrulama_20260927_67165a7_n16_p1.json)).
- Genlik fidelity'si kart için **devralınan çıkarımdır**, ölçüm değil.
- Son durumun fazları bu yöntemle görünmez. Sınırların tamamı:
  [olculen-degerler §7.1](../olculen-degerler.md).

## Tekrar değerlendirilmeli mi?

Yalnız yeni bir bitstream'de izdüşümler C-sim'den ayrışır ve neden
daraltılamazsa; o zaman Seçenek 3 bir teşhis varyantı olarak açılır.
