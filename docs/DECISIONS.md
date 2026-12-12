# Decisions

## 2026-11-10 — Golden set 50 soruyla başlar

**Status:** Accepted

- **Context:** README 50 soru diyor, rehber 100 öneriyor. 50 soruda tek bir sorunun düşmesi recall@10'u yaklaşık 2 puan oynatır ve "1 puan" eşiğini tek başına aşar.
- **Options:** 50 · 100 · 50 ile başlayıp ölçünce karar vermek
- **Decision:** 50 soruyla başlanacak. Gerekirse CP-05'ten sonra büyütülecek.
- **Rationale:** Takvim sıkışık. Eşiğin gerçek hassasiyeti ölçülmeden 100 soruya emek harcamak tahmine dayanır.
- **Revisit when:** CP-05'te kapı tek soruluk değişimlerde gereksiz yere kırılıyorsa.

## 2026-11-10 — Kapsam: ürün katmanı yok

**Status:** Accepted

- **Context:** Rehberdeki Hybrid RAG projesi API, dashboard, Docker, demo, dedup ve çok formatlı loader da içeriyor. Ship gate bunların hiçbirini istemiyor ve bütçe ~48 saat.
- **Decision:** Bunlar kapsam dışı. LLM-as-judge ile citation doğrulama P2'ye kalıyor. P1'de yalnızca "citation getirilen bir chunk'a işaret ediyor mu?" kontrolü yapılacak.
- **Rationale:** Bütçe ship gate'e harcanmalı. LLM ile doğrulama P2'nin konusuyla çakışıyor.
- **Revisit when:** Ship gate erken kapanırsa.

## 2026-11-10 — CI kapısı baseline'dan hemen sonra

**Status:** Accepted

- **Context:** Rehberde kapı sonda kuruluyor.
- **Decision:** Kapı CP-05'te, dense baseline'dan hemen sonra kurulacak.
- **Rationale:** Hybrid ve reranker kapıdan geçen gerçek değişiklikler olur ve kapı birden fazla kez sınanır.
- **Consequences:** Embedding'lerin CI'da nasıl üretileceği CP-05'te çözülmeli, çünkü GitHub Actions'ta Ollama yok.

## 2026-11-12 — Korpus: futbol ve basketbol kural kitapları

**Status:** Accepted. Dil: İngilizce doküman ve sorular (learner kararı, gerekçe belirtilmedi). Sürüm önerisi: IFAB 2026/27 + FIBA 2026 v1.1 (resmi URL'ler 2026-11-12'de PDF döndü). Kullanıcı senaryosu açık.

- **Context:** CP-01 korpusu birbirine bağlı, sınırı net ve tam terim içeren dokümanlar istiyor. Golden set'in cevaplarını insan doğrulamalı.
- **Options:** PostgreSQL docs · Kubernetes docs · GDPR + EDPB · futbol/basketbol kural kitapları (IFAB Laws of the Game + FIBA Official Basketball Rules) · futbol/basketbol Wikipedia makaleleri
- **Decision:** Kural kitapları (IFAB + FIBA).
- **Rationale:** "Seçenek A benim için uygundur. 50'sini de doğrularım." (learner)
- **Consequences:** İki metin de telifli, yeniden dağıtım izni yok (IFAB ve FIBA notları, 2026-11-12 aramasıyla). Metin repoya girmez, resmi kaynaktan indiren script olur. Kaynaklar PDF; PDF loader kapsam dışıydı, bu çelişki çözülmeli.
- **Revisit when:** Resmi PDF'lerden temiz metin çıkarılamazsa.

## 2026-11-12 — Golden set soruları Claude taslağı, insan doğrulaması

**Status:** Accepted

