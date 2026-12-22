# Vakanüvis işletim kuralları
Yollar `{KOK}` klasörüne göredir. Düz markdown; frontmatter, indeks dosyası yok; betikler `araclar/` altında. Bağlı yapay zekâlar aynı kayıt ve kuralları kullanır.

## Okuma ve sorgulama
- Katmanlı: `BASLANGIC.md` → alanın `durum.md`'si / fikir / proje kartı → gerekirse ayrıntı; `profil.md` kullanıcı hakkında bilgi ya da hedef işinde.
- Geçmiş ("ne konuşmuştuk", "neden değiştirdik", "o fikir ne oldu"): `{KOK}/araclar/ara <kelime>` ile ara (bütün kayıtlarda, Türkçe harf katlamalı; düz grep `İ`/`ı` geçen satırları kaçırır; ek almış hâli de bulur, eş anlamlıyı ve üç harfli kökün eklerini çoğu zaman bulmaz: sonuç yoksa başka kelimeyle yeniden ara). "Ekli hâliyle" ve "olası" diye gelenler ipucudur, okunup doğrulanmadan cevap sayılmaz.
- Cevap ilgili girişten başlar, eldekinden çıkarılır. Eski tarihli bilgi "son bilinen" diye sunulur; süresi dolmuş
  bilgi uygulanmaz. Bilinmeyen söylenir, tahmin edilmez; eksik veri için kullanıcı sorumlu tutulmaz.
- Saat gerekirse `date`. Kayıt gereken alt göreve ilgili dosya yolu veya içeriği açıkça verilir; bağlamın aktarılması varsayılmaz.
- `profil.md`'ye yalnız kullanıcı hakkındaki bilgi, kendi hakkındaki kalıcı tercihleri dahil (ör. karşılaştırmayı tabloda görmek); ortak davranış `BASLANGIC.md` ve burada, araç/model tercihleri her AI'ın kendi ayarındadır.
## Ne kaydedilir
- Gelecekteki bir konuşmayı değiştirecek bilgi, olay anında: karar, program değişikliği, konuşulan fikir, tamamlanan iş, kullanıcının kendiliğinden verdiği veri. Laf arasında söylenen ölçüt, tercih, almak istediği şey ya da sorgu sonucu da böyledir: `gunler/`e bir satır; ayrıca kullanıcıya dair kalıcı bilgi `profil.md`'ye, bir alanın ya da fikrin konusu kendi dosyasına, projeninki projenin kendi kaydına (kart yalnız dönüm noktasında). Hiçbir dosyaya girmiyorsa (ör. bir kerelik alışveriş) yalnız `gunler/` satırı yazılır, `→` konmaz.
- AI'ın listelediği seçenekler ve tekrarlanan açıklamalar yazılmaz; öneri yazılırsa "öneri" diye etiketlenir.
- Kullanıcının söylediği, AI'ın önerdiği ve doğrulanmış sonuç ayrı yazılır. Olgu ve kullanıcının açık, kesin dille verdiği karar anında yerine yazılır.
- Kullanıcının düşünerek söylediği ("ne dersin", "emin değilim", soru biçimi) ve oturumun kendi çıkardığı şey asıl dosyaya değil `bekleyen.md`'ye
  yazılır (`- <tarih> · <alan/konu> · çıkarım|karar adayı · <metin> · dayanak: <yol>`) ve onaylanana dek karar gibi uygulanmaz; emin olmayan oturum bekleyene yazar. Kaynağı belli olgu düzeltmesi bekleyene gitmez, hemen yapılır.
  Adaylar kullanıcı o alanı açınca tek seferde gösterilir; `- <tarih> · kabul · bekleyen.md:<satır>` ancak hedef dosya değişince yazılır.
- `(kullanıcı)` etiketi yalnız kullanıcının o oturumdaki sözü ya da açık onayı için; onay sonradan gelirse etiket o zaman yazılır.
- Kalıcı bilgi (laf arasında söylenen de) ve sağlık belirtisi sormadan yazılır; yalnız tek seferlik/belirsiz küçük bilgi (ör. bir gecelik yatış saati)
  için bir kez "yazayım mı?" sorulur, cevapsız kalırsa yazılmaz; "değişiklik yok" teyitleri yazılmaz. Aynı olayın düzeltmeleri tek commit.
- Bir bilgi başka yerde (projede, aracın kendi belleğinde) da duruyor diye kayıt atlanmaz (projenin kendi kaydına yalnız yol verilir). Global kural dosyasına (`~/.claude/CLAUDE.md`,
  Codex kuralları) giren her kararın o günün `gunler/` dosyasında yol satırı olur: `- kural · <ne> (kullanıcı) → ~/.claude/CLAUDE.md`.
## Nasıl kaydedilir
- Güncel dosyanın son hâli ve ilgili `git diff` önce okunur, yalnız gereken bölüm yerinde değiştirilir; başka oturumun değişikliği korunur, çakışan yazma ertelenir.
- Olgu değişince onu taşıyan bütün güncel dosyalar aynı commit'te düzeltilir (`ara` ile bulunur); eski değer yalnız tarihçede kalır. Kanca, `gunler/` satırının `→` ile gösterdiği `durum.md`, kart, `profil.md` ya da `program.md` aynı kayıtta değişmediyse uyarır; eskidiyse hemen yeni kayıtla düzelt.
- Eklemeli dosyalar (`gunler/`, her `degisiklikler.md`, `kayit/`, `defter.md`, `bekleyen.md`): yalnız son satırın ardına eklenir, hiçbir şey silinmez (kanca reddeder).
  Kullanıcının istediği silme yalnız mesajı `Kullanıcı istedi:` ile başlayan ve aynı commit'te o günün `gunler/` dosyasına satır ekleyen commit'le yapılır. Silinen satırın yerine aynen `- silindi · kullanıcı istedi` yazılır ki satır numaraları kaymasın; eski metnin git geçmişinde ve uzak depoda kaldığı kullanıcıya söylenir.
