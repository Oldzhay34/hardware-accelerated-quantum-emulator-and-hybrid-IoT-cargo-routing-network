# Feature Specification: 1. İlerleme Raporu — Chapter 1 (Introduction)

**Feature Branch**: `004-ilerleme-raporu-giris` (dal açılmadı; yalnız spec klasörü)

**Created**: 2026-10-23

**Status**: Draft

**Input**: User description: "Bölümün Bitirme Projesi Yazım Kuralları belgesine göre, CME4203 1. İlerleme Raporu için kapak sayfaları ve Chapter 1 (Introduction) hazırlanacak. Kapak sayfaları kılavuzdaki düzenin (yazı aralıkları, fontlar, içerik biçimi) aynısı olacak, yalnız bu projeye uyarlanacak. İlerleme anlatımı Form 4203P'de yazılan ilerlemeyle sınırlı kalacak (FPGA bankalaması gibi sonraki konulara girilmeyecek)."

**Kapsam dışı**: Chapter 2–7, Examination Result Form, Acknowledgements, Abstract/Özet, tablo ve şekil listeleri (nihai tez için), FPGA tasarım ve ölçüm ayrıntıları.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Kılavuza uyan bir ilerleme raporu teslim etmek (Priority: P1)

Öğrenci, danışmanına ve jüriye teslim edeceği 1. ilerleme raporunu, bölümün yazım kılavuzundaki kurallara hiç sapmadan uyan, yazdırmaya hazır tek bir belge olarak ister.

**Why this priority**: Rapor kılavuza uymazsa teslim edilemez; içerik ne kadar iyi olursa olsun biçim hatası düzeltme turu demektir.

**Independent Test**: Belge açılır; sayfa kenar boşlukları, yazı tipi, punto, satır aralığı, başlık biçimleri ve sayfa numaraları kılavuzun ilgili bölümleriyle madde madde karşılaştırılır. Sapma yoksa geçer.

**Acceptance Scenarios**:

1. **Given** hazırlanmış rapor, **When** sayfa düzeni denetlenir, **Then** A4 kağıtta sol 3,5 cm, sağ 2,5 cm, üst ve alt 3,0 cm boşluk vardır ve metin 12 punto Times New Roman, iki yana yaslı, 1,5 satır aralıklıdır.
2. **Given** rapor, **When** başlıklar incelenir, **Then** ana bölüm numarası ve adı, 2. ve 3. derece başlıklar kılavuzdaki biçim, hizalama ve boşlukları taşır ve ondalık sistemle numaralıdır (1.1, 1.2 …).
3. **Given** rapor, **When** sayfa numaraları denetlenir, **Then** dış kapakta numara yoktur, iç kapakta numara görünmez, ön bölümler küçük romen rakamıyla, Chapter 1 ise 1'den başlayan rakamla sayfa altı ortadadır.

---

### User Story 2 - Kapak sayfalarının kılavuzdakiyle aynı görünmesi (Priority: P1)

Öğrenci, dış ve iç kapağın kılavuzdaki örnekle aynı yazı aralıkları, fontları ve içerik düzeniyle, yalnız bu projenin bilgileriyle üretilmesini ister.

**Why this priority**: Kapaklar hocaların istediği biçimde hazırlanmış örnekten alınacak; en görünür biçim denetimi budur.

**Independent Test**: Kapaklar kılavuzdaki kapaklarla yan yana konur; satır konumları, punto ve kalınlık aynıdır, yalnızca metin farklıdır.

**Acceptance Scenarios**:

1. **Given** dış kapak, **When** kılavuzdakiyle karşılaştırılır, **Then** kurum, bölüm, başlık, yazar, danışman, tarih ve yer aynı sırada, aynı puntoda ve koyu yazılmıştır; yazar soyadı ve yer büyük harftir.
2. **Given** iç kapak, **When** incelenir, **Then** dış kapaktaki bilgilere ek olarak çalışma türü (B.Sc.) belirtilmiştir.
3. **Given** kapaklar, **When** içerik okunur, **Then** proje adı, yazar (Olcay KARAHASAN), danışman (Dr. Öğr. Üyesi Şerife YILMAZ), ay-yıl (October, 2026) ve İZMİR doğrudur.

---

### User Story 3 - Chapter 1'in gerçek ilerlemeyi dürüstçe anlatması (Priority: P1)

Öğrenci, Chapter 1'in altı alt bölümünün (1.1–1.6) projeyi tanıtmasını ve ilerlemeyi yalnızca Form 4203P'de yazılan tamamlanmış işlerle sınırlı anlatmasını ister.

**Why this priority**: Rapor, danışmana "ne bitti" sorusunu cevaplar; fazla ya da eksik iddia hem değerlendirmeyi hem de projenin ölçüm dürüstlüğü ilkesini zedeler.

