# Notlar

## Ne denedim

Tarayıcının ilk halinde 5 kural birden vardı. Bunu tek kurala indirip diğerlerini sırayla ekledik, her kuraldan sonra program iki dosyayla da çalıştırıldı. Açıklı dosyada bulgu sayısı 2, 4, 6, 7, 8 diye arttı, güvenli dosyada hep 0 kaldı. Böylece yeni kuralın eskileri bozmadığı her adımda görüldü.

## Ne yanlış gitti, nasıl düzeldi

Yedekleme kuralı sonradan eklendi ve düşündüğümden fazla yeri etkiledi. Bulgu sayısı 8'den 10'a çıkınca README'deki tablolar ve akış şeması da güncellendi. KVKK yorumu o ana kadar yalnızca verinin yetkisiz kişilerce görülmesinden söz ediyordu, yedeği olmayan diskte ise sorun verinin kaybolması. Metne bu da eklendi.

Git tarafında `git add` yapınca "LF will be replaced by CRLF" uyarıları çıktı. Hata sandım, meğer Git satır sonlarını Windows biçimine çevireceğini söylüyormuş.

Commit'lerde kendi mailim görünmesin diye GitHub'ın verdiği noreply adresini kullandım. Adresin yerini ilk başta bulamadım, GitHub ayarlarında Emails sayfasındaymış.

README'yi pushladıktan sonra bir bölümünü çıkarmak istedim. Yeni commit açmak yerine `git commit --amend` ile son commit'i düzelttim. GitHub'da eski hali durduğu için `git push --force-with-lease` ile göndermek gerekti.

Akış şeması SVG olarak çizildi. PNG'ye çevirirken komut Edge'i bulamadı, aynı işlem Chrome ile yapıldı.

## Eksik kalan

Projeye geç başladım, kod commit'lerinin hepsi aynı güne denk geldi. Baştan başlasam işi birkaç güne yayardım. Program eksik alan görünce hata verip duruyor, vaktim olsa önce bunu düzeltirdim.
