"""Meta Ads Manager ve Google Ads'ten indirilen raporu okur ve hesaplar.

Yalnızca standart kütüphane kullanır (.xlsx için openpyxl gerekir).

  python rapor_oku.py ozet rapor.csv [--onceki eski.csv]
  python rapor_oku.py butce rapor.csv --aylik-butce 60000 --tarih 2026-12-15
  python rapor_oku.py reklamlar rapor.csv [--hedef-roas 5] [--hedef-maliyet 300]
  python rapor_oku.py terimler rapor.csv [--hedef-maliyet 300]

Sütun bulunamazsa: --sutun harcama="Raporumdaki başlık"
"""
import argparse, calendar, csv, datetime, io, re, sys

# Başlıklar küçük harfe çevrilip parantez içi atıldıktan sonra sırayla aranır, ilk eşleşen kullanılır.
BASLIK = {
    "reklam": ["reklam adı", "ad name"],
    "kampanya": ["kampanya adı", "campaign name", "kampanya", "campaign"],
    "terim": ["arama terimi", "search term"],
    "durum": ["eklendi/hariç tutuldu", "added/excluded"],
    "harcama": ["harcanan tutar", "amount spent", "maliyet", "cost", "harcama", "spend"],
    "gosterim": ["gösterimler", "impressions", "gösterim sayısı", "göst.", "gösterim", "impr."],
    "tiklama": ["bağlantı tıklamaları", "link clicks", "tıklamalar", "clicks", "tıklama sayısı", "tıklama"],
    "satis": ["satın almalar", "purchases", "web sitesi satın almaları", "website purchases",
              "alışverişler", "dönüşümler", "conversions", "sonuçlar", "results"],
    "ciro": ["satın alma dönüşüm değeri", "purchases conversion value", "purchase conversion value",
             "web sitesi satın alma dönüşüm değeri", "website purchases conversion value",
             "alışveriş dönüşüm değeri", "dönüşüm değeri", "dönş. değeri", "conv. value", "conversion value"],
}
SAYILAR = ("harcama", "gosterim", "tiklama", "satis", "ciro")


def sade(s):
    s = (s or "").replace("\ufeff", "").replace("İ", "i").replace("I", "ı" if re.search("[çğöşüıİ]", s or "") else "i")
    return re.sub(r"\s+", " ", re.sub(r"\(.*?\)", "", s.lower())).strip()


