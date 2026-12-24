"""Reklam metinlerinin uzunluğunu kontrol eder. Girdi: her satırda alan<TAB>metin.

  python karakter_say.py metinler.txt
"""
import sys

# Google sınırları reklamı engeller. Meta sınırları öneridir, uzun metin telefonda kısalır.
SINIR = {"google_baslik": 30, "google_aciklama": 90, "google_yol": 15,
         "meta_metin": 125, "meta_baslik": 40, "meta_aciklama": 30}

hata = 0
for no, satir in enumerate(open(sys.argv[1], encoding="utf-8-sig"), 1):
    if not satir.strip():
        continue
    alan, _, metin = satir.rstrip("\r\n").partition("\t")
    if alan not in SINIR or not metin:
        sys.exit(f"{no}. satır okunamadı. Alanlar: {', '.join(SINIR)}")
    n = len(metin.strip())
    durum = "UYGUN" if n <= SINIR[alan] else "UZUN"
    hata += durum == "UZUN"
    print(f"{durum}\t{n}/{SINIR[alan]}\t{alan}\t{metin.strip()}")
print(f"# {hata} metin sınırı aşıyor")
