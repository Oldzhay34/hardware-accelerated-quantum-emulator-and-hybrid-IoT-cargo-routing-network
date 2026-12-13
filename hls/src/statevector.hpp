// Statevector bellek yerleşimi ve başlangıç durumu.
//
// Bellek bütçesi (HESAPLANAN, DS190): 65536 genlik x 36 bit = 64 BRAM36 bloğu
// = %45,7 (140 üzerinden). Vitis HLS 18Kb biriminde raporlar: **128 BRAM_18K**,
// bütçe 280 — 140'a bölmek doluluğu iki kat gösterir.
//
// ⚠️ Bu rakam DOĞRULANMAMIŞTIR. Kesin sayı yalnızca sentez raporundan okunur
// (SC-002, Anayasa Prensip II).
#pragma once

#include "qir_types.hpp"

namespace qir {

// Diziyi bildiren fonksiyonun İÇİNE konması gereken pragma'lar. HLS pragma'ları
// dizinin bildirildiği kapsamda olmak zorunda olduğu için burada makro olarak
// duruyorlar; `qir_kernel.cpp` bunları kullanır.
//
//   #pragma HLS ARRAY_PARTITION variable=sv cyclic factor=16 dim=1
//   #pragma HLS BIND_STORAGE     variable=sv type=RAM_2P impl=BRAM
//
// `m_axi` portu AÇILMAZ — statevector DDR'a taşamaz (Anayasa Prensip III,
// sözleşme maddesi K-1).

// --- Statevector parametre listesi (QIR_SV_BANKING, qir_types.hpp) ---------
// Fonksiyon imzaları iki eşleme arasında bu makrolarla değişir; böylece eski
// yola dönüş tek bayraktır. QIR_SV_PARAMS bir bildirim, QIR_SV_ARGS bir çağrı
// argüman listesidir.
#if QIR_SV_BANKING
#define QIR_SV_PARAMS        amp_t sv0[N_HALF], amp_t sv1[N_HALF]
#define QIR_SV_CONST_PARAMS  const amp_t sv0[N_HALF], const amp_t sv1[N_HALF]
#define QIR_SV_ARGS          sv0, sv1
#else
#define QIR_SV_PARAMS        amp_t sv[N_AMP]
#define QIR_SV_CONST_PARAMS  const amp_t sv[N_AMP]
#define QIR_SV_ARGS          sv
#endif

/// popcount(x) mod 2, x < 2^16. XOR katlama: 4 seviye, k'den BAĞIMSIZ.
inline int parity16(int x) {
    x ^= x >> 8;
    x ^= x >> 4;
    x ^= x >> 2;
    x ^= x >> 1;
    return x & 1;
}

/// Başlangıç durumu: düzgün süperpozisyon. H^(x)n katmanının yerine geçer.
///
/// Neden H uygulanmıyor: n çift olduğu için 2^(-n/2) ikinin kuvvetidir ve
/// Q1.17'de tam temsil edilir. Böylece (a) bir kapı geçişi tasarruf edilir,
/// (b) başlangıçta hiç kuantalama hatası oluşmaz, (c) |0...0>'ın 1,0 genliği
/// hiç belleğe yazılmaz — Q1.17 aralığı [-1, 1) olduğu için bu önemlidir.
///
/// Parite bankalamada: her genlik AYNI değeri aldığı için hangi i'nin hangi
/// bankaya düştüğü önemsizdir; iki banka aynı adresten paralel doldurulur.
inline void init_uniform(QIR_SV_PARAMS) {
#if QIR_SV_BANKING
init_loop:
    for (int a = 0; a < N_HALF; ++a) {
#pragma HLS PIPELINE II = 1
        sv0[a].re = UNIFORM_AMP;
        sv0[a].im = 0.0;
        sv1[a].re = UNIFORM_AMP;
        sv1[a].im = 0.0;
    }
#else
init_loop:
    for (int i = 0; i < N_AMP; ++i) {
#pragma HLS PIPELINE II = 1
        sv[i].re = UNIFORM_AMP;
        sv[i].im = 0.0;
    }
#endif
}

#if QIR_SV_BANKING
/// Mantıksal genlik i'yi okur (yalnızca sıralı erişen döngüler ve doğrulama
/// yüzeyi için). Banka = parity16(i), adres = i >> 1.
inline amp_t sv_read(const amp_t sv0[N_HALF], const amp_t sv1[N_HALF], int i) {
    const int adr = i >> 1;
    amp_t x;
    if (parity16(i)) x = sv1[adr];
    else             x = sv0[adr];
    return x;
}
#endif

/// Genlik çiftinin düşük indeksi: j'ye k konumunda 0 biti sokulur.
///
/// `scripts/banking_analysis.py` içindeki `pair_index` ile AYNI olmak
/// ZORUNDADIR — bankalama analizi ile uygulama aynı erişim desenini paylaşır,
/// yoksa analiz başka bir tasarımı ölçmüş olur.
inline int pair_index(int j, int k) {
    const int dusuk = j & ((1 << k) - 1);
    const int yuksek = j >> k;
    return (yuksek << (k + 1)) | dusuk;
}

}  // namespace qir