**Independent Test**: Chapter 1'deki her "yapıldı" ifadesi Form 4203P'deki dört maddeyle eşleştirilir; formda olmayan hiçbir tamamlanmış iş ve ölçüm sonucu raporda yoktur.

**Acceptance Scenarios**:

1. **Given** Chapter 1, **When** tamamlanan işler aranır, **Then** yalnızca şunlar geçer: literatür taraması; QUBO formülasyonu ve ceza katsayısı kalibrasyonu; Python referans statevector gerçekleştirimi ve Qiskit ile çapraz doğrulama; OpenStreetMap İstanbul verisi, OSRM kurulumu ve mesafe matrisi hattı.
2. **Given** Chapter 1, **When** donanım konuları aranır, **Then** FPGA bankalaması, bellek portu, kart ölçümleri, gecikme/enerji sonuçları ve kart karşılaştırmaları bulunmaz; FPGA, hibrit IoT ağı ve bulut uygulaması yalnızca projenin planlanan hedefleri olarak, sonuç iddiası olmadan anılır.
3. **Given** Chapter 1, **When** iddialar okunur, **Then** rota optimizasyonunu hızlandırma ya da donanımın genel olarak üstün olduğu gibi desteklenmeyen hiçbir ifade yoktur.
4. **Given** Chapter 1, **When** alt bölümler sayılır, **Then** 1.1 Background Information, 1.2 Problem Definition, 1.3 Motivation, 1.4 Goal/Contribution, 1.5 Project Scope, 1.6 Standards, Ethics, Constraints and Conditions kılavuzdaki sırayla bulunur.

---

### User Story 4 - Alıntı ve kaynakçanın kurala uyması (Priority: P2)

Öğrenci, metin içi atıfların ve kaynakça listesinin APA stilinde olmasını ister; atıf yapılan her kaynak listede, listedeki her kaynak metinde yer alır.

**Why this priority**: Kılavuz intihal ve atıf kurallarını açıkça şart koşuyor.

**Independent Test**: Metindeki atıflar ile kaynakça listesi karşılıklı taranır.

**Acceptance Scenarios**:

1. **Given** Chapter 1'deki atıflar, **When** kaynakça ile eşlenir, **Then** her atıf listede, her kaynak metinde vardır ve liste alfabetiktir.
2. **Given** kaynakçadaki her kaynak, **When** doğrulanır, **Then** künyesi gerçek bir yayına aittir; doğrulanamayan kaynak yazılmaz.

### Edge Cases