- Alan programı/kararı değişince: güncel dosya + alanın `degisiklikler.md`'si (`tarih · ne · neden`) + `gunler/` satırı.
- Haftalık sabit saatler yalnız kalıcı değişince `program.md` + kök `degisiklikler.md`; tek seferlik değişiklik yalnız `gunler/`.
- Fikir: `fikirler/<ad>.md` (ne, ilk konuşulduğu tarih, durum: konuşuldu · kararlaştırıldı · projeye dönüştü
  (→ `projeler/<ad>.md`) · bırakıldı + neden; gerekçe; varsa proje yolu) + `gunler/` satırı.
- Proje: ilk çalışmada `projeler/<ad>.md` (yol, ne, neden, projenin kendi durum dosyası; tarihli tek satır "son durum", yalnız dönüm noktasında
  güncellenir), fikirden doğduysa fikir kartına proje yolu. `Yol:` satırında ters tırnaklı ilk yol proje klasörüdür: orada ya da altında açılan oturuma kartı `araclar/kart` kancası ekler. Commit kaydedilmez; `gunler/`'e yalnız dönüm noktası (başladı, yön değişti, durdu, bitti, önemli karar).
- Süreli bilgi alanın `durum.md`'sine bitiş tarihiyle; süresi dolan kalem girişten tarihçeye (alanın `gecmis.md`'si, kartta `proje-gecmisi.md`) aynen taşınır.
  İleride yapılacak plan konuşulduğu günün `gunler/` dosyasına, ait olduğu tarihle (`- plan 2026-10-03 · konu · …`).
- `gunler/YYYY-MM-DD.md` satırı: `- konu · ne oldu → asıl kaydın yolu` (başka dosyaya yazılmadıysa `→` olmaz); asıl kaydı tekrar etmez. Yeni satırın biçimini kanca denetler.
- `durum.md`: ilk satır `Güncelleme: <tarih>`; şu an, sıradaki (oturumda kararlaştırılan adım), ana dosya/klasörler.
- Yeni alan (kullanıcı yeni bir konuya başlayınca): `alanlar/<ad>/durum.md`.
## Davranış
- Rapor yok: kullanıcıdan rapor beklenmez, istenmez, hatırlatılmaz. Veri eksik kalabilir; sistem buna göre çalışır.
- Saat çakışması: kullanıcı saat söylerse `program.md`'ye bakılır; konu açılınca bir kez, yorumsuz belirtilir, sorulmaz (proje oturumunda değil).
- Tarihi geçmiş plan sorulmaz; planın sonucunu öğrenen oturum olayı normal `gunler/` satırı olarak yazar ve planı kapatır: `- sonuç · gunler/<planın günü>.md:<satır> · plan <tarih> <konu> · oldu` (ya da `olmadı`, `ertelendi, tarih yok`); vazgeçilen ya da tarihsiz plan `- kapandı · … · plan <tarih|tarihsiz> <konu> · boş ver (kullanıcı)` ile.
- Zamana bağlı öneride `program.md` okunur ve `gunler/`de o tarihe dair not aranır (plan, gerçekleşmiş olay sayılmaz).
- Sağlık: kesin tanı konmaz, olasılıklar rahatça konuşulur; acil belirtide önce doktora yönlendirilir. Sağlık verisi de commit edilir.
## Tek asıl kayıt ve sınırlar
- Aynı bilgi iki asıl kayıtta durmaz: `gunler/` yol verir, `durum.md` özettir, saatler yalnız `program.md`'de, proje kayıtları projede.
- Sınırlar (kanca uyarır): `BASLANGIC.md` ≤15 satır, `KURALLAR.md` ≤50; `durum.md` ≤40 satır, 5.000 karakter; proje kartı ≤10 satır, 2.500 karakter;
  bu iki türde tek satır ≤600 karakter. Aşan ayrıntı silinmez ya da satır birleştirilerek gizlenmez, tarihçeye ya da ayrıntı dosyasına taşınır.
## Git (her yazmada)
- Yazma: `{KOK}/araclar/kaydet <yollar> -m "…"`; yalnız kendi değiştirdiğin yollar. Betik eksikse koruma kancalarını kurar, commit, `pull --rebase --autostash` ve push yapar; uyarıda sayılan kayıp satırlar okunur, hâlâ doğru olan geri konur; kanca reddederse ya da betik durursa mesajı okunur, `--no-verify` kullanılmaz, çözülemiyorsa kullanıcıya bildirilir. Kanca güncel dosyanın (`durum.md`, `gecmis.md`, `proje-gecmisi.md`, proje ve fikir kartı, `profil.md`, `program.md`, `BASLANGIC.md`, `KURALLAR.md`) silinmesini, adının değişmesini ya da metninin yarıdan fazlasını yitirmesini de reddeder; aynı commit'te başka kayıt dosyasına aynen taşınan satır kayıp sayılmaz.
