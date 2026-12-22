# Vakanüvis

**Claude Code ve Codex için kalıcı kişisel kayıt.**

Vakanüvis, sohbet sırasında verilen kararları, tercihleri ve projelerin son durumunu düz Markdown dosyalarına yazar. Yeni açılan sohbet bu kayıtları okur ve kalınan yerden devam eder.

Adını Osmanlı'da olayları günü gününe yazan resmî tarihçiden alır. Kaydı kullanıcı değil, yapay zekâ tutar.

## Örnek

Sohbette geçen bir cümle:

> Şu bisiklet lambalarından hangisi iyi? Bu arada üçten fazla seçenek olunca kararsız kalıyorum.

O günün dosyasına eklenen satır:

```
gunler/2026-03-14.md
- alışveriş · Bisiklet lambası bakarken üçten fazla seçenek sunulunca kararsız kaldığını, en fazla üç öneri istediğini söyledi
```

Bu tercih artık sonraki sohbetlerin de okuyabildiği kayıttadır.

## Özellikler

- **Düz dosya.** Her şey Markdown ve git. Veritabanı, sunucu ve ek paket yok.
- **Korunan geçmiş.** Eski bir günü silen ya da değiştiren kaydı git kancası reddeder. Silme ancak kullanıcının açık isteğiyle yapılır.
- **Onay bekleyen çıkarımlar.** Yapay zekânın kendi çıkardığı bilgi ayrı bir dosyada durur, onaylanmadan karar sayılmaz.
- **Türkçe arama.** `İTALYANCA` araması `italyanca` geçen satırları da getirir; aynen geçmeyen kelimenin ekli hâline bakılır (`kayıt`, `kaydı`).
- **Proje kartı.** Bir proje klasöründe sohbet açıldığında o projenin son durumu kendiliğinden gelir.

## İkinci beyin sistemlerinden farkı

| | Yaygın ikinci beyin sistemleri | Vakanüvis |
|---|---|---|
| **Odak** | Not, makale, video ve görev arşivi | Kullanıcının kararları, tercihleri ve işlerinin durumu |
| **Geçmiş** | Korunması çoğunlukla yapay zekânın dikkatine bağlı | Git kancasıyla korunur |
| **Kapsam** | Bazıları yalnız kendi klasöründe çalışır | Bütün projelerde aynı kayıt |
| **Boyut** | Bazılarında on binlerce satır kod, arama dizini, arka plan işleri | Yaklaşık 2.000 satır Python, arka plan işi yok |

## Kurulum

Gerekenler: Python 3 ve git. macOS'ta denendi; Linux'ta denenmedi, Windows desteklenmiyor.

Uydurma bir kişinin kaydıyla denemek için:

```sh
git clone https://github.com/hburakalemdar/vakanuvis
cd vakanuvis
./kur ~/vakanuvis-deneme --ornek
cd ~/vakanuvis-deneme
araclar/ara sürüş
```

Geçmişi bozma denemesi:

```sh
echo "- iş · tek satır" > gunler/2026-03-27.md
araclar/kaydet gunler/2026-03-27.md -m "deneme"
```

```
eklemeli dosya: gunler/2026-03-27.md içinde silinen/araya eklenen satır var. …
kaydet: commit atılmadı …
```

Boş bir kayıt açmak için, depo klasöründe:

```sh
./kur ~/Vakanuvis
```

Komut, Claude Code ve Codex ayarlarına eklenecek satırları gösterir; ayar dosyalarına kendisi yazmaz. Yedek için **gizli** bir uzak depo bağlanmalıdır, aksi hâlde kayıt yalnız bilgisayarda kalır. Kayıtlar kullanılan yapay zekâ hizmeti tarafından okunur; şifre ve anahtar yazılmamalıdır.

## Yapı

| Dosya | İçeriği |
|---|---|
| `gunler/` | Gün gün olaylar |
| `alanlar/` | Spor, dil, sağlık gibi konuların son durumu |
| `projeler/`, `fikirler/` | Her proje ve fikir için kısa bir kart |
| `profil.md`, `program.md` | Kullanıcı bilgisi ve haftalık saatler |
| `bekleyen.md` | Onay bekleyen çıkarımlar |

| Araç | İşi |
|---|---|
| `kaydet` | Değişikliği kaydeder ve gönderir; aynı anda yazan iki sohbetin satırlarını da korur |
| `koruma` | Geçmişin silinmesini engelleyen git kancası |
| `ara` | Bütün kayıtta Türkçe arama |
| `kart` | Proje kartını sohbetin başında verir |
| `acik` | İstendiğinde tarihi geçmiş planları listeler |

Yapay zekânın uyduğu kuralların tamamı [KURALLAR.md](sablon/KURALLAR.md) dosyasındadır.

## Ölçümler ve testler

Laf arasında söylenen 12 bilginin 11'i kaydedildi. Eski sohbetlerde kaçırılmış bilgilerden kurulan daha zor sınavda bu sayı 32'de 14'tür. Yöntem ve sınırlar [OLCUM.md](OLCUM.md) dosyasındadır.

Araçların 190 testi var:

```sh
for t in acik ara kart kaydet koruma; do python3 -m unittest discover araclar/test/$t; done
```

## English

Vakanüvis ("court chronicler") is a persistent personal record for Claude Code and Codex. Decisions, preferences and project status are written to plain Markdown during the conversation, and the next session picks up from there. Git hooks reject any commit that deletes or rewrites past days. No database, no dependencies. The rules and tool messages are in Turkish.

## Lisans

[MIT](LICENSE)
