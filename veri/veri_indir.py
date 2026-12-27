"""FloraNet: PlantVillage (renkli sürüm) veri setini indirir ve splits.csv ile doğrular.

Kullanım:
    python veri/veri_indir.py                      # GitHub'dan indir + doğrula
    python veri/veri_indir.py --md5                # ayrıca her görüntünün MD5 özetini kontrol et
    python veri/veri_indir.py --klasor YOL/color   # zaten indirilmiş bir klasörü yalnızca doğrula
                                                   # (ör. Kaggle'dan indirilen "color" klasörü)

Projede kullanılan sürüm: spMohanty/PlantVillage-Dataset, raw/color,
commit 7f7ecc7e1eaca78107e3affe7cb5abd9427e139a (54.305 görüntü, 38 sınıf).
Veri lisansı: CC BY-SA 3.0.
"""
import argparse
import csv
import hashlib
import subprocess
import sys
from pathlib import Path

REPO_URL = "https://github.com/spMohanty/PlantVillage-Dataset.git"
COMMIT = "7f7ecc7e1eaca78107e3affe7cb5abd9427e139a"
BEKLENEN_SAYI = 54305
SPLITS_MD5 = "7d99ad8066c6cae3b41e3b976796aa9a"

BURASI = Path(__file__).resolve().parent
SPLITS = BURASI / "splits.csv"


def calistir(komut, cwd=None):
    print("$", " ".join(komut))
    subprocess.run(komut, cwd=cwd, check=True)


def indir(hedef: Path) -> Path:
    """Depoyu yalnızca raw/color klasörüyle, sabit commit'te indirir."""
    if not (hedef / ".git").exists():
        calistir(["git", "clone", "--filter=blob:none", "--sparse", "--no-checkout", REPO_URL, str(hedef)])
        calistir(["git", "sparse-checkout", "set", "raw/color"], cwd=hedef)
    calistir(["git", "checkout", COMMIT], cwd=hedef)
    return hedef / "raw" / "color"


def dosya_md5(yol: Path) -> str:
    h = hashlib.md5()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def dogrula(kok: Path, md5_kontrol: bool) -> bool:
    if dosya_md5(SPLITS) != SPLITS_MD5:
        print("UYARI: splits.csv dosyasının MD5 özeti beklenenden farklı; dosya değiştirilmiş olabilir.")

    with open(SPLITS, newline="", encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))

    eksik, md5_farkli = [], []
    for i, s in enumerate(satirlar, 1):
        yol = kok / s["yol"]
        if not yol.is_file():
            eksik.append(s["yol"])
        elif md5_kontrol and dosya_md5(yol) != s["md5"]:
            md5_farkli.append(s["yol"])
        if md5_kontrol and i % 5000 == 0:
            print(f"  {i}/{len(satirlar)} görüntü kontrol edildi")

    sayac = {}
    for s in satirlar:
        sayac[s["bolum"]] = sayac.get(s["bolum"], 0) + 1

    print(f"\nVeri klasörü : {kok}")
    print(f"splits.csv   : {len(satirlar)} satır (beklenen {BEKLENEN_SAYI})")
    print("Bölünme      : " + ", ".join(f"{k} {v}" for k, v in sorted(sayac.items())))
    print(f"Eksik dosya  : {len(eksik)}")
    if md5_kontrol:
        print(f"MD5 farklı   : {len(md5_farkli)}")
    for y in (eksik + md5_farkli)[:10]:
        print("   -", y)

    tamam = len(satirlar) == BEKLENEN_SAYI and not eksik and not md5_farkli
    print("\nSONUÇ: " + ("Veri seti projedekiyle birebir aynı." if tamam else "Uyuşmazlık var, yukarıdaki listeye bakın."))
    return tamam


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hedef", default="PlantVillage-Dataset", help="İndirilecek klasör (varsayılan: ./PlantVillage-Dataset)")
    ap.add_argument("--klasor", help="Zaten indirilmiş 'color' klasörü; verilirse indirme yapılmaz")
    ap.add_argument("--md5", action="store_true", help="Her görüntünün MD5 özetini splits.csv ile karşılaştır (birkaç dakika sürer)")
    a = ap.parse_args()

    kok = Path(a.klasor) if a.klasor else indir(Path(a.hedef).resolve())
    sys.exit(0 if dogrula(kok, a.md5) else 1)


if __name__ == "__main__":
    main()
