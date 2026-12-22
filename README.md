# Vakanüvis

**Yapay zekânın tuttuğu kişisel kayıt sistemi.** Vakanüvis, Osmanlı'da olayları günü gününe yazan resmî tarihçiydi. Burada da siz yaşarsınız, kaydı yapay zekâ tutar.

Claude Code ya da Codex ile konuşurken verdiğiniz kararlar, tercihleriniz, fikirleriniz ve projelerinizin durumu düz metin dosyalarına yazılır. Sonraki oturum bunları okur ve kaldığı yerden devam eder. Veritabanı, sunucu ya da ek paket yoktur; yalnız Markdown, git ve Python'un kendi kütüphanesi vardır.

> *English:* Vakanüvis means "court chronicler". It is a personal record system written and maintained by your AI coding assistant. Related to a "second brain", but you do not take the notes: the assistant records your decisions, preferences and project status so the next session can pick up where you left off. Plain Markdown and git, no database and no dependencies. Git hooks stop the assistant from silently deleting or overwriting what it recorded earlier. Rules, tool messages and docs are in Turkish.

## İkinci beyin mi?

Akrabası sayılır ama tam olarak o değildir. Alışılmış ikinci beyinde notu siz alır, siz düzenlersiniz; amaç okuduklarınızı ve düşündüklerinizi biriktirip sonra kullanmaktır. Vakanüvis'te kaydı yapay zekâ tutar ve konusu sizsiniz: ne karar verdiniz, neyi neden değiştirdiniz, hangi iş nerede kaldı. Makale, alıntı ya da ders notu arşivi değildir; amacı bir sonraki konuşmada her şeyi baştan anlatmamanızdır.

## Nasıl çalışır

Konuşma sırasında "bisiklet lambası bakıyorum, bana en fazla üç seçenek göster" dediğinizde yapay zekâ size cevap verir, bu tercihi de o günün dosyasına ekler. Neyin yazılacağını [KURALLAR.md](sablon/KURALLAR.md) anlatır, yazılanın bozulmamasını ise git kancaları sağlar.

| Araç | Ne yapar |
|---|---|
| `kaydet` | Yalnız verilen dosyaları kaydeder, uzaktaki değişikliklerle birleştirir ve gönderir. İki oturum aynı güne satır eklediyse ikisini de korur. |
| `koruma` | Git kancasıdır. Geçmiş günlerin silinmesini ya da değiştirilmesini, güncel dosyaların boşaltılmasını reddeder. |
| `ara` | Türkçe harflere ve eklere göre arar: `İTALYANCA` yazınca `italyanca` geçen satırı bulur; kelime bir dosyada aynen geçmiyorsa ekli hâline de bakar (`kayıt` → `kaydı`). |
| `kart` | Bir proje klasöründe oturum açılınca o projenin kısa durum kartını yapay zekâya verir. |
| `acik` | Tarihi geçmiş planları, varsa sonucu olabilecek kayıtla yan yana listeler. Plan, `- sonuç · gunler/2026-03-03.md:3 · plan 2026-03-05 italyanca · oldu` gibi bir satır yazılınca listeden düşer. Siz çağırmadıkça çalışmaz. |

## Denemek

Python 3 ve git yeterlidir. Betikler macOS'ta denendi; Linux'ta denenmedi, Windows desteklenmez.

```sh
git clone https://github.com/hburakalemdar/vakanuvis
cd vakanuvis
./kur ~/vakanuvis-deneme --ornek      # uydurma bir kişinin kaydıyla kurar
cd ~/vakanuvis-deneme
araclar/ara sürüş
```

Geçmişi silmeyi denerseniz kanca durdurur:

```sh
echo "- iş · tek satır" > gunler/2026-03-27.md
araclar/kaydet gunler/2026-03-27.md -m "deneme"
# eklemeli dosya: gunler/2026-03-27.md içinde silinen/araya eklenen satır var. …
```

## Kendi kaydınızı açmak

```sh
./kur ~/Vakanuvis
```

Komut boş bir kayıt klasörü açar ve yapay zekânın ayar dosyasına ekleyeceğiniz satırları gösterir. O dosyalara kendisi yazmaz. Kaydın yedeklenmesi için **gizli** bir uzak depo bağlamanız gerekir; bağlamazsanız `kaydet` commit'i yalnız bilgisayarınızda bırakır ve bunu söyler.

Kayıtlarınız konuştuğunuz yapay zekâ hizmetine gider, çünkü onları okuyan odur. Şifre ve anahtar yazdırmayın.

## Klasör düzeni

```
BASLANGIC.md      her oturumda okunan kısa giriş
KURALLAR.md       ne, nereye, nasıl yazılır
profil.md         kullanıcı hakkında kalıcı bilgi
program.md        haftalık saatler
gunler/           gün gün olaylar; yalnız sona eklenir
alanlar/<alan>/   her alanın şu anki durumu ve değişiklik tarihçesi
projeler/         proje kartları
fikirler/         konuşulan fikirler ve akıbetleri
bekleyen.md       yapay zekânın çıkardığı, sizin henüz onaylamadığınız şeyler
defter.md         saklamak istediğiniz sözler ve notlar
degisiklikler.md  haftalık program neden, ne zaman değişti
proje-gecmisi.md  kartlardan taşınan eski proje bilgisi
```

Yapay zekânın kendi çıkarımı `bekleyen.md` dosyasında durur ve siz onaylayana kadar karar sayılmaz.

## Ölçümler

Sistem bir kişinin gerçek kaydı üzerinde geliştirildi. Aşağıdaki sayılar o kayıtla yapılan küçük sınavlardan gelir; kayıt kişisel olduğu için sınav soruları bu depoda yoktur ve sonuçlar buradan yeniden üretilemez.

| Claude ile sınav, her mesaj bir kez soruldu | Önceki kurallar | Bu sürüm |
|---|---|---|
| Laf arasında söylenen 12 bilgiden kaydedilen | 6 | 11 |
| Kaydedilmemesi gereken 24 mesajdan kaydedilen | 0 | 0 |
| 22 gerçek arama sorusundan doğru dosyası ilk 5 sonuçta çıkan | 15 | 17 |

Bu sayıları okurken şunları bilin:

- Kurallar ve arama geliştirilirken bu soruların bir kısmına bakıldı. Hiç bakılmamış 8 ekli soruda kazanç 6'dan 7'ye çıkmakla sınırlı kaldı.
- Aynı 12 bilgide Codex önceki kurallarla da hepsini kaydediyordu; yeni kurallar ona bir şey katmadı ve 12 gereksiz mesajdan birini kaydetti.
- Daha zor bir sınavda, eski sohbetlerde gerçekten kaçırılmış 32 bilginin 14'ü için kayıt yapıldı; kaydın doğruluğu ayrıca puanlanmadı. Aynı sınavda 20 sıradan mesajın 4'ü de gereksiz yere kaydedildi.

Laf arasında söylenen sıradan bilgiyi kaçırmak sistemin bilinen en büyük zayıflığıdır.

Temel fikir yeni değildir; yapay zekâya kalıcı bellek veren başka araçlar da vardır. Vakanüvis'in farkı kaydın okunabilir düz metin olması, geçmişin kancalarla korunması ve Türkçe aramadır.

## Testler

190 test vardır ve hepsi uydurma örnek kayıtla çalışır.

```sh
for t in acik ara kart kaydet koruma; do python3 -m unittest discover araclar/test/$t; done
```

## Lisans

[MIT](LICENSE)
