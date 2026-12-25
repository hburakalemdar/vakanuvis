# Vakanüvis

**Türkçe** · [English](README.en.md)

**Claude Code ve Codex'in, konuşma sırasında kendi tuttuğu kişisel kayıt.**

Konuşurken verilen kararlar, laf arasında söylenen tercihler ve işlerin son durumu git altındaki düz Markdown dosyalarına yazılır. Sonraki oturum, hangi projede açılırsa açılsın aynı kaydı okur. Amaç, aynı şeyi her oturumda yeniden anlatmamaktır.

Vakanüvis, olup biteni günü gününe yazan saray tarihçisidir. Burada o görev yapay zekânındır; kullanıcı ayrıca not tutmaz.

Python, yalnız standart kütüphane · 206 test · [MIT](LICENSE)

## Kayıtta bir gün

Depodaki örnek kayıt uydurma bir kişinin, Deniz'in kaydıdır. Deniz 14 Mart'ta bisiklet lambası sorarken, üçten fazla seçenek görünce kararsız kaldığını da söyler. "Bunu yaz" demesi gerekmez; o günden kayıtta iki satır kalır:

```
gunler/2026-03-14.md
- alışveriş · Bisiklet lambası bakarken üçten fazla seçenek sunulunca kararsız kaldığını, en fazla üç öneri istediğini söyledi

bekleyen.md
- 2026-03-14 · profil · çıkarım · Seçenek değerlendirirken en fazla üç öneri görmek istiyor · dayanak: gunler/2026-03-14.md
```

İlki söylenendir; günlük dosyası yalnız sona eklenen satırı kabul eder. İkincisi yapay zekânın bundan çıkardığı genellemedir ve Deniz onaylayana kadar karar gibi uygulanmaz.

## Denemek için

Python 3 ve git yeterlidir, kurulacak paket yoktur. Aşağıdaki komutlar Deniz'in kaydını geçici bir klasöre kurar; yapay zekâ ayarlarına dokunmaz.

```sh
git clone https://github.com/hburakalemdar/vakanuvis
cd vakanuvis
./kur /tmp/vakanuvis-deneme --ornek
cd /tmp/vakanuvis-deneme
```

Podcast fikri ne olmuştu?

```console
$ araclar/ara podcast
ara: 2 satır · 2 dosya
[kayıt] fikirler/podcast.md (1)
  fikirler/podcast.md:1: # Haftalık Kısa Podcast
[kayıt] gunler/2026-03-24.md (1)
  gunler/2026-03-24.md:1: - iş · Haftalık kısa podcast fikrinden düzenli kayıt ve kurgu süresi bulamayacağı için vazgeçti → fikirler/podcast.md
```

Geçmiş bir günü değiştiren commit reddedilir:

```console
$ echo "- spor · bambaşka bir satır" > gunler/2026-03-27.md
$ git commit -am "eski günü değiştir"
eklemeli dosya: gunler/2026-03-27.md içinde silinen/araya eklenen satır var. --no-verify kullanma, kullanıcıya bildir.
  (ilk fark 1. satırda; eklemeli dosyaya yalnız son satırın ardına eklenir. Kullanıcının istediği silme: commit mesajı `Kullanıcı istedi:` ile başlar ve aynı commit o günün gunler/ dosyasına satır ekler.)
```

Kancanın mesajı yapay zekâya yazılmıştır; reddedilen oturum ne yapacağını oradan öğrenir.

## Nasıl çalışır

- **Yazan yapay zekâdır.** Neyin kalıcı olduğuna oturum, [KURALLAR.md](sablon/KURALLAR.md) dosyasına göre konuşma sırasında karar verir ve aynı cevapta yazar. Konuşma dökümü alınmaz, arka planda çalışan bir iş yoktur. Her yazma bir commit'tir; `araclar/kaydet` commit eder ve uzak depoya gönderir. Git kancaları klonla gelmediği için, başka bilgisayara alınan kopyada eksik kancaları da ilk yazmada kurar.
- **Okuma kısa başlar.** Oturum açılırken birkaç satırlık `BASLANGIC.md` yüklenir; bir konunun güncel durumuna ve geçmişine o konu açılınca bakılır.
- **Söylenen ile çıkarılan ayrı durur.** Kullanıcının sözü, yapay zekânın önerisi ve doğrulanmış sonuç ayrı yazılır. Oturumun kendi çıkarımı `bekleyen.md` dosyasında onay bekler.
- **Arama Türkçeye göredir.** `araclar/ara` büyük `İ` ile `i`'yi, `â` ile `a`'yı eş sayar; `gerginlik` arandığında `gerginliği` geçen satırı da getirir.