- **Context:** README ship gate "elle yazılmış" diyordu. Rehber (S6) insanın gözden geçirdiği, modelin tek seferde uydurmadığı bir set istiyor. Learner 50 soruyu kendisi yazmak istemedi, iki sporu da bildiğini söyledi.
- **Options:** Hibrit + köken alanı · hepsini Claude yazar, learner inceler · hepsini learner yazar
- **Decision:** Hepsini Claude yazar, learner her birini PDF'e karşı inceler.
- **Rationale:** "Anlamsız bir iş olur benim yazmam, sen yaz ben incelerim, bu iki sporun da her şeyini biliyorum." (learner)
- **Consequences:** README ship gate ifadesi güncellendi. Bilinen sınır: model yazımı sorular metnin kelimelerine yakın olabilir, BM25 ve recall'u şişirebilir. Bu, README'nin "neler çalışmadı" bölümüne yazılacak.
- **Revisit when:** İncelemede soruların çoğu düzeltme gerektirirse.

## 2026-11-12 — Etiket birimi ve eşleşme kuralı

**Status:** Accepted

- **Context:** Chunk ID'leri chunking stratejisine göre değişir. Golden set üç stratejide de geçerli kalmalı (ROADMAP riski "Etiket birimi").
- **Options:** Tam içerme (learner'ın ilk seçimi) · herhangi bir örtüşme · eşikli örtüşme · birlikte tam kapsama
- **Decision:** Etiket, kural kitabının en küçük alt madde adresi (`FIBA:41.1`, `IFAB:7.1`). Çok kaynaklı soruda birden fazla adres, cevapsız soruda boş liste. Eşleşme kuralı "birlikte tam kapsama": ilk k chunk etiketlenen maddenin tamamını birlikte kapsıyorsa bulundu. Çok kaynaklıda her adres ayrı ayrı kapsanmalı. Kuralın tanımı README'ye yazılır.
- **Rationale:** Claude'un önerisi, learner onayladı (learner kendi gerekçesini yazmadı). Tam içerme, FIBA'da alt maddelerin ~%17'si 500 karakteri aştığı (kaba regex ölçümü) ve 229 karakterlik medyan bir maddenin 500'lük sabit chunk'a sığma olasılığı ~%54 olduğu için sabit boyutlu chunking'i kural yüzünden cezalandırırdı.
- **Consequences:** CP-03'te chunk metadata'sı ve golden set etiketleri kaynak metindeki karakter konumlarına eşlenebilmeli. "Kısmi" kapsama (çok kaynaklıda tek adres bulunması) CP-02'de karara bağlanacak.
- **Revisit when:** Karakter konumu eşlemesi PDF metin çıkarma yüzünden güvenilmez olursa.

## 2026-11-14 — Law önsözü için adres kuralı

**Status:** Accepted

- **Context:** Bazı IFAB kuralları numaralı bir bölümde değil, Law'un giriş metninde (1. bölümden önce) duruyor. Örnek: "A goal cannot be scored directly from a throw-in" Law 15'in başında.
- **Decision:** Önsöz metni bölüm numarasız adresle etiketlenir: `IFAB:15`, `IFAB:14`, `IFAB:6`. `IFAB:15` yalnızca önsözü gösterir, Law 15'in tamamını değil.
- **Rationale:** Claude'un önerisi, learner onayladı ("Decisions'a yazabilirsin").
- **Consequences:** CP-03'te önsöz metninin karakter aralığı, Law başlığı ile ilk numaralı bölüm arasındaki metin olarak çıkarılmalı.

## 2026-11-14 — Cevapsız sorular retrieval metriklerine girmez

**Status:** Accepted

- **Context:** Golden set'te 10 cevapsız soru var (`labels: []`). Bu sorularda isabet olabilecek bir chunk yok.
- **Options:** 0 saymak (recall'u yapay olarak en fazla 40/50 = 0.80'e sınırlar) · 1 saymak (recall'u şişirir) · ortalamaya almamak
- **Decision:** recall@k, MRR ve nDCG yalnızca etiketli 40 soru üzerinden hesaplanır. Cevapsız sorular CP-08'de "bilmiyorum" davranışı olarak ayrıca ölçülür.
- **Rationale:** "Ortalamaya girmemeleri daha doğru olur çünkü cevap yok, yanlış değil." (learner)
- **Consequences:** Sonuç tablosunda cevapsız kategori için retrieval metriği boş kalır. Metrik raporu kaç sorunun hesaba girdiğini (n) de yazmalı.

## 2026-11-14 — Çok etiketli sorularda recall katı (hepsi ya da hiç)

**Status:** Superseded (aynı gün, aşağıdaki "recall@k standart tanım" kararıyla)

- **Context:** Çok kaynaklı ve belirsiz soruların birden fazla etiketi var. Retriever etiketlerin yalnızca bir kısmını getirebilir.
- **Options:** 0 (hepsi bulunmadıkça bulunmamış) · 0.5 (bulunan etiket oranı, ders kitabındaki tanım; learner'ın ilk seçimi) · 1 (biri yeter)
- **Decision:** Soru başına recall@k = 1 yalnızca bütün etiketler ilk k'da (birlikte tam kapsama kuralıyla) kapsanmışsa, yoksa 0.
- **Rationale:** "İhtiyaç olan her şey gelmedi çünkü." (learner) Recall, "LLM'in cevap için ihtiyaç duyduğu her şey geldi mi?" sorusunu ölçer.
- **Consequences:** Kısmi ilerleme recall'da görünmez; onu nDCG gösterir. Belirsiz sorularda da tüm okumaların maddeleri gelmeli. README'de recall tanımının ders kitabındakinden (kısmi) farklı olduğu yazılmalı.

## 2026-11-14 — recall@k standart tanım

**Status:** Accepted

- **Context:** Learner tasarım sorularının alıştırma olmasını, projenin rehber ve alan standardıyla ilerlemesini istedi. Rehberler (S6, P15) recall@k'yı tanımlamıyor. Standart bilgi erişimi tanımı (Manning ve ark., Introduction to Information Retrieval, bölüm 8): bulunan ilgili öğe / toplam ilgili öğe.
- **Decision:** Soru başına recall@k = ilk k'da kapsanan farklı etiket sayısı / sorunun etiket sayısı. Metrik, etiketli soruların ortalaması. q002'de iki etiketten biri bulunursa 0.5.
- **Rationale:** Standart tanım; CI kapısındaki "recall@10" de bu tanımla okunur. Katı "LLM cevap verebilir mi?" görünümü gerekirse ek bir metrik olarak (ör. tam bulma oranı) raporlanabilir.
- **Consequences:** Tek etiketli sorularda değer 0 ya da 1, çok etiketlilerde kesirli.

## 2026-11-15 — Geçersiz k için hata fırlatılır

**Status:** Accepted

- **Context:** Python negatif slice'ı hata saymaz: `ranked[:-1]` son eleman hariç hepsini verir. Guard'sız `reciprocal_rank(q001, k=-1)` 0.333 döndürdü (ölçüldü). `recall_at_k` ise `k <= 0` için 0.0 döndürüyor.
- **Options:** `k <= 0` → 0.0 (sessiz, recall ile tutarlı) · `k <= 0` → `ValueError` (yüksek sesle)
- **Decision:** Metrik fonksiyonları `k <= 0` için `ValueError` fırlatır.
- **Rationale:** "0.0 bana risk gibi geliyor, uzun vadede yanlış bir sonuca vardırabilir." (learner)
- **Consequences:** `recall_at_k` da aynı davranışa çekilmeli ve guard'lar testle korunmalı. `ndcg_at_k` aynı kuralla yazılır.

## 2026-11-23 — Kaynağa özel PDF çıkarıcı kapsamda, genel loader dışarıda

**Status:** Accepted

- **Context:** 2026-11-10 kapsam kararı PDF/HTML loader'ı dışarıda bırakıyordu, ama 2026-11-12'de seçilen iki kaynak da PDF. CP-03 deneyinde (BUGLOG 2026-11-23) pypdf `extract_text` IFAB'da Law sayfalarını okuma sırasında verdi (Law 1→17, gövde soldan sağa). Diyagram sayfalarında sıra karışık, metinde sayfa numarası, tekrar eden başlık ve bağ harfi (`ﬁ`) gürültüsü var.
- **Options:** Genel çok formatlı loader · yalnızca IFAB ve FIBA PDF'leri için özel çıkarıcı ve temizleyici · metni elle hazırlamak
- **Decision:** Genel loader kapsam dışı kalır. IFAB ve FIBA PDF'leri için pypdf ile çalışan, bu iki belgeye özel bir çıkarıcı ve temizleyici kapsama girer. Madde haritası ve chunk'lar aynı temiz metin sürümünden üretilir.
- **Rationale:** "İşimizi kolaylaştırdığını düşünüyorum, sıralı olması falan; pypdf aracı işimize yarıyor bu projede." (learner)
- **Consequences:** FIBA çıkarımı bu deneyde sınanmadı, çıkarıcının ilk kontrolü FIBA olacak. Temizlik kuralı değişirse harita ve chunk'lar yeniden üretilir. Çıkarılan metin telif nedeniyle `corpus/` altında yerel kalır.
- **Revisit when:** Etiketlenen bir madde sırası karışık bir sayfaya (ör. IFAB 115-118) düşerse.

## 2026-12-07 — Bölünmüş madde, tamamlandığı sırada bulunmuş sayılır

**Status:** Accepted

- **Context:** "Birlikte tam kapsama" kuralında bir madde birden çok chunk'a bölünebiliyor ve parçalar farklı sıralarda gelebiliyor.
- **Decision:** Etiketin sırası, maddeyi tamamlayan chunk'ın sırasıdır (parçalar 2 ve 5'te → 5).
- **Rationale:** "Aradığımız madde A + B olduğu için 5. sırada aradığımız maddeyi bulmuş oluyoruz." (learner)
- **Consequences:** Bu örnekte recall@3 = 0, recall@5 = 1, RR = 0.2.
- **Ek (2026-12-07):** Kapsamada boşluk karakterleri (`\n` dahil) aranmaz; chunker'lar bölümler arasındaki satır sonunu hiçbir chunk'a koymuyor.

## 2026-12-07 — Metrikler tamamlanma sıralarını alır

**Status:** Accepted

- **Context:** Bir chunk iki etiketi aynı sırada tamamlayabiliyor; `ranked: list[str]` her sırada tek kimlik taşıyor.
- **Options:** Etiket başına tamamlanma sırası (`[3, 3, None]`) · her sıra için etiket kümesi
- **Decision:** Metrik fonksiyonları etiket başına tamamlanma sırası listesini alır.
- **Rationale:** "completion_rank zaten bir sıra listesi üretiyor; yapay bir ranked listesine çevirip geri açmak gereksiz bir ara katman." (learner)
- **Consequences:** `metrics.py` ve testleri değişecek. nDCG'de aynı sırada birden çok etiket durumu ayrıca karara bağlanacak.

## 2026-12-07 — nDCG'de IDCG = etiket sayısı

**Status:** Accepted

- **Context:** Tek chunk iki etiketi tamamlayınca eski IDCG ile nDCG 1.23 çıkıyordu.
- **Options:** IDCG = etiket sayısı · aynı sıradakileri tek puan saymak · sonucu 1'de kesmek
- **Decision:** IDCG = etiket sayısı.
- **Rationale:** "Her chunk stratejisini aynı mutlak mükemmellik ölçeğine göre kıyaslamak gerekir." (learner)
- **Consequences:** Etiketler ayrı chunk'lardaysa en iyi sonuç bile 1.0 altında kalır ([1, 2] → 0.815). Standart nDCG'den sapma; README'de belirtilmeli.

## 2026-12-07 — Dense arama: tek liste, yabancı kitap sırasını korur

**Status:** Accepted

- **Context:** `completion_rank` yalnızca aralık görüyor; FIBA'nın 1000-1600'ü IFAB maddesini "tamamlayabiliyor".
- **Options:** Yabancı satırı silmek · satırı yerinde bırakıp aralığını boşaltmak. (Tek ortak liste Claude'un önerisi, learner onayladı.)
- **Decision:** İki kitabın chunk'ları tek listede sıralanır. Etiket sırası bulunurken öbür kitabın chunk'ı `(0, 0)` olur.
- **Rationale:** İlk 3 chunk verilseydi madde elde olmazdı, 4. sıra gerekliydi (learner). Silmek sırayı 3'e çekerdi.
- **Consequences:** Yanlış kitabın chunk'ları ilk k'da yer kaplar ve metriklere yansır.

## 2026-12-07 — Golden v2: `IFAB:12.4` alt bölümlere daraltıldı

**Status:** Accepted

- **Context:** `IFAB:12.4` (13 bin karakter) 31-34 chunk istiyor, ilk 10'da hiçbir yöntemle tamamlanamıyor. Etiket "cevap geldi" ile "gelmedi"yi ayırt edemiyor (q004, q013, q029).
- **Options:** Olduğu gibi bırakıp README'de sınır olarak yazmak · cevabın olduğu kısma daraltmak
- **Decision:** Daraltmak. q013 → `IFAB:12.4/celebration`, q029 ve q004 → `IFAB:12.4/sending-off` (alt bölümün tamamı).
- **Rationale:** "Cevabın olduğu kısma daraltmak daha mantıklı." (learner)
- **Consequences:** Etiket sonuçlar görüldükten **sonra** değişti. `golden/v1.jsonl` korunuyor, iki versiyonun sonucu da raporlanır. Alt bölüm sınırları `clause_map.SUBSECTIONS` içinde elle tanımlı.
- **Ölçüm (2026-12-07):** v1 ve v2 tabloları birebir aynı: yeni etiketler de ilk 10'da tamamlanmıyor. q013 gereken chunk sıraları: structure [1, 70], fixed [1, 3, 57]. q029: structure [244, 331, 449], fixed [15, 262, 451, 559]. Etiketin değeri sonraki konfigürasyonlarda görülecek.
- **Doğrulama (2026-12-07):** Learner q004, q013, q029'un yeni etiketlerini IFAB PDF'inde (görüntüleyici s.62) kontrol etti.

## 2026-12-11 — CI kapısı: yerelde ölç, CI'da parmak izi ve eşik kontrolü

**Status:** Accepted

- **Context:** CI'da telifli korpus ve Ollama yok, retrieval orada yeniden hesaplanamıyor.
- **Options:** Sonucu yerelde üretip commit'lemek · CI'da korpus indirip Ollama kurmak (indirme erişimi doğrulanmadı)
- **Decision:** `evaluate --save` yerelde `results/latest.json` yazar; CI parmak izini ve `recall@10`'un `baseline.json`'dan 0.01'den fazla düşmediğini kontrol eder. (Claude önerisi, learner onayladı.)
- **Rationale:** Learner: hesap CI'da yapılamıyorsa kendi makinesinde yapılmalı; bozuk sonuçlu PR kabul edilmemeli.
- **Consequences:** Kapı kazara bozulmayı yakalar, elle düzenlenmiş `latest.json`'u yakalamaz. Parmak izine Ollama model sürümü ve PDF içeriği girmez. 40 soruda tek soru kaybı bile eşiği aşar.
- **Kanıt (2026-12-12):** `main` yeşil; bozuk PR kırmızı yandı ve merge edilmeden kapatıldı: https://github.com/bartugenccan/groundtruth/pull/1 (commit f53c597; learner gözledi).
- **Sınır:** Eşik 0.01, golden set 40 cevaplanabilir soru: tek etiketli bir sorunun düşmesi ortalamayı 0.025 oynatır, yani kapı "herhangi bir soru kaybı" düzeyinde hassas.