- Alt başlık sayfa sonuna düşerse onu en az iki satır metin izlemeli ya da alt başlık yeni sayfaya geçmelidir.
- Bir tablo veya şekil kullanılırsa metinde önce anılmalı, "Table 1.1" / "Figure 1.1" biçiminde numaralanmalıdır; şekil en az 9 cm genişliğinde olmalıdır.
- Kaynak bulunamayan bir bilgi için kaynak uydurulmaz; ifade yazılmaz ya da doğrulanamadığı belirtilir.
- Rapor dili İngilizcedir; Türkçe karakterli özel adlar (İZMİR, KARAHASAN, YILMAZ) doğru yazılır.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Belge A4 kağıtta, sol 3,5 cm, sağ 2,5 cm, üst 3,0 cm, alt 3,0 cm boşlukla hazırlanmalıdır.
- **FR-002**: Metin 12 punto Times New Roman, iki yana yaslı, 1,5 satır aralıklı olmalı; paragrafın ilk satırı 0,5 cm içeriden başlamalı, paragraflar arasında bir boş satır bulunmalıdır.
- **FR-003**: Başlık biçimleri kılavuz §3.2–3.3'e uymalıdır: ana bölüm numarası ve adı ortalı, büyük harf, koyu; 2. derece başlık sola dayalı, kelime baş harfleri büyük, koyu; 3. derece başlık ek olarak italik; boşluklar paragraf ayarıyla verilmelidir.
- **FR-004**: Dış kapak ve iç kapak kılavuzdaki kapaklarla aynı yazı aralığı, punto, kalınlık ve içerik sırasında olmalı; yalnızca proje bilgileri değişmelidir. Kapaktaki tüm yazılar koyudur.
- **FR-005**: Sayfa numaralandırma kılavuz §3.4'e uymalıdır (dış kapak numarasız, iç kapak numarası gizli, ön bölüm küçük romen, Chapter 1 rakam 1'den).
- **FR-006**: Belgede sırasıyla dış kapak, iç kapak, içindekiler (Contents), List of Tables, List of Figures ve Chapter 1 (1.1–1.6) bulunmalı; kılavuzdaki Examination Result Form, Acknowledgements ve Abstract/Özet bu ilerleme raporunda yer almamalıdır. Listeler içindekilerle aynı biçimde (kalın başlık, sağda "Page", noktalı çizgi ve sayfa numarası) ve romen sayfa numarasıyla (iii, iv) verilmeli, içindekilerde de adları görünmelidir.
- **FR-007**: Chapter 1'de tamamlanan iş olarak yalnızca Form 4203P'de yazılan dört madde anlatılmalıdır; FPGA donanım tasarımı ve kart ölçümü ayrıntısı, bankalama, gecikme ve enerji sonuçları raporda bulunmamalıdır.
- **FR-008**: Yapılmamış ya da henüz sonuç vermemiş bir iş "tamamlandı" diye yazılmamalıdır; hedefler hedef olarak ayrıştırılmalıdır.
- **FR-009**: Metin içi atıflar ve kaynakça APA stilinde (parenthetical ya da narrative) olmalı, kaynakça alfabetik olmalı, ilk satır sola dayalı, sonraki satırlar 0,5 cm girintili olmalıdır.
- **FR-011**: Goal/Contribution bölümü yalnız ilk aşamayı değil, projenin bütününü hedef olarak anlatmalıdır: FPGA emülatörü ve değerlendirmesi, ESP32 araç düğümleriyle hibrit IoT ağı (MQTT, yerel broker ve bulut uygulamasına güvenli tünel), Railway üzerinde çalışan bulut uygulaması (kayıt sistemi, API, aynı gün/ertesi gün kararı veren makine öğrenmesi karar motoru, rol tabanlı panel) ve klasik referans çözücü. Bu parçalar "planlanan" olarak yazılmalı, tamamlanmış iş gibi sunulmamalıdır.
- **FR-012**: Bir paragraf sayfa sonunda bölünüyorsa her iki sayfada da en az 3 satırı bulunmalıdır; 3 satırdan az kalacaksa paragraf bütün olarak sonraki sayfaya geçmelidir (Word'ün varsayılan 2 satırlık yetim/dul denetimi yeterli sayılmaz).
- **FR-010**: Rapor yazdırmaya hazır tek bir belge olarak teslim edilmeli; kağıdın arka yüzü kullanılmamalı (tek taraflı baskı), boş sayfa üretmemelidir.

### Key Entities

- **Rapor**: Kapaklar, içindekiler ve Chapter 1'den oluşan tek belge; sahibi öğrenci, danışmanı Dr. Öğr. Üyesi Şerife YILMAZ.
- **Form 4203P ilerleme listesi**: Raporda "tamamlandı" diyebilmenin tek kaynağı olan dört maddelik liste.
- **Kaynak**: Metinde atıf yapılan, kaynakçada künyesi bulunan, doğrulanmış bir yayın.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Kılavuzdaki biçim kurallarının (kenar boşlukları, yazı tipi, punto, hizalama, satır aralığı, başlık ve sayfa numarası biçimi) %100'ü, belgenin sayfa ve stil bilgisinden denetlendiğinde sağlanır.
- **SC-002**: Kapaklarda kılavuzdan farklı olan tek unsur metindir; punto, kalınlık ve satır sırası farkı sıfırdır.
- **SC-003**: Chapter 1'deki tamamlanmış iş iddialarının %100'ü Form 4203P'deki dört maddeden birine karşılık gelir; formda olmayan iş ya da sonuç iddiası sıfırdır.
- **SC-004**: Atıfların %100'ü kaynakçada, kaynakçanın %100'ü metinde bulunur; doğrulanmamış kaynak sayısı sıfırdır.
- **SC-005**: Belge yazıcıdan alındığında boş sayfa üretmez ve sayfa sayısı beklenenle aynıdır.
- **SC-006**: Sayfa sonunda bölünen paragrafların %100'ünün her iki parçası en az 3 satırdır.
- **SC-007**: List of Tables ve List of Figures'taki her girdi, metindeki bir tablo ya da şekil başlığına ve doğru sayfa numarasına karşılık gelir; metinde numaralı her tablo ve şekil listede bulunur.

## Assumptions

- Raporun dili İngilizcedir (kılavuz şart koşuyor).
- Öğrenci ve danışman bilgileri Form 4203P'deki gibidir: Olcay KARAHASAN (2023510056); danışman formda "Dr. Öğr. Şerife YILMAZ" yazılı, kapakta unvan "Dr. Öğr. Üyesi" olarak tam yazılır (öğrenciye teyit ettirilir).
- Kapak tarihi "October, 2026", yer İZMİR'dir.
- Proje başlığı Form 4203P'de kullanılan başlıktır (yazım hatası "Accelareted" düzeltilmiş olarak "Accelerated").
- Kılavuzda Chapter 1 için ayrı bir örnek metin yoktur; yalnızca altı alt bölümün başlığı ve kılavuzun kendi giriş paragrafı vardır. Bölüm içeriğinin kapsamı, başlıkların anlamından ve projenin gerçek durumundan türetilir.
- İçindekiler yalnızca bu raporda bulunan bölümleri kapsar.
- Rapora girecek kaynaklar bu oturumda doğrulanabilenlerle sınırlıdır.
