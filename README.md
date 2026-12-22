# Vakanüvis

**Yapay zekân her sohbette seni baştan tanımasın.**

Vakanüvis, Claude Code ya da Codex ile konuşurken verdiğin kararları, tercihlerini ve işlerinin son durumunu senin yerine yazar. Yeni bir sohbet açtığında yapay zekâ bu notları okur ve kaldığın yerden devam eder.

Adını Osmanlı'nın resmî tarihçisinden alır: sen yaşarsın, kaydı o tutar.

## Bir örnek

Mart ayında bisiklet lambası bakıyorsun:

> **Sen:** Şu lambalardan hangisi iyi? Bu arada bana üçten fazla seçenek sunma, kararsız kalıyorum.

Yapay zekâ cevabını verir, o günün dosyasına da bir satır ekler:

```
gunler/2026-03-14.md
- alışveriş · Bisiklet lambası bakarken üçten fazla seçenek sunulunca kararsız kaldığını, en fazla üç öneri istediğini söyledi
```

Haftalar sonra başka bir sohbette kulaklık sorduğunda bunu yeniden söylemen gerekmesin diye.

## Neden düz dosya?

- **Açıp okuyabilirsin.** Her şey Markdown; veritabanı, sunucu, ek paket yok.
- **Geçmiş kaybolmaz.** Yapay zekâ eski bir günü sen istemeden silmeye ya da değiştirmeye kalkarsa git kancası kaydı reddeder.
- **Tahmin, gerçek yerine geçmez.** Yapay zekânın senden duymadığı, kendi çıkardığı şey ayrı bir dosyada onayını bekler.
- **Türkçe arar.** `İTALYANCA` yazınca `italyanca` geçen satırlar da gelir; kelime aynen geçmiyorsa ekli hâline bakar (`kayıt` ve `kaydı` gibi).

## Dene

Python 3 ve git yeterli. Örnek kayıt, uydurma biri olan Deniz'e ait.

```sh
git clone https://github.com/hburakalemdar/vakanuvis
cd vakanuvis
./kur ~/vakanuvis-deneme --ornek
cd ~/vakanuvis-deneme
araclar/ara sürüş
```

Şimdi geçmişi bozmayı dene:

```sh
echo "- iş · tek satır" > gunler/2026-03-27.md
araclar/kaydet gunler/2026-03-27.md -m "deneme"
```

```
eklemeli dosya: gunler/2026-03-27.md içinde silinen/araya eklenen satır var. …
kaydet: commit atılmadı …
```

## Kendin için kur

```sh
./kur ~/Vakanuvis
```

Komut boş bir kayıt açar ve Claude Code ya da Codex ayarına ekleyeceğin satırları gösterir. Ayarlarına kendisi dokunmaz.

- Yedek için **gizli** bir GitHub deposu bağla. Bağlamazsan kayıt yalnız bilgisayarında kalır.
- Kayıtları okuyan, kullandığın yapay zekâ hizmetidir. Şifre ve anahtar yazdırma.

## İkinci beyin sistemlerinden farkı

Yapay zekâya bağlanan ikinci beyin sistemleriyle temel fikir aynı: önemli olanı dosyaya yaz, sonraki sohbette geri oku. Ayrıldıkları yer, neyi topladıkları ve ne kadar büyük oldukları.

| | İkinci beyin sistemlerinde yaygın olan | Vakanüvis |
|---|---|---|
| **Ne toplar?** | Notlar, makaleler, videolar, görevler | Yalnız seni: kararların, tercihlerin, işlerinin durumu |
| **Bilgi sohbete nasıl gelir?** | Birçoğu ilgili notu kendiliğinden getirir | Yapay zekâ kısa bir giriş okur, gerisini gerekince kendisi arar |
| **Nerede çalışır?** | Bazıları yalnız kendi klasöründe açılan sohbette | Hangi projede sohbet açarsan aç aynı kayıt |
| **Geçmişi kim korur?** | Çoğunlukla yapay zekânın dikkati | Git kancası; eski günü değiştiren kayıt reddedilir |
| **Ne kadar büyük?** | Arama dizini, arka plan işleri, bazılarında on binlerce satır kod | Yaklaşık 2.000 satır Python, arka planda çalışan bir şey yok |
| **Görünüm** | Çoğu not uygulamasıyla birlikte gelir | Düz dosyalar, arayüz yok |

Okuduklarını biriktirmek, notlarını görsel olarak gezmek ya da ilgili notun her mesajda kendiliğinden gelmesini istiyorsan ikinci beyin sistemi sana daha uygun. Yapay zekânın seni ve işlerini hatırlamasını, bunu da baştan sona okuyabileceğin küçük bir sistemle yapmasını istiyorsan Vakanüvis bunun için.

## İçinde ne var?

| Dosya | İçeriği |
|---|---|
| `gunler/` | Gün gün olanlar |
| `alanlar/` | Spor, dil, sağlık gibi konuların son durumu |
| `projeler/`, `fikirler/` | Her proje ve fikir için kısa bir kart |
| `profil.md`, `program.md` | Sen ve haftalık saatlerin |
| `bekleyen.md` | Onayını bekleyen çıkarımlar |

| Araç | İşi |
|---|---|
| `kaydet` | Değişikliği kaydeder ve gönderir; iki sohbet aynı anda yazdıysa ikisini de korur |
| `koruma` | Geçmişin silinmesini engelleyen git kancası |
| `ara` | Bütün kayıtta Türkçe arama |
| `kart` | Proje klasöründe sohbet açılınca o projenin kartını yapay zekâya verir |
| `acik` | Sen istersen tarihi geçmiş planları listeler |

Yapay zekânın uyduğu kuralların tamamı [KURALLAR.md](sablon/KURALLAR.md) dosyasında.

## Ne kadar iyi çalışıyor?

Kusursuz değil. Laf arasında söylenen 12 bilgiden 11'ini yazdı, ama daha zor bir sınavda 32 bilginin yalnız 14'ünü yakaladı. En büyük eksiği bu: sıradan bir cümlede geçen bilgiyi kaçırabiliyor. Nasıl ölçüldüğü ve sınırları [OLCUM.md](OLCUM.md) dosyasında.

macOS'ta denendi, Linux'ta denenmedi, Windows'ta çalışmaz. 190 testi çalıştırmak için:

```sh
for t in acik ara kart kaydet koruma; do python3 -m unittest discover araclar/test/$t; done
```

## In English

Vakanüvis ("court chronicler") keeps a personal record for you while you talk to Claude Code or Codex. It writes down your decisions, preferences and project status in plain Markdown, so the next session picks up where you left off. Git hooks reject any commit that deletes or rewrites past days. No database, no dependencies. The rules and tool messages are in Turkish.

## Lisans

[MIT](LICENSE)
