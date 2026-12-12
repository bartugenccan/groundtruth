# ROADMAP: groundtruth (P1)

> **Durum: Onaylandı (2026-11-10).** Kararlar: [DECISIONS.md](DECISIONS.md).

## Project
- **Purpose:** Bir retrieval değişikliğinin (chunk boyutu, hybrid, reranker) işe yarayıp yaramadığını sayıyla kanıtlayan bir RAG ve eval harness'i.
- **Target outcome:** README'deki ship gate'in altı maddesi kanıtla kapanmış olmalı.
- **Current state:** 2026-11-10 itibarıyla kod yok, commit yok. `docs/BUGLOG.md` boş. Ollama'da `nomic-embed-text` ve `qwen3:4b` kurulu.
- **Stack / runtime:** Python 3.14, Ollama (yerel embedding ve üretim), pytest. Vector store, BM25 kütüphanesi ve reranker kararları ilgili checkpoint'te verilecek.
- **Constraints:** ~48 saat, bitiş 3 Aralık. GTX 1080 Ti 11 GB, 16 GB RAM. Ücretli API yok. Guester verisi yok. Repo public olacak.
- **Out of scope:** FastAPI servisi, dashboard, Docker, demo videosu, near-duplicate tespiti ve genel çok formatlı loader (IFAB ve FIBA PDF'lerine özel çıkarıcı kapsamda, bkz. DECISIONS 2026-11-23). LLM-as-judge ile citation doğrulama P2 judge-gate'e kaldı. P1'de citation'ın getirilen chunk'lardan birine işaret ettiği deterministik olarak kontrol edilir.

## Learning objectives
- Embedding ve kosinüs benzerliğini elle hesaplayıp açıklayabilmek.
- recall@k, MRR ve nDCG'yi elle hesaplamak ve hangisinin hangi soruya cevap verdiğini söylemek.
- Dense, BM25, RRF ve cross-encoder reranker'ın ne zaman kazanıp ne zaman kaybettiğini kanıtla göstermek.
- Retrieval hatasını generation hatasından ayırmak (faithfulness ayrı raporlanır).
- Küçük bir eval setinde regresyon eşiğinin istatistiksel sınırını bilmek.

## Checkpoints

| ID | Checkpoint | Outcome | Dependencies | ~Saat | Implementation | Learning |
|---|---|---|---|---|---|---|
| CP-00 | Embedding deneyi | İki cümlenin embedding'i alınmış, kosinüs elle hesaplanmış, boyut ve süre ölçülmüş | — | 1 | Done | Passed |
| CP-01 | Korpus ve golden set v1 | Korpus seçilmiş, gerekçesi yazılmış. 50+ soru 4 kategoride, chunk'tan bağımsız etiketli, versiyonlu dosyada | CP-00 | 7 | Done | Passed |
| CP-02 | Metrik çekirdeği | recall@k, MRR, nDCG fonksiyonları, elle hesaplanmış örneklere karşı pytest ile doğrulanmış | CP-01 | 3 | Done | Passed |
| CP-03 | Ingestion ve 3 chunking | Sabit boyut, yapıya duyarlı ve semantic chunking seçilebilir. Chunk metadata'sı golden set etiketine eşlenebiliyor | CP-01 | 6 | Done | Passed |
| CP-04 | Dense baseline | Uçtan uca ilk sonuç satırı: dense × 3 chunking, kategori bazında metrikler | CP-02, CP-03 | 4 | Done | Passed |
| CP-05 | CI kapısı | recall@10 baseline'dan 1 puandan fazla düşerse kırmızı. Bilerek bozulan bir değişiklikle kırmızı yandığı gösterilmiş | CP-04 | 4 | Done | Not assessed |
| CP-06 | BM25 ve RRF hybrid | Hybrid ve dense karşılaştırması tabloda, kapıdan geçen bir değişiklik olarak | CP-05 | 4 | Not started | Not assessed |
| CP-07 | Reranker | Reranker açık/kapalı, kalite ve gecikme birlikte ölçülmüş | CP-06 | 5 | Not started | Not assessed |
| CP-08 | Generation, citation, "bilmiyorum" | Citation'lı cevap, cevapsız sorularda yapılandırılmış ret. Faithfulness ve answer relevance retrieval'dan ayrı raporlanıyor | CP-07 | 6 | Not started | Not assessed |
| CP-09 | Rapor ve hata analizi | Sonuç tablosu, takası yazılmış öneri, hâlâ başarısız 5 sorunun nedeni | CP-08 | 4 | Not started | Not assessed |

Ship gate eşlemesi: golden set → CP-01 · 3 konfigürasyon → CP-04/06/07 · tablo ve öneri → CP-09 · CI kapısı → CP-05 · 5 soru analizi → CP-09 · README → CP-09 sonrası paketleme.

Break her checkpoint'in içinde yapılır, ayrı bir faz değildir. Beklenti önce `docs/BUGLOG.md`'ye yazılır.

## Sıralama gerekçesi
- **Eval önce gelir.** Golden set ve metrikler (CP-01, CP-02) retrieval kodundan önce yazılır. Böylece ilk retrieval satırı yazıldığında ölçülebilir olur.
- **CI kapısı erken.** Rehberde sonda duruyor. Burada baseline'dan hemen sonra geliyor, böylece hybrid ve reranker kapıdan geçen gerçek değişiklikler olur.

## Risks and open questions
- **Takvim:** W1 neredeyse bitti ve henüz commit yok. Kalan ~23 gün içinde yaklaşık 44 saat iş var.
- **Golden set boyutu:** 50 soruyla başlanacak. 50 soruda tek bir sorunun düşmesi recall@10'u yaklaşık 2 puan oynatabilir. CP-05'te eşiğin hassasiyeti ölçülecek, gerekirse set büyütülecek.
- **Etiket birimi:** Karara bağlandı (2026-11-12): madde adresi + "birlikte tam kapsama". Bkz. DECISIONS.
- **Uzun etiketler (2026-11-23):** Madde haritasında etiket uzunluğu medyanı 394 karakter, 42 etiketin 14'ü 500'ün üstünde. `IFAB:12.4` (Disciplinary action) 13.044 karakter: 500'lük chunk'larla en az 27 chunk ister, birlikte tam kapsamayla recall@10'da hiç bulunamaz. `IFAB:3.2` (2.704) ve `IFAB:12.2` (2.371) da küçük chunk'larda zor. CP-04'te karar: etiketi alt başlığa daraltmak ya da sınırı kabul edip README "neler çalışmadı"ya yazmak.
- **CI'da Ollama:** GitHub Actions'ta embedding nasıl üretilecek (önbellek, sabitlenmiş sonuçlar, yerel hook)? CP-05'te karar verilecek.
- **Donanım ve sürüm:** Reranker modelinin 1080 Ti'da ve Python 3.14 ile çalıştığı doğrulanmadı. Ollama'nın rerank desteği de doğrulanmadı. CP-07'den önce küçük bir deneyle doğrulanacak.
- **Korpus:** Rehber somut bir kullanım senaryosunun akılda kaldığını söylüyor. Korpus seçimi ve senaryo senin kararın.

## Progress notes
- 2026-11-10: Roadmap taslağı rehberden (S6 #04, P15 #6) ve README'den çıkarıldı ve onaylandı. Sıradaki: CP-00.
- 2026-11-12: CP-00 bitti. nomic-embed-text: 768 boyut, normalize vektörler (norm 1.0), cold ~4 s / warm 38 ms. cos(A,B)=0.78, cos(A,C)=0.31, aynı kelimeler ve farklı anlamla cos(A,D)=0.96 (bulgu adayı, BUGLOG). Sıradaki: CP-01.
- 2026-11-12: CP-01 sürüyor. Korpus: IFAB 2026/27 + FIBA 2026 v1.1 (İngilizce, telifli, repoya girmez). Etiket: madde adresi + "birlikte tam kapsama". `golden/v1.jsonl` taslağı: 52 soru (20 tek kaynaklı / 12 çok kaynaklı / 10 cevapsız / 10 belirsiz), hepsi `reviewed: false`. Sıradaki: learner incelemesi.
- 2026-11-14: İnceleme bitti. q047 ve q048 çıkarıldı (yarışmaya göre değişen cevaplar), 50 soru kaldı (20/12/10/8). Learner hepsini PDF'e karşı kontrol ettiğini belirtti, `reviewed: true`. CP-01 Implementation: Done. Learning: teach-back bekleniyor. Açık: IFAB Law önsözü için `IFAB:15` adres kuralının DECISIONS'a yazılması (learner onayı).
- 2026-11-15: CP-02 başladı. recall@k, MRR, nDCG elle hesaplandı. Kararlar: cevapsız sorular metriklere girmez; recall@k standart (kesirli) tanım. `recall_at_k` + 4 test geçti (61866fc). Sıradaki: `reciprocal_rank`, sonra `ndcg_at_k`.
- 2026-12-07: CP-03 sürüyor (son kod 2026-11-23). Biten: PDF çıkarma, temizlik, madde haritası, sabit ve yapıya duyarlı chunking; 53 test geçiyor. Kalan: chunk → etiket eşlemesi, semantic chunking, CP-03 teach-back. 3 Aralık hedef tarihi geçti.
- 2026-12-07: Chunk → etiket eşlemesi bitti (`matching.py`), metrikler tamamlanma sırası listesi alıyor, nDCG'de IDCG = etiket sayısı (DECISIONS). 66 test geçiyor. Kalan: semantic chunking, CP-03 teach-back. CP-04'te: eşlemede kaynak (IFAB/FIBA) ayrımı.
- 2026-12-07: `semantic_chunks` eklendi (komşu cümle benzerliği, en düşük %20'de kesim, max 500). 72 test. Gerçek korpusta 50 karakterden kısa chunk: IFAB 132/803, FIBA 104/675 (yapıya duyarlı: 13/638, 110/788). CP-03 teach-back geçti, CP-03 kapandı. Sıradaki: CP-04.
- 2026-12-07: CP-04 ilk sonuç satırı: dense recall@10 structure 0.475 / fixed 0.338 / semantic 0.312 (40 soru). `evaluate.py`, 79 test. Kalan: hata incelemesi, uzun etiket (`IFAB:12.4`) kararı, teach-back.
- 2026-12-07: `golden/v2.jsonl` (`IFAB:12.4` alt bölümlere daraltıldı), sonuçlar v1 ile aynı. 81 test. Learner 3 yeni etiketi PDF'te doğruladı. CP-04 transfer sorusu geçti, CP-04 kapandı. Sıradaki: CP-05 CI kapısı.
- 2026-12-11: CP-05 kod yazıldı (`gate.py`, `ci.yml`, `results/`), yerelde gate yeşil. 2026-12-12: bilerek bozma yerelde iki yoldan kırmızı (BUGLOG). Kalan: Actions'ın gerçek koşusu (kırmızı PR dahil), eşik hassasiyeti ölçümü.
- 2026-12-12: `main`'de Actions yeşil (ilk koşu `pytest` import yolu yüzünden kırmızıydı, `python -m pytest` ile düzeldi). Kalan: kırmızı yanan PR, eşik hassasiyeti notu.
- 2026-12-12: CP-05 bitti. Bozuk PR Actions'ta kırmızı (https://github.com/bartugenccan/groundtruth/pull/1). Teach-back learner isteğiyle atlandı. Sıradaki: CP-06 BM25 + RRF.
