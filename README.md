# Bulut Yapılandırma Güvenlik Tarayıcısı

BGP 215 Bulut Bilişim ve Yapay Zeka dersi dönem projesi (konu 5).
Hazırlayan: Sinan Yağız Sönmez

## Problem

Bulutta veri sızıntısına yol açan hatalardan biri yanlış ayarlardır: herkese açık bırakılan bir bucket, kapalı MFA ya da şifresiz disk gibi. Bu program bir bulut yapılandırma dosyasını okur, 6 kurala göre kontrol eder ve bulduğu açıkları önem derecesi ve çözüm önerisiyle JSON raporuna yazar.

## Veri kaynağı

Yapılandırma dosyaları bu proje için hazırlanmış sahte verilerdir. Gerçek bir bulut hesabı taranmadı, gerçek kişi verisi kullanılmadı.

- [config/sahte_bulut.json](config/sahte_bulut.json): bilerek açık bırakılmış ayarlar içerir.
- [config/guvenli_bulut.json](config/guvenli_bulut.json): bütün ayarları güvenlidir, programın boş yere uyarı vermediğini kontrol etmek için kullanılır.

## Çalıştırma

Python 3.10 veya üstü yeterli, ek paket gerekmez.

```
git clone https://github.com/SinanYagiz/bulut-guvenlik-tarayici.git
cd bulut-guvenlik-tarayici
python tarayici.py
python tarayici.py config/guvenli_bulut.json
```

Sonuçlar `outputs/` klasörüne kaydedilir.

## Kurallar

| Kural | Ne zaman bulgu verir | Severity |
|---|---|---|
| ACIK_BUCKET | Bucket herkese açıksa | Kişisel veri varsa Critical, yoksa Medium |
| MFA_KAPALI | Kullanıcının MFA'sı kapalıysa | Admin ise Critical, değilse High |
| SIFRESIZ_DISK | Disk şifreli değilse | Kişisel veri varsa High, yoksa Low |
| ZAYIF_PAROLA | En az uzunluk 12'den küçükse veya özel karakter zorunlu değilse | Medium |
| GENIS_YETKI | Kullanıcının izinlerinde `*` varsa | High |
| YEDEK_YOK | Diskin yedeği alınmıyorsa | Kişisel veri varsa High, yoksa Low |

## Akış şeması

![Akış şeması](docs/akis_semasi.png)

## Sonuçlar

| Dosya | Critical | High | Medium | Low | Toplam | KVKK riski |
|---|---|---|---|---|---|---|
| sahte_bulut.json | 2 | 4 | 2 | 2 | 10 | 4 |
| guvenli_bulut.json | 0 | 0 | 0 | 0 | 0 | 0 |

Sahte dosyadaki bulgular:

| Severity | Kural | Kaynak | KVKK riski |
|---|---|---|---|
| Critical | ACIK_BUCKET | musteri-belgeleri | Var |
| Critical | MFA_KAPALI | ornek-yonetici | Yok |
| High | MFA_KAPALI | ornek-gelistirici | Yok |
| High | SIFRESIZ_DISK | veritabani-diski | Var |
| High | GENIS_YETKI | ornek-yonetici | Var |
| High | YEDEK_YOK | veritabani-diski | Var |
| Medium | ACIK_BUCKET | site-gorselleri | Yok |
| Medium | ZAYIF_PAROLA | parola_politikasi | Yok |
| Low | SIFRESIZ_DISK | test-diski | Yok |
| Low | YEDEK_YOK | test-diski | Yok |

Raporun tamamı [outputs/rapor_sahte_bulut.json](outputs/rapor_sahte_bulut.json), KVKK yorumu [outputs/kvkk_sahte_bulut.md](outputs/kvkk_sahte_bulut.md) dosyasında.

## Sınırlılıklar

1. Program yalnızca bu projedeki JSON yapısını okur. AWS, Azure veya Google Cloud'un kendi yapılandırma biçimlerini tanımaz.
2. Yalnızca 6 kural vardır. Ağ ayarları ve loglama gibi konular kontrol edilmez, bu yüzden "0 bulgu" sistemin tamamen güvenli olduğu anlamına gelmez.
3. Severity değerleri bu proje için belirlenmiş basit kurallara dayanır, CVSS gibi bir standartla hesaplanmaz.
4. Dosyada beklenen bir alan eksikse program hata verip durur.
5. Kapalı MFA doğrudan KVKK riski sayılmadı. Hesap ele geçirilirse dolaylı bir risk oluşabilir.
