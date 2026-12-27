# FloraNet — Bitki hastalığı sınıflandırmasında aktarım öğrenmesi

**FET312 Derin Öğrenme · Final Projesi** · İstanbul Topkapı Üniversitesi · Dr. Yıldız Karadayı

**Grup FloraNet:** Muhammed Enes GÜLER (24040101007) · Emirhan ŞİMŞEK (24040101026)

| | |
|---|---|
| Rapor | [`rapor/FloraNet_Final_Raporu.pdf`](rapor/FloraNet_Final_Raporu.pdf) · [Word](rapor/FloraNet_Final_Raporu.docx) |
| Sunum | [`sunum/`](sunum/) (PowerPoint ve MP4) |
| Sunum videosu (YouTube) | *eklenecek* |
| Veri seti | [PlantVillage, renkli sürüm](https://github.com/spMohanty/PlantVillage-Dataset/tree/master/raw/color) · indirme betiği: [`veri/veri_indir.py`](veri/veri_indir.py) |

**Soru:** ImageNet ile önceden eğitilmiş MobileNetV2, PlantVillage'ın 38 sınıflı yaprak görüntülerinde sıfırdan eğitilen bir CNN'den daha yüksek Macro F1 sağlar mı? Sağlıyorsa ağın ne kadarını uyarlamak (B1 / B2 / B3) en iyi sonucu verir?

| Model | Açıklama |
|---|---|
| Taban çizgileri | Çoğunluk sınıfı; 32×32 pikselden lojistik regresyon ve küçük MLP |
| Model A | Sıfırdan CNN (Conv–BN–ReLU–MaxPool blokları, GAP, Dropout); hiperparametreler doğrulama kümesinde 6 denemeyle seçildi |
| B1 | MobileNetV2, omurga dondurulmuş, yalnız yeni baş eğitilir |
| B2 | B1'den başlar, omurganın son 20 katmanı çözülür |
| B3 | B1'den başlar, omurganın tüm katmanları çözülür |

## Sonuçlar (test kümesi, n = 10.847, 3 tohum, ortalama ± SS)

| Model | Eğitilebilir param. | Test Macro F1 | Test doğruluk |
|---|---|---|---|
| Taban: çoğunluk sınıfı | 0 | 0,005 | 0,102 |
| Taban: lojistik regresyon | 9.766 | 0,677 | 0,747 |
| Taban: küçük MLP | 75.558 | 0,771 ± 0,005 | 0,829 ± 0,003 |
| Model A (sıfırdan CNN, A3) | 398.662 | 0,929 ± 0,005 | 0,946 ± 0,004 |
| B1 öznitelik çıkarma | 48.678 | 0,935 ± 0,006 | 0,948 ± 0,004 |
| B2 kısmi ince ayar | 1.243.558 | 0,960 ± 0,002 | 0,969 ± 0,002 |
| **B3 tam ince ayar** | 2.238.438 | **0,976 ± 0,001** | **0,981 ± 0,001** |

Doğrulamaya göre en iyi B senaryosu B3'tür; B3 her tohumda Model A'dan yüksek test Macro F1 almıştır (ortalama +0,047). Ayrıntılar: [final raporu](rapor/FloraNet_Final_Raporu.pdf).

## Depo yapısı

```
notebooks/   6 Colab defteri (çalıştırma sırası aşağıda)
veri/        splits.csv (bölünme), classes.json, veri_ozeti.json, sinif_kume_tablosu.csv, veri_indir.py
sonuclar/    karşılaştırma tablosu, tohum bazında test sonuçları, sınıf bazında F1, deney günlüğü, grafikler/
rapor/       final raporu (PDF ve Word)
sunum/       PowerPoint sunumu ve sunum videosu (MP4)
```

## Veri

PlantVillage, renkli sürüm (`raw/color`): 54.305 görüntü, 14 bitki türü, 38 sınıf. Lisans CC BY-SA 3.0.

- **İndirme linki:** [github.com/spMohanty/PlantVillage-Dataset → raw/color](https://github.com/spMohanty/PlantVillage-Dataset/tree/master/raw/color) (projede kullanılan commit: `7f7ecc7e1eaca78107e3affe7cb5abd9427e139a`). Veri setinin bir kopyası Kaggle'da da bulunur: [abdallahalidev/plantvillage-dataset](https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset) (`color` klasörü); bu kopyanın projedekiyle aynı olduğu aşağıdaki `--klasor` seçeneğiyle doğrulanabilir.
- **İndirme betiği:** Görüntüler boyutları nedeniyle bu depoya yüklenmemiştir. Aşağıdaki komut veri setini sabit commit'ten indirir ve her görüntünün `veri/splits.csv` içinde kayıtlı olduğunu doğrular:

```bash
python veri/veri_indir.py          # indir + doğrula
python veri/veri_indir.py --md5    # ayrıca her görüntünün MD5 özetini karşılaştır
python veri/veri_indir.py --klasor indirilen/color   # Kaggle'dan indirilen klasörü yalnızca doğrula
```

Colab defterleri veriyi kendileri indirdiği için bu betiği çalıştırmak zorunlu değildir; yalnızca veriyi yerelde edinmek ya da aynı sürüm olduğunu kontrol etmek içindir.

Bölünme: yaklaşık yaprak kimliğine göre gruplu, sınıf dengeli **%64 eğitim / %16 doğrulama / %20 test** (`StratifiedGroupKFold`, tohum 42, maskeli dHash eşiği 0,14). Bütün modeller aynı [`veri/splits.csv`](veri/splits.csv) dosyasını kullanır (her satır: görüntü yolu, sınıf, grup, bölüm, MD5). `splits.csv` MD5: `7d99ad8066c6cae3b41e3b976796aa9a`.

## Defterler ve çalıştırma sırası

Defterler `notebooks/` klasöründedir. Hepsi Google Colab'da yeni bir oturumda baştan sona çalışır. Sonuçlar Google Drive'da `MyDrive/FloraNet/` klasörüne yazılır.

| Sıra | Defter | Ne yapar | Çalışma zamanı | Süre |
|---|---|---|---|---|
| 1 | `PlantVillage_38_01_Veri_Hazirlama.ipynb` | İndirme, kontroller, yaprak gruplama, bölünme, çoğunluk sınıfı | CPU | 10–20 dk |
| 2 | `FloraNet_01b_Taban_Cizgileri.ipynb` | Lojistik regresyon ve MLP (doğrulamada seçim, MLP 3 tohum) | CPU | ~20 dk |
| 3 | `FloraNet_02b_CNN_Ayar.ipynb` | Model A ayar araması (6 deneme, tohum 42, doğrulama) | T4 GPU | ~2,5 sa |
| 4 | `FloraNet_02_CNN_v4.ipynb` | Model A'nın seçilen varyantı (A3: `BLOKLAR = (32, 64, 128, 256)`, `MODEL_ADI = 'CNN_A3'`), 3 tohum | T4 GPU | ~45 dk / tohum |
| 5 | `FloraNet_03_MobileNetV2_Senaryolar.ipynb` | `SENARYO` = `'B1'`, `'B2'`, `'B3'`, her biri 3 tohum | T4 GPU | 30–45 dk / tohum |
| 6 | `FloraNet_05_Son_Degerlendirme.ipynb` (`A_MODEL = 'CNN_A3'`) | Test kümesinin tek değerlendirmesi, karşılaştırma tablosu, öğrenme eğrileri, hata analizi | T4 GPU | 20–30 dk |

Notlar:
- Defter 1 deterministiktir. Yeniden çalıştırıldığında aynı `splits.csv` dosyasını üretir; MD5 özetiyle kontrol edilebilir.
- Test kümesi yalnız defter 6'da kullanılır. Eğitim defterlerindeki test bölümü kapalıdır (`TEST_DEGERLENDIR = False`).
- Sabit tohumlar: bölünme 42; eğitim 42, 123, 2026 (`keras.utils.set_random_seed`). GPU işlemleri tamamen deterministik olmadığı için tekrarlarda küçük farklar görülebilir. Sonuçlar bu yüzden 3 tohumun ortalaması ± SS olarak raporlanır.
- Kod gelişimini gösteren ara defterler (`*_v2`, `*_v3`, `FloraNet_04_Karsilastirma`) bu depoya dahil değildir.

## Drive klasör düzeni (`MyDrive/FloraNet/`)

```
03_Veri_Kayitlari/      splits.csv, classes.json, veri_ozeti.json, sinif_kume_tablosu.csv
04_Deneyler/
  Taban/                Taban_LR_tohum42/, Taban_MLP_tohum{42,123,2026}/  (model.joblib, ozet.json)
  CNN_ayar/             A0…A5/egitim_kaydi.csv, ayar_sonuclari.csv
  CNN/ (veya CNN_<varyant>/)   <ad>_tohum{42,123,2026}_tam/  (en_iyi_model.keras, egitim_kaydi.csv, ozet.json)
  MobileNetV2_B1/  MobileNetV2/ (B2)  MobileNetV2_B3/   aynı düzen
  Son_Degerlendirme/    karsilastirma_tablosu.{csv,md}, test_sonuclari_tohum_bazinda.csv, sinif_bazinda_f1.csv, karar.json
  deney_gunlugu.csv     tüm çalıştırmaların tek tablosu
05_Grafikler/           raporda kullanılan şekiller
```

## Kurulum (Colab dışında)

```bash
pip install -r requirements.txt
```
Defterler Colab'a göre yazılmıştır (`google.colab` ile Drive bağlama). Yerelde çalıştırmak için `KOK` yolunu kendi klasörünüze göre değiştirin.

## Atıflar

- Veri: S. P. Mohanty, D. P. Hughes ve M. Salathé, "Using deep learning for image-based plant disease detection," *Frontiers in Plant Science*, c. 7, 2016.
- Önceden eğitilmiş ağırlıklar: M. Sandler vd., "MobileNetV2: Inverted residuals and linear bottlenecks," CVPR 2018; ağırlıklar `keras.applications.MobileNetV2(weights="imagenet")` (ImageNet-1k).
- Yazılım: TensorFlow/Keras, scikit-learn, NumPy, pandas, Matplotlib, Pillow.

Raporun tam kaynakçası IEEE biçimindedir.