def satirlar(yol):
    if yol.lower().endswith((".xlsx", ".xlsm")):
        try:
            import openpyxl
        except ImportError:
            sys.exit("Excel dosyası okunamadı. Raporu CSV olarak indirin.")
        ws = openpyxl.load_workbook(yol, read_only=True, data_only=True).active
        return [["" if c is None else c for c in r] for r in ws.iter_rows(values_only=True)]
    ham = open(yol, "rb").read()
    kod = "utf-16" if ham[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    try:
        metin = ham.decode(kod)
    except UnicodeDecodeError:
        metin = ham.decode("cp1254")
    ayrac = max("\t;,", key=lambda a: max((s.count(a) for s in metin.splitlines()[:10]), default=0))
    return list(csv.reader(io.StringIO(metin), delimiter=ayrac))


def ondalik_bul(degerler):
    """Dosyanın ondalık ayracı: iki ayraç bir aradaysa sondaki, tekse arkasında 3 hane olmayan."""
    for v in degerler:
        if "." in v and "," in v:
            return max(".,", key=v.rfind)
    for v in degerler:
        m = re.fullmatch(r"-?\d+([.,])(\d+)", v)
        if m and len(m[2]) != 3:
            return m[1]
    return None


def temiz(v):
    return re.sub(r"[^\d.,-]", "", str(v))


def sayi(v, ondalik):
    if isinstance(v, (int, float)):
        return float(v)
    t = temiz(v)
    if not re.search(r"\d", t):
        return 0.0
    for a in ".,":
        t = t.replace(a, "~" if a == ondalik else "")
    return float(t.replace("~", "."))


def oku(yol, sutun=None, ondalik=None):
    tum = satirlar(yol)
    bas, yer = None, {}
    for i, r in enumerate(tum[:15]):
        h = [sade(str(c)) for c in r]
        y = {}
        for alan, adlar in BASLIK.items():
            if sutun and alan in sutun:
                adlar = [sade(sutun[alan])]
            k = next((h.index(a) for a in adlar if a in h), None)
            if k is not None:
                y[alan] = k
        if "harcama" in y:
            bas, yer = i, y
            break
    if bas is None:
        ornek = max(tum[:15], key=len, default=[])
        sys.exit("Harcama sütunu bulunamadı. Dosyadaki başlıklar: " + " | ".join(map(str, ornek)))
    veri = []
    for r in tum[bas + 1:]:
        if len(r) <= yer["harcama"] or not any(str(c).strip() for c in r):
            continue
        ilk = sade(str(r[0]))
        ad = next((str(r[yer[a]]).strip() for a in ("reklam", "terim", "kampanya") if a in yer), None)
        # Alt ve üst toplam satırları iki kez sayılmasın
        if re.match(r"(toplam|total)\b", ilk) or ad == "" or (ad and re.match(r"(toplam|total):", sade(ad))):
            continue
        veri.append(r)
    ond = ondalik or ondalik_bul([temiz(r[yer[a]]) for r in veri for a in SAYILAR
                                  if a in yer and isinstance(r[yer[a]], str)])
    cikti = []
    for r in veri:
        s = {a: sayi(r[yer[a]], ond) if a in yer else None for a in SAYILAR}
        s.update({a: str(r[yer[a]]).strip() if a in yer else "" for a in ("reklam", "kampanya", "terim", "durum")})
        cikti.append(s)
    kullanilan = {a: str(tum[bas][k]) for a, k in yer.items()}
    return cikti, kullanilan


def topla(rs):
    return {a: None if not rs or rs[0][a] is None else sum(r[a] for r in rs) for a in SAYILAR}


def bol(a, b, k=1):
    return None if a is None or not b else k * a / b


def oranlar(t):
    return {"ROAS": bol(t["ciro"], t["harcama"]), "sonuc_maliyeti": bol(t["harcama"], t["satis"]),
            "tiklama_orani_%": bol(t["tiklama"], t["gosterim"], 100), "tiklama_maliyeti": bol(t["harcama"], t["tiklama"]),
            "1000_gosterim_maliyeti": bol(t["harcama"], t["gosterim"], 1000),
            "donusum_orani_%": bol(t["satis"], t["tiklama"], 100), "ortalama_sepet": bol(t["ciro"], t["satis"])}


def yaz(basliklar, rs):
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(basliklar)
    for r in rs:
        w.writerow(["" if v is None else round(v, 2) if isinstance(v, float) else v for v in r])


def ozet(rs, onceki):
    t = topla(rs)
    a = {**t, **oranlar(t)}
    if onceki is None:
        return yaz(["olcu", "deger"], a.items())
    o = topla(onceki)
    b = {**o, **oranlar(o)}
    yaz(["olcu", "onceki", "simdi", "degisim_%"],
        [(k, b[k], a[k], bol(a[k] - b[k], b[k], 100) if a[k] is not None and b[k] else None) for k in a])


def butce(rs, aylik, tarih):
    harcama = topla(rs)["harcama"] or 0
    gun = calendar.monthrange(tarih.year, tarih.month)[1]
    gecen = tarih.day - 1
    if not gecen:
        sys.exit("Ayın ilk günü tempo hesaplanmaz, tamamlanmış gün yok.")
    tempo = harcama / (aylik * gecen / gun)
    if harcama > aylik:
        d = "BÜTÇE AŞILDI"
    elif .85 <= tempo <= 1.15:
        d = "YOLUNDA"
    else:
        d = "YAVAŞ" if tempo < 1 else "HIZLI"
    yaz(["durum", "aylik_butce", "harcanan", "tempo", "ay_sonu_tahmini", "kalan_gun", "kalan_gunde_gunluk"],
        [(d, aylik, harcama, tempo, harcama / gecen * gun, gun - gecen, max(aylik - harcama, 0) / (gun - gecen))])


def reklamlar(rs, h_roas, h_maliyet):
    if not rs[0]["reklam"]:
        sys.exit("Raporda reklam adı yok. Ads Manager'da Reklamlar sekmesinden indirin.")
    if rs[0]["satis"] is None:
        sys.exit("Raporda satış veya sonuç sütunu yok. Satın Almalar ya da Sonuçlar sütununu ekleyin.")
    grup = {}
    for r in rs:
        grup.setdefault((r["kampanya"], r["reklam"]), []).append(r)
    t = topla(rs)
    o = oranlar(t)
    ort_m, ort_r = o["sonuc_maliyeti"], o["ROAS"]
    olcu_m = h_maliyet or ort_m
    satir = []
    for (kamp, ad), g in grup.items():
        x = topla(g)
        p = oranlar(x)
        roas, mal = p["ROAS"], p["sonuc_maliyeti"]
        if h_roas and roas is not None:
            iyi = roas >= h_roas
        elif h_maliyet:
            iyi = mal is not None and mal <= h_maliyet
        elif ort_r:
            iyi = roas is not None and roas >= 1.2 * ort_r
        else:
            iyi = mal is not None and ort_m is not None and mal <= ort_m / 1.2
        if not olcu_m or x["harcama"] < 2 * olcu_m:
            s = "VERİ AZ"
        elif not x["satis"] or mal > 2 * olcu_m:
            s = "KAPATMAYI DEĞERLENDİR"
        elif iyi and x["satis"] >= 5:
            s = "KAZANAN"
        else:
            s = "İZLE"
        satir.append((s, ad, kamp, x["harcama"], bol(x["harcama"], t["harcama"], 100), x["satis"], mal, roas,
                      p["tiklama_orani_%"]))
    satir.sort(key=lambda r: (["KAZANAN", "KAPATMAYI DEĞERLENDİR", "İZLE", "VERİ AZ"].index(r[0]), -r[3]))
    yaz(["sinif", "reklam", "kampanya", "harcama", "harcama_payi_%", "sonuc", "sonuc_maliyeti", "ROAS", "tiklama_orani_%"], satir)
    print(f"# Karar için en az harcama: {2 * olcu_m:.2f}" if olcu_m else "# Raporda hiç sonuç yok, hedef maliyet girin")


def terimler(rs, h_maliyet):
    if not rs[0]["terim"]:
        sys.exit("Raporda arama terimi yok. Google Ads'te arama terimleri raporunu indirin.")
    if rs[0]["satis"] is None:
        sys.exit("Raporda dönüşüm sütunu yok. Dönüşümler sütununu ekleyin.")
    olcu = h_maliyet or oranlar(topla(rs))["sonuc_maliyeti"]
    if not olcu:
        sys.exit("Raporda hiç dönüşüm yok. --hedef-maliyet girin.")
    rs = [r for r in rs if not re.search("hariç|excluded", sade(r["durum"]))]
    grup = {}
    for r in rs:
        for k in set(re.findall(r"\w+", r["terim"].lower())):
            if len(k) > 2:
                grup.setdefault(k, []).append(r)
    satir = []
    for k, g in grup.items():
        x = topla(g)
        if not x["satis"] and x["harcama"] >= 1.5 * olcu:
            satir.append(("NEGATİF ADAYI", k, x["harcama"], x["tiklama"], 0.0, len(g),
                          " / ".join(r["terim"] for r in sorted(g, key=lambda r: -r["harcama"])[:3])))
    tek = {}
    for r in rs:
        tek.setdefault(r["terim"], []).append(r)
    for k, g in tek.items():
        x = topla(g)
        if x["satis"] >= 2 and not re.search("eklendi|added", sade(g[0]["durum"])):
            satir.append(("KELİME ADAYI", k, x["harcama"], x["tiklama"], x["satis"], 1, ""))
    satir.sort(key=lambda r: (r[0] != "NEGATİF ADAYI", -r[2]))
    yaz(["tur", "kelime", "harcama", "tiklama", "donusum", "terim_sayisi", "ornek_terimler"], satir)
    print(f"# Negatif adayı için en az harcama: {1.5 * olcu:.2f}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("is_", metavar="is", choices=["ozet", "butce", "reklamlar", "terimler"])
    p.add_argument("dosya")
    p.add_argument("--onceki")
    p.add_argument("--aylik-butce", type=float)
    p.add_argument("--tarih", type=datetime.date.fromisoformat, help="Bugün, YYYY-AA-GG")
    p.add_argument("--hedef-roas", type=float)
    p.add_argument("--hedef-maliyet", type=float, help="Bir satış veya form için hedef maliyet")
    p.add_argument("--sutun", action="append", default=[], metavar="ALAN=BAŞLIK")
    p.add_argument("--ondalik", choices=[".", ","])
    a = p.parse_args()
    sutun = dict(s.split("=", 1) for s in a.sutun)
    rs, kul = oku(a.dosya, sutun, a.ondalik)
    if not rs:
        sys.exit("Raporda satır yok.")
    print("# Okunan sütunlar: " + ", ".join(f"{k}={v}" for k, v in kul.items()))
    if a.is_ == "ozet":
        ozet(rs, oku(a.onceki, sutun, a.ondalik)[0] if a.onceki else None)
    elif a.is_ == "butce":
        if not a.aylik_butce or not a.tarih:
            sys.exit("--aylik-butce ve --tarih gerekli.")
        butce(rs, a.aylik_butce, a.tarih)
    elif a.is_ == "reklamlar":
        reklamlar(rs, a.hedef_roas, a.hedef_maliyet)
    else:
        terimler(rs, a.hedef_maliyet)


if __name__ == "__main__":
    main()
