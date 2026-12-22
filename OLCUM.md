# Ölçümler

Sistem bir kişinin gerçek kaydı üzerinde geliştirildi. Aşağıdaki sayılar o kayıtla yapılan küçük sınavlardan gelir; kayıt kişisel olduğu için sınav soruları bu depoda yoktur ve sonuçlar buradan yeniden üretilemez.

| Claude ile sınav, her mesaj bir kez soruldu | Önceki kurallar | Bu sürüm |
|---|---|---|
| Laf arasında söylenen 12 bilgiden kaydedilen | 6 | 11 |
| Kaydedilmemesi gereken 24 mesajdan kaydedilen | 0 | 0 |
| 22 gerçek arama sorusundan doğru dosyası ilk 5 sonuçta çıkan | 15 | 17 |

Sayıların sınırları:

- Kurallar ve arama geliştirilirken bu soruların bir kısmına bakıldı. Hiç bakılmamış 8 ekli soruda kazanç 6'dan 7'ye çıkmakla sınırlı kaldı.
- Aynı 12 bilgide Codex önceki kurallarla da hepsini kaydediyordu; yeni kurallar ona bir şey katmadı ve 12 gereksiz mesajdan birini kaydetti.
- Daha zor bir sınavda, eski sohbetlerde gerçekten kaçırılmış 32 bilginin 14'ü için kayıt yapıldı; kaydın doğruluğu ayrıca puanlanmadı. Aynı sınavda 20 sıradan mesajın 4'ü de gereksiz yere kaydedildi.

Laf arasında söylenen sıradan bilgiyi kaçırmak sistemin bilinen en büyük zayıflığıdır.