```
~/Vakanuvis
├── BASLANGIC.md   her oturumun okuduğu giriş
├── KURALLAR.md    neyin nereye, nasıl yazılacağı
├── profil.md      kullanıcıya dair kalıcı bilgi
├── program.md     haftalık saatler
├── gunler/        gün gün olanlar
├── alanlar/       spor, dil gibi konuların güncel durumu
├── projeler/      her projenin kısa kartı
├── fikirler/      konuşulan fikirler ve ne oldukları
├── bekleyen.md    onay bekleyen çıkarımlar
└── araclar/       kaydet, koruma (git kancası), ara, kart, acik
```

## İkinci beyin sistemlerinden farkı

Yapay zekâ destekli ikinci beyin sistemleriyle aynı ihtiyaçtan doğar, dört yerde ayrılır:

- **Arşiv değil, kullanıcının kendisi.** Yalnız kararlar, tercihler ve işlerin durumu tutulur. Bu sistemlerin çoğu not, makale ve video arşivini de üstlenir; o yük olmayınca kayıt kısa ve okunur kalır.
- **Geçmişi kanca korur.** Günlükler ve değişiklik kayıtları gibi eklemeli dosyalarda satır silen ya da değiştiren commit'i git kancası reddeder; bu iş yapay zekânın dikkatine bırakılmaz. Silme yalnız `Kullanıcı istedi:` ile başlayan commit'le yapılır. Güncel durum dosyaları ise yerinde düzenlenir; kanca onlarda dosyanın silinmesini ve metnin yarıdan fazlasının tek commit'te yitmesini reddeder, daha küçük kayıplarda çıkan satırları yapay zekâya tek tek gösterir.
- **Bütün projelerde aynı kayıt.** Giriş dosyası yapay zekânın genel kural dosyasına bağlanır; oturum hangi klasörde açılırsa açılsın aynı kaydı okur ve aynı kayda yazar. Bu sistemlerin bazıları yalnız kendi klasöründe çalışır. İsteğe bağlı oturum kancası kurulursa, proje klasöründe açılan oturuma o projenin kartı da kendiliğinden gelir.
- **Küçüktür.** Veritabanı, sunucu, arama dizini yoktur; tamamı yaklaşık 2.200 satır Python'dur. Bu sistemlerin bazıları on binlerce satırdır.

## Kurulum

Depo klasöründe:

```sh
./kur ~/Vakanuvis
```

Komut boş bir kayıt açar, git deposunu ve kancaları kurar. Claude Code ve Codex'e eklenecek satırları ekrana yazar; ayar dosyalarına kendisi dokunmaz.

Kayıt başka projelerden de yazıldığı için yapay zekâ aracının izinleri buna uygun olmalıdır. Claude Code, izin verilmemişse her yazmada onay ister. Codex varsayılan ayarda çalışma klasörünün dışına yazamaz ve ağa çıkamaz; kayıt klasörüne yazma ve ağ izni verilmezse kayıt yazılamaz ya da uzak depoya gönderilemez.

Kurulu bir kaydın araçları, bu depo güncellendikten sonra şöyle yenilenir; kayıtlara ve `KURALLAR.md` dosyasına dokunulmaz:

```sh
./kur --guncelle ~/Vakanuvis
```

Kayıt kişiseldir: yedek için bağlanacak uzak depo gizli olmalıdır, bağlanmazsa kayıt yalnız o bilgisayarda durur. Dosyaları kullanılan yapay zekâ hizmeti de okuduğundan kayda şifre ya da anahtar yazılmamalıdır.

## Sınırlar

- Kayıt yapay zekânın o anki dikkatine bağlıdır ve bazen kaçırır. Claude ile yapılan küçük bir sınavda laf arasında söylenen 12 bilginin 11'i kaydedildi. Eski sohbetlerde gerçekten kaçırılmış bilgilerle kurulan daha zor sınavda 32 bilginin 14'ü kaydedildi, 20 sıradan mesajın 4'ü de gereksiz yere yazıldı. Yöntem ve sayıların sınırları [OLCUM.md](OLCUM.md) dosyasındadır.
- Kanca yanlışlıkla silmeye karşıdır. Güncel dosyalardaki küçük kayıplarda ve koruma araçlarının değiştirilmesinde yalnız uyarır.
- Silinen satır git geçmişinde ve uzak depoda durmaya devam eder.
- macOS ve Linux'ta çalışır. Windows'ta WSL gerekir; WSL ile denenmedi.
- Arayüz, kurallar ve arama Türkçedir.

## Testler

Testlerin tamamı birkaç dakika sürer:

```sh
for t in acik ara kart kaydet koruma kur; do python3 -m unittest discover araclar/test/$t; done
```
