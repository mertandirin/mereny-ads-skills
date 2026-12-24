# Mereny Ads Skills

**Mert Yüksel Andırın** ve **[Mereny](https://mereny.com)** tarafından hazırlandı.

Meta veya Google'da reklam veren herkes için 9 küçük yapay zekâ skill'i. Raporunuzu ChatGPT'ye ya da Claude'a yükleyip "hangi reklamım çalışıyor?" diye sorun, asistan her seferinde aynı kurallarla okusun. Metin yazmak, sayfanızı kontrol etmek ve hedef belirlemek için de kullanabilirsiniz.

> **Bu çok basit bir gösterimdir.** Yapay zekânın reklam işinde neler yapabileceğini kendi verinizle görün diye hazırlandı. Hesabınızı izlemez, reklamlarınızı yönetmez ve bir uzmanın yerini tutmaz. Reklamlarınızı bizim yönetmemizi isterseniz [mereny.com](https://mereny.com) üzerinden yazın.

## Neler sorabilirsiniz

**Reklama başlamadan**

| Skill | Sorduğunuz | Aldığınız |
|---|---|---|
| `hedef-hesabi` | "ROAS hedefim kaç olmalı?" | Kâr marjınıza göre zarar etmeyeceğiniz sınır ve hedef |
| `reklam-metni` | "Google için başlık yaz" | Karakter sınırına uyan Google ve Meta metinleri |
| `reklam-brief` | "Yeni reklam için ne çekelim?" | Çalışan reklamlardan çıkan 2 çekim fikri |
| `sayfa-kontrolu` | "Tıklıyorlar ama almıyorlar, neden?" | Sayfadaki en önemli sorunlar ve düzeltmesi |
| `yayin-kontrolu` | "Reklamım yayına hazır mı?" | Ayar, link, UTM ve metin kontrolü |

**Reklam yayındayken**

| Skill | Sorduğunuz | Aldığınız |
|---|---|---|
| `reklam-ozeti` | "Bu hafta reklamlarım nasıl gitti?" | Geçen haftayla karşılaştırma ve düşüşün olası nedeni |
| `reklam-karnesi` | "Hangi reklamı kapatayım?" | Kazanan, izlenecek ve kapatması değerlendirilecek reklamlar |
| `butce-takibi` | "Bütçem ay sonuna yeter mi?" | Ay sonu tahmini ve kalan günler için günlük harcama |
| `arama-terimleri` | "Google'da param boşa mı gidiyor?" | Satış getirmeyen aramalar ve eklenebilecek kelimeler |

## Örnek

[Örnek dosyadaki](ornek-veri/meta-reklamlar-bu-hafta.csv) kurgu takı markası için "hedef ROAS 5" denince çıkan karne:

| Sınıf | Reklam | Harcama | Satış | ROAS |
|---|---|---|---|---|
| Kazanan | Kolye video 1 | ₺4.201 | 21 | 6,0 |
| Kazanan | Sepet hatırlatma | ₺1.260 | 9 | 8,6 |
| Kapatmayı değerlendir | Küpe görsel 2 | ₺3.150 | 0 | 0,0 |
| İzle | Bileklik carousel | ₺2.481 | 6 | 2,8 |
| Veri az | Yılbaşı video | ₺310 | 1 | 3,7 |

ROAS, reklama harcanan 1 liranın kaç lira ciro getirdiğidir.

## 5 dakikada deneyin

1. [zip klasöründen](zip) bir skill seçin, örneğin `reklam-karnesi.zip`. Dosyayı açıp "Download raw file" ile indirin.
2. ChatGPT'de veya Claude'da skill olarak yükleyin. Skill yükleme her planda açık olmayabilir.
3. Yeni bir sohbette [örnek dosyayı](ornek-veri/meta-reklamlar-bu-hafta.csv) ekleyip şunu yazın:

> Hangi reklam çalışıyor, hangisini kapatmayı düşüneyim? Hedef ROAS'ım 5.

Sonra kendi raporunuzla deneyin.

## Raporu nereden indireceğim?

- **Meta:** Ads Manager'da Reklamlar sekmesini açın, tarihi seçin ve tabloyu CSV olarak dışa aktarın. Harcama, gösterim, bağlantı tıklaması, satın alma ve satın alma dönüşüm değeri sütunları olsun. Form veya mesaj topluyorsanız Sonuçlar sütunu yeter.
- **Google:** Arama terimleri raporunu açın ve CSV olarak indirin. Maliyet, tıklamalar ve dönüşümler sütunları olsun.

Türkçe ve İngilizce raporlar okunur. Bir sütun tanınmazsa asistan dosyadaki başlıkları gösterip hangisi olduğunu sorar.

## Hepsini birden kurmak

**Claude Code**
```bash
claude plugin marketplace add mertandirin/mereny-ads-skills
claude plugin install mereny-reklam@mereny
```

**Codex CLI**
```bash
codex plugin marketplace add mertandirin/mereny-ads-skills
codex plugin add mereny-reklam@mereny
```

**ChatGPT çalışma alanı:** Yönetici, Workspace settings > Plugins > Add > Import marketplace yolundan `https://github.com/mertandirin/mereny-ads-skills` adresini ekler. Menü her planda görünmeyebilir: [OpenAI'ın anlatımı](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

## Bilmeniz gerekenler

- Sonuçlar öneridir. Bir reklamı kapatmadan veya bütçeyi değiştirmeden önce sayıyı reklam panelinizde kontrol edin.
- Skill'ler hesap bağlantısı içermez ve reklam hesabınızda değişiklik yapmaz.
- Yüklediğiniz rapor, kullandığınız yapay zekâ hizmetine gider. Raporda müşteri adı, telefon veya e-posta bulunmasın.
- Tek dosyaya bakarak görünmeyen şeyler vardır: kâr marjı, stok, sitedeki bir hata veya yanlış kurulmuş ölçüm.
- Meta, Google, OpenAI ve Anthropic bu projeyle bağlantılı değildir.

## Daha fazlası

Gerçek hesap yönetimi bundan fazlasıdır: ölçümün doğru kurulması, günlük takip, yeni kreatif, test ve bütçe kararları. Bunları sizin için yapmamızı isterseniz: **[mereny.com](https://mereny.com)**

Hata veya öneri için [issue açın](https://github.com/mertandirin/mereny-ads-skills/issues).

## Lisans

[MIT](LICENSE), © 2026 Mert Yüksel Andırın (Mereny). Serbestçe kullanabilir ve değiştirebilirsiniz. Kopyalarda telif ve lisans notu kalmalıdır.

---

**English:** Mereny Ads Skills is a very simple demo by Mert Yüksel Andırın and [Mereny](https://mereny.com): 9 Turkish-language skills for anyone who advertises on Meta or Google. They read the reports you export as CSV, write ad copy, review landing pages and work out break-even targets. They include no account connection and never change your ad account. MIT licensed.
