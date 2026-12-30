# quantbio kuralları (taslak)

## Amaç

Finansta kullanılan zaman serisi araçlarını biyoloji verisine uygulamak.

- **Öncelik:** önce araştırma, sonra para.
- **İlk kullanıcı:** Python bilen araştırmacı.
- **İlk veri:** salgın vaka sayıları. İlk deneme: COVID-19, Türkiye ve düzenli raporlayan bir iki ülke.
- **İlk soru:** "Ne kadar dalgalı?" Yani vaka artış hızı zaman içinde ne kadar oynuyor.
- **Sonraya:** rejim tespiti, GARCH ve korelasyon, ilk soru cevaplanmadan eklenmez.

## Girdi

- Veri pandas tablosu olarak, tarihlerle birlikte verilir.
- Sayılar **kümülatif toplamdır**. Yeni vakayı kütüphane hesaplar.
- Yeni vaka eksi çıkarsa (resmî düzeltme) hata verilir ve tarihi söylenir.
- Tarihlerde boşluk varsa hata verilir ve tarihi söylenir.
- NaN ve sonsuz değerler hata verir.
- **Sıfırlar:** varsayılan hatadır. Kullanıcı isterse pseudocount'u açar (her sayıya 1 eklenir).
- **Hafta sonu etkisi:** haftalığa toplama seçeneği sunulur, kendiliğinden yapılmaz.

## Hesap ve çıktı

- Volatilite, artış hızının (log getiri) her penceredeki standart sapmasıdır.
- Pencere boyunu kullanıcı vermek zorundadır. Dolu bir pencere yeterlidir, ek eşik yoktur.
- Her değer pencerenin **orta** tarihine yazılır (çift pencerede ortadaki iki tarihten önceki).
- Haftalığa toplamada haftalar pazartesi–pazar sayılır, yarım haftalar atılır.
- Sonuçla birlikte ayarlar da döner (pencere, pseudocount, günlük/haftalık).
- Sonuç üretilemezse boş sonuç döner ve nedenini söyleyen bir uyarı verilir.
- Grafik çizme kütüphanenin içindedir.

## Yapı

- Matematik çekirdeği salgını bilmez. Salgına özel kod ayrı bir modülde durur.
- Kullanıcıya dönük belgeler ve hata mesajları İngilizcedir.
- Lisans: MIT.
- `hello()` kalır.

## İlk sürüm ne zaman biter

1. Gerçek salgın verisinde baştan sona çalışan bir örnek vardır.
2. Paket PyPI'da yayındadır. Önce TestPyPI'da denenir, gerçek yayın için ayrıca sorulur.

Doğruluk, gerçek verideki bilinen dalgalarla karşılaştırılarak kontrol edilir.

## Çalışma

- Projede tek kişi çalışır.
- Her iş ayrı bir dalda yapılır ve `main`'e PR ile girer. Commit ve push için önce sorulur.
- Tasarımda bir seçim çıktığında yapay zekâ araçları önerir, kararı proje sahibi verir.
- Uydurma ya da simüle veri, gerçek salgın sonucu gibi gösterilmez.

## Henüz kodda olmayanlar

Kodda `log_returns`, `rolling_volatility`, `hello` ve `epidemic.py` içinde `growth_rates` ile `epidemic_volatility` (haftalığa toplama, orta tarih, ayarlı sonuç, uyarı) ve `plotting.py` içinde `plot_volatility` var.

## Açık sorular

- Orta tarih, sonraki günlerin verisini de kullanır. Tahmin (GARCH) eklenirken yeniden bakılmalı.
- Matematik çekirdeği getiri almaya devam edip kümülatif sayıyı salgın modülü mü işlemeli? (Öneri: evet.)
- Para tarafında kim, ne için öder?

## Kontrol

```bash
uv run pytest
```
