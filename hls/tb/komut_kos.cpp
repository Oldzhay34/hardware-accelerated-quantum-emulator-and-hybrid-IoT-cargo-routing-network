// Komut arayuzunun C-sim hedefi (agent/komut.py, FR-HW-10).
//
// Kodlanmis register word'lerini okur, GERCEK cekirdegi (`qir_kernel`) cagirir,
// `beklenen_deger`in IEEE-754 bit desenini yazar. Olcekleme, faz ve aci
// hesabi YOKTUR: tek kaynak agent/encoder.py'dir.
//
// Girdi : <adet>, sonra program basina 1095 tam sayi:
//         cost 272 | phases 816 | cos_beta 3 | sin_beta 3 | p 1
// Cikti : program basina bir satir, bit deseni (ondalik uint32)
#include <cstdio>
#include <cstring>
#include <fstream>

#include "../src/qir_types.hpp"
#include "../src/gates_diagonal.hpp"
#include "../src/qir_kernel.hpp"

namespace {
// Q1.17 word -> double. `agent/encoder.py::word_reale` ile ayni.
double word_reale(long w) {
    long q = w & 0x3FFFFL;
    if (q >= (1L << 17)) q -= (1L << 18);
    return double(q) / double(1L << 17);
}
}  // namespace

int main(int argc, char** argv) {
    static_assert(qir::N_QUBITS == 16 && qir::P_MAX == 3 && qir::REAL_BITS == 18,
                  "register haritasi n=16, p<=3, Q1.17 icindir");
    if (argc != 3) { std::fprintf(stderr, "kullanim: komut_kos <girdi> <cikti>\n"); return 2; }
    std::ifstream g(argv[1]);
    std::ofstream c(argv[2]);
    int adet = 0;
    if (!(g >> adet) || !c) { std::fprintf(stderr, "HATA: dosya acilamadi\n"); return 1; }

    static qir::cost_scaled_t cost;
    static qir::cost_phases_t phases[qir::P_MAX];
    qir::real_t cb[qir::P_MAX], sb[qir::P_MAX];
    const int N = qir::N_QUBITS;
    long w = 0;
    for (int i = 0; i < adet; ++i) {
        for (int k = 0; k < N; ++k) { g >> w; cost.h[k] = qir::real_t(word_reale(w)); }
        for (int a = 0; a < N; ++a)
            for (int b = 0; b < N; ++b) { g >> w; cost.J[a][b] = qir::real_t(word_reale(w)); }
        for (int r = 0; r < qir::P_MAX; ++r) {
            for (int k = 0; k < N; ++k) { g >> w; phases[r].h[k] = qir::phase_t(uint64_t(w)); }
            for (int a = 0; a < N; ++a)
                for (int b = 0; b < N; ++b) { g >> w; phases[r].J[a][b] = qir::phase_t(uint64_t(w)); }
        }
        for (int r = 0; r < qir::P_MAX; ++r) { g >> w; cb[r] = qir::real_t(word_reale(w)); }
        for (int r = 0; r < qir::P_MAX; ++r) { g >> w; sb[r] = qir::real_t(word_reale(w)); }
        int p = 0;
        if (!(g >> p)) { std::fprintf(stderr, "HATA: program %d eksik\n", i); return 1; }
        // Cekirdek gecersiz p'de cikisi DEGISTIRMEZ (K-2); burada sessiz gecilmez.
        if (p < 1 || p > qir::P_MAX) { std::fprintf(stderr, "HATA: p=%d\n", p); return 1; }

        float bd = 0.0f;
        qir_kernel(phases, cb, sb, cost, p, bd);
        unsigned int bits;
        std::memcpy(&bits, &bd, sizeof(bits));
        c << bits << "\n";
    }
    return c ? 0 : 1;
}
