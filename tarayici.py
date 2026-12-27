"""Sahte bulut yapılandırma dosyasındaki güvenlik açıklarını bulur."""
import json
import sys
from pathlib import Path

MIN_PAROLA_UZUNLUGU = 12
SEVERITY_SIRASI = ["Critical", "High", "Medium", "Low"]


def bulgu_olustur(kural, kaynak, severity, aciklama, oneri, kvkk_riski):
    return {
        "kural": kural,
        "kaynak": kaynak,
        "severity": severity,
        "aciklama": aciklama,
        "oneri": oneri,
        "kvkk_riski": kvkk_riski,
    }


def bucket_kontrol(config):
    """Kural 1: Bucket herkese açık olmamalı."""
    bulgular = []
    for bucket in config["bucketlar"]:
        if bucket["herkese_acik"]:
            # Kişisel veri varsa açık daha tehlikelidir.
            severity = "Critical" if bucket["kisisel_veri"] else "Medium"
            bulgular.append(bulgu_olustur(
                "ACIK_BUCKET", bucket["ad"], severity,
                "Bucket internetteki herkese açık.",
                "Herkese açık erişimi kapatın, yalnızca gerekli kullanıcılara izin verin.",
                bucket["kisisel_veri"]))
    return bulgular


def mfa_kontrol(config):
    """Kural 2: Her kullanıcıda MFA açık olmalı."""
    bulgular = []
    for kullanici in config["kullanicilar"]:
        if not kullanici["mfa"]:
            severity = "Critical" if kullanici["rol"] == "admin" else "High"
            bulgular.append(bulgu_olustur(
                "MFA_KAPALI", kullanici["ad"], severity,
                "Kullanıcı yalnızca parola ile giriş yapıyor.",
                "Çok faktörlü kimlik doğrulamayı (MFA) zorunlu yapın.",
                False))
    return bulgular


def disk_kontrol(config):
    """Kural 3: Diskler şifreli olmalı."""
    bulgular = []
    for disk in config["diskler"]:
        if not disk["sifreli"]:
            severity = "High" if disk["kisisel_veri"] else "Low"
            bulgular.append(bulgu_olustur(
                "SIFRESIZ_DISK", disk["ad"], severity,
                "Diskteki veri şifrelenmeden saklanıyor.",
                "Disk şifrelemesini açın.",
                disk["kisisel_veri"]))
    return bulgular


def parola_kontrol(config):
    """Kural 4: Parola politikası yeterince güçlü olmalı."""
    politika = config["parola_politikasi"]
    kisa = politika["min_uzunluk"] < MIN_PAROLA_UZUNLUGU
    if kisa or not politika["ozel_karakter_zorunlu"]:
        return [bulgu_olustur(
            "ZAYIF_PAROLA", "parola_politikasi", "Medium",
            f"En az uzunluk {politika['min_uzunluk']}, "
            f"özel karakter zorunlu: {politika['ozel_karakter_zorunlu']}.",
            f"En az {MIN_PAROLA_UZUNLUGU} karakter ve özel karakter zorunlu olsun.",
            False)]
    return []


def yetki_kontrol(config):
    """Kural 5: Kimseye sınırsız yetki ("*") verilmemeli."""
    bulgular = []
    for kullanici in config["kullanicilar"]:
        if "*" in kullanici["izinler"]:
            # Sınırsız yetki, kişisel veri içeren kaynaklara erişimi de kapsar.
            bulgular.append(bulgu_olustur(
                "GENIS_YETKI", kullanici["ad"], "High",
                "Kullanıcının bütün kaynaklarda sınırsız yetkisi var.",
                "En az yetki ilkesini uygulayın, yalnızca gereken izinleri verin.",
                True))
    return bulgular


def yedek_kontrol(config):
    """Kural 6: Disklerin yedeği alınmalı."""
    bulgular = []
    for disk in config["diskler"]:
        if not disk["yedekleme"]:
            severity = "High" if disk["kisisel_veri"] else "Low"
            bulgular.append(bulgu_olustur(
                "YEDEK_YOK", disk["ad"], severity,
                "Diskin yedeği alınmıyor, arıza olursa veri kaybolur.",
                "Otomatik yedeklemeyi açın.",
                disk["kisisel_veri"]))
    return bulgular


KURALLAR = [bucket_kontrol, mfa_kontrol, disk_kontrol,
            parola_kontrol, yetki_kontrol, yedek_kontrol]


def tara(config):
    """Bütün kuralları çalıştırır, bulguları en ciddiden başlayarak sıralar."""
    bulgular = []
    for kural in KURALLAR:
        bulgular.extend(kural(config))
    bulgular.sort(key=lambda b: SEVERITY_SIRASI.index(b["severity"]))
    return bulgular


def rapor_olustur(dosya_adi, bulgular):
    ozet = {s: 0 for s in SEVERITY_SIRASI}
    for bulgu in bulgular:
        ozet[bulgu["severity"]] += 1
    return {
        "taranan_dosya": dosya_adi,
        "toplam_bulgu": len(bulgular),
        "severity_ozeti": ozet,
        "kvkk_riskli_bulgu": sum(b["kvkk_riski"] for b in bulgular),
        "bulgular": bulgular,
    }


def kvkk_yorumu(bulgular):
    """Kişisel veri riski taşıyan bulgulardan bir paragraf üretir."""
    riskliler = [b for b in bulgular if b["kvkk_riski"]]
    if not riskliler:
        return "Kişisel veri riski taşıyan bulgu yok."
    liste = ", ".join(f"{b['kaynak']} ({b['kural']}, {b['severity']})" for b in riskliler)
    return (
        f"Taramadaki {len(bulgular)} bulgunun {len(riskliler)} tanesi kişisel veri riski taşıyor: "
        f"{liste}. Bu açıklar kişisel verilerin yetkisiz kişilerce görülmesine veya kaybolmasına yol açabilir. "
        "6698 sayılı KVKK'nın 12. maddesi, veri sorumlusunun kişisel verilere hukuka aykırı "
        "erişimi önlemek ve verileri korumak için gerekli teknik ve idari tedbirleri almasını ister. "
        "Bu yüzden önce bu bulgular düzeltilmelidir."
    )


def main():
    girdi = Path(sys.argv[1] if len(sys.argv) > 1 else "config/sahte_bulut.json")
    config = json.loads(girdi.read_text(encoding="utf-8"))
    rapor = rapor_olustur(girdi.name, tara(config))

    cikti = Path("outputs") / f"rapor_{girdi.stem}.json"
    cikti.parent.mkdir(exist_ok=True)
    cikti.write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    yorum = Path("outputs") / f"kvkk_{girdi.stem}.md"
    yorum.write_text("# KVKK Yorumu\n\n" + kvkk_yorumu(rapor["bulgular"]) + "\n", encoding="utf-8")

    for b in rapor["bulgular"]:
        print(f"[{b['severity']}] {b['kural']} - {b['kaynak']}")
    print(f"Toplam {rapor['toplam_bulgu']} bulgu. Rapor: {cikti}")


if __name__ == "__main__":
    main()
