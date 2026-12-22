"""araclar/ara testleri. Sentetik kayıt, defter ve proje klasörü geçici klasörde kurulur.

Koşmak: python3 -m unittest discover araclar/test/ara
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import unittest

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(os.path.dirname(BURASI))
ARA = os.path.join(KOK, 'ara')
ORNEK = os.path.join(os.path.dirname(KOK), 'ornek')
YENIDEN = ("tek aramayla 'kayıt yok' deme: eş anlamlısıyla ya da daha az kelimeyle yeniden ara "
           '(otomobil → araba)')
BOS = 'ara: sonuç yok\n' + YENIDEN


def kos(*argv):
    r = subprocess.run([sys.executable, ARA, *argv], capture_output=True, text=True)
    return r.stdout.rstrip('\n'), r.returncode


def yaz(yol, metin, kip='w'):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, kip + ('b' if isinstance(metin, bytes) else ''), **({} if isinstance(metin, bytes) else
                                                                        {'encoding': 'utf-8'})) as f:
        f.write(metin)


class Sentetik(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='ara-test-')
        self.haf = os.path.join(self.tmp, 'Vakanuvis')
        self.defter = os.path.join(self.tmp, 'defter')
        self.proje = os.path.join(self.tmp, 'proje-x')
        yaz(os.path.join(self.haf, 'gunler', '2026-11-01.md'),
            '- ingilizce · yeni kitap\n- İngilizce dersi\n- spor · koşu\n')
        yaz(os.path.join(self.haf, 'gunler', '2026-11-05.md'), '- İNGİLİZCE sınavı\n- ışık · IŞIK yandı\n')
        yaz(os.path.join(self.haf, 'alanlar', 'ingilizce', 'durum.md'),
            'Güncelleme: 2026-11-01\nİngilizce kitap 3.0\ningilizce sınav notu\nİngilizce kelime\n')
        yaz(os.path.join(self.haf, '.git', 'x.md'), 'ingilizce git içi\n')
        yaz(os.path.join(self.haf, '.DS_Store'), b'\x00\x01ingilizce')
        yaz(os.path.join(self.defter, '2026-11-20.md'), '- 09:00 · konu · ingilizce · açık · test sonrası\n')
        yaz(os.path.join(self.proje, 'DURUM.md'), 'İngilizce modülü bitti\n')
        yaz(os.path.join(self.proje, 'gizli.md'), 'ingilizce kartta adı yok\n')
        yaz(os.path.join(self.haf, 'projeler', 'x.md'),
            f'# x\n- Yol: `{self.proje}`\n- Ayrıntı: `DURUM.md` (durum), `yok.md`\n')

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def ara(self, *a):
        return kos('--kok', self.haf, '--defter', self.defter, *a)

    def test_turkce_ciftler(self):
        cikti, rc = self.ara('ingilizce')
        self.assertEqual(rc, 0)
        self.assertEqual(cikti.split('\n')[0], 'ara: 7 satır · 4 dosya')
        for s in ('- ingilizce · yeni kitap', '- İngilizce dersi', '- İNGİLİZCE sınavı', 'İngilizce kitap 3.0'):
            self.assertIn(s, cikti)
        self.assertNotIn('git içi', cikti)
        self.assertEqual(self.ara('IŞIK')[0].split('\n')[0], 'ara: 1 satır · 1 dosya')
        self.assertEqual(self.ara('ışık')[0], self.ara('IŞIK')[0])
        self.assertEqual(self.ara('İngilizce')[0], self.ara('ingilizce')[0])

    def test_noktali_noktasiz_i_ayrilmaz(self):
        yaz(os.path.join(self.haf, 'gunler', '2026-11-06.md'), '- iş · AI aracı seçildi\n- iş · api anahtarı yenilendi\n')
        self.assertIn('AI aracı seçildi', self.ara('ai')[0])
        self.assertIn('api anahtarı yenilendi', self.ara('API')[0])

    def test_kelime_basi_one_gecer(self):
        yaz(os.path.join(self.haf, 'gunler', '2026-11-07.md'), '- ev · balkon boyandı\n')
        yaz(os.path.join(self.haf, 'gunler', '2026-11-03.md'), '- ev · konu kapandı\n')
        cikti = self.ara('kon')[0]
        self.assertLess(cikti.index('konu kapandı'), cikti.index('balkon boyandı'))

    def test_bos_sonuc(self):
        self.assertEqual(self.ara('yokboylebirsey'), (BOS, 1))

    def test_coklu_terim(self):
        cikti, _ = self.ara('ingilizce', 'sınav')
        self.assertEqual(cikti.split('\n')[0], 'ara: 2 satır · 2 dosya')

    def test_gruplama_ve_siralama(self):
        s = self.ara('ingilizce')[0].split('\n')
        basliklar = [x for x in s if x.startswith('[')]
        # önce yolunda terim geçen dosya (alanlar/ingilizce/durum.md); sonra en yeni tarih önce: defter 11-20,
        # gunler 11-05, gunler 11-01 (eşleşme sayısı sıralamayı belirlemez)
        self.assertEqual(basliklar, ['[kayıt] alanlar/ingilizce/durum.md (3)', '[defter] defter/2026-11-20.md (1)',
                                     '[kayıt] gunler/2026-11-05.md (1)', '[kayıt] gunler/2026-11-01.md (2)'])
        self.assertIn('  gunler/2026-11-01.md:2: - İngilizce dersi', s)
        self.assertIn('  alanlar/ingilizce/durum.md:2: İngilizce kitap 3.0', s)

    def test_buyuk_dosya_one_gecmez(self):
        # çok eşleşmeli ama eski ve yolunda terim olmayan dosya, yeni ve az eşleşmeli dosyanın altında kalır
        yaz(os.path.join(self.haf, 'arastirma', 'liste-2026-01-01.md'), 'ingilizce bölüm\n' * 40)
        basliklar = [x for x in self.ara('ingilizce')[0].split('\n') if x.startswith('[')]
        self.assertEqual(basliklar[-1], '[kayıt] arastirma/liste-2026-01-01.md (40)')

    def test_yol_tarihten_once(self):
        # yolunda terim geçen dosya, daha yeni tarihli öteki dosyalardan önce gelir; karşılaştırma Türkçe katlamalı ve
        # klasör adının ASCII yazımıyla da tutar (alanlar/saglik ↔ "sağlık")
        yaz(os.path.join(self.haf, 'alanlar', 'saglik', 'not-2026-01-01.md'), 'sağlık kontrolü\n')
        yaz(os.path.join(self.haf, 'alanlar', 'İŞLER', 'iş-2026-01-01.md'), 'işler yolunda\n')
        yaz(os.path.join(self.haf, 'gunler', '2026-11-10.md'), '- sağlık · ilaç\n- işler · toplantı\n')
        b = [x for x in self.ara('sağlık')[0].split('\n') if x.startswith('[')]
        self.assertEqual(b[0], '[kayıt] alanlar/saglik/not-2026-01-01.md (1)')
        b = [x for x in self.ara('işler')[0].split('\n') if x.startswith('[')]
        self.assertEqual(b[0], '[kayıt] alanlar/İŞLER/iş-2026-01-01.md (1)')

    def test_oranda_bos_satir_sayilmaz(self):
        # oran = eşleşen / dolu satır: 1/1 (yirmi boş satırla) 2/3'ten önce
        yaz(os.path.join(self.haf, 'a', 'bosluklu-2026-10-01.md'), 'kelebek\n' + '\n' * 20)
        yaz(os.path.join(self.haf, 'b', 'dolu-2026-10-01.md'), 'kelebek\nkelebek\nx\n')
        b = [x for x in self.ara('kelebek')[0].split('\n') if x.startswith('[')]
        self.assertEqual(b, ['[kayıt] a/bosluklu-2026-10-01.md (1)', '[kayıt] b/dolu-2026-10-01.md (2)'])

    def test_satir_kirpinca_ipucu(self):
        yaz(os.path.join(self.haf, 'gunler', '2026-09-01.md'), 'zebra\n' * 7)
        s = self.ara('zebra')[0].split('\n')
        self.assertEqual(s[-2:], ['    … 2 satır daha', '(tamamı için --hepsi)'])

    def test_esit_tarihte_oran(self):
        # aynı tarihte eşleşme oranı yüksek olan önce: 1/1 satır, 2/10 satırdan önce
        yaz(os.path.join(self.haf, 'a', 'seyrek-2026-10-01.md'), 'kelebek\nkelebek\n' + 'x\n' * 8)
        yaz(os.path.join(self.haf, 'b', 'yogun-2026-10-01.md'), 'kelebek\n')
        basliklar = [x for x in self.ara('kelebek')[0].split('\n') if x.startswith('[')]
        self.assertEqual(basliklar, ['[kayıt] b/yogun-2026-10-01.md (1)', '[kayıt] a/seyrek-2026-10-01.md (2)'])

    def test_sinir_ve_hepsi(self):
        # varsayılan: en çok 20 dosya, dosya başına en çok 5 satır; --hepsi sınırı kaldırır. İlk satır hep toplamı söyler.
        for g in range(1, 26):
            yaz(os.path.join(self.haf, 'gunler', f'2026-08-{g:02d}.md'), 'zebra\n')
        yaz(os.path.join(self.haf, 'gunler', '2026-09-01.md'), 'zebra\n' * 8)
        s = self.ara('zebra')[0].split('\n')
        self.assertEqual(s[0], 'ara: 33 satır · 26 dosya')
        self.assertEqual(sum(1 for x in s if x.startswith('[')), 20)
        self.assertEqual(s[1], '[kayıt] gunler/2026-09-01.md (8)')
        self.assertEqual(s[2:8], [f'  gunler/2026-09-01.md:{n}: zebra' for n in range(1, 6)] + ['    … 3 satır daha'])
        self.assertEqual(s[-1], '… 6 dosya daha (tamamı için --hepsi)')
        h = self.ara('--hepsi', 'zebra')[0].split('\n')
        self.assertEqual(sum(1 for x in h if x.startswith('[')), 26)
        self.assertEqual(sum(1 for x in h if x.startswith('  ') and not x.startswith('    …')), 33)
        self.assertFalse(any('…' in x for x in h))

    def test_defter_sonucu(self):
        cikti, _ = self.ara('test', 'sonrası')
        self.assertEqual(cikti, 'ara: 1 satır · 1 dosya\n[defter] defter/2026-11-20.md (1)\n'
                                '  defter/2026-11-20.md:1: - 09:00 · konu · ingilizce · açık · test sonrası')

    def test_projeler(self):
        self.assertNotIn('[proje]', self.ara('modülü')[0])
        cikti, _ = self.ara('--projeler', 'modülü')
        self.assertIn('[proje] ', cikti)
        self.assertIn('DURUM.md:1: İngilizce modülü bitti', cikti)
        self.assertNotIn('gizli.md', self.ara('--projeler', 'kartta')[0])  # kartın yol vermediği dosya aranmaz

    def test_hata(self):
        cikti, rc = kos('--kok', os.path.join(self.tmp, 'yok'), 'x')
        self.assertTrue(cikti.startswith('ara: HATA '), cikti)
        self.assertEqual(rc, 2)
        self.assertTrue(kos()[0].startswith('ara: HATA '))

    def test_okunamayan_dosya_isaretlenir(self):
        yaz(os.path.join(self.haf, 'bozuk.txt'), b'ingilizce \xff\xfe\n')
        self.assertIn('okunamayan 1 dosya', self.ara('ingilizce')[0].split('\n')[0])

    def test_yazmaz(self):
        once = sorted(os.path.join(k, a) for k, _, ad in os.walk(self.tmp) for a in ad)
        self.ara('--projeler', 'ingilizce')
        self.assertEqual(once, sorted(os.path.join(k, a) for k, _, ad in os.walk(self.tmp) for a in ad))


    def tek_satir(self, *a):
        """Varsayılan aramada basılan tek sonuç satırının metni (`yer:satır: ` öneki olmadan)."""
        s = [x for x in self.ara(*a)[0].split('\n') if x.startswith('  ') and not x.startswith('    …')]
        self.assertEqual(len(s), 1, s)
        return s[0].split(': ', 1)[1]

    def test_uzun_satir_eslesmenin_cevresinde_kirpilir(self):
        satir = 'baş ' + 'dolgu kelime ' * 500 + 'ZÜRAFA görüldü ' + 'başka söz ' * 500 + 'uç'
        yaz(os.path.join(self.haf, 'uzun.md'), satir + '\n')
        m = self.tek_satir('zürafa')
        self.assertLessEqual(len(m), 302)
        self.assertGreater(len(m), 250)
        self.assertTrue(m.startswith('…') and m.endswith('…'), m)
        self.assertIn(m.strip('…'), satir)  # metin değişmez, yalnız kesilir
        self.assertLess(abs(m.index('ZÜRAFA') - len(m) // 2), 40)
        self.assertEqual(self.ara('zürafa')[0].split('\n')[-1], '(tamamı için --hepsi)')
        self.assertIn(satir, self.ara('--hepsi', 'zürafa')[0])

    def test_kirpma_uclari_ve_kisa_satir(self):
        dolgu = 'dolgu kelime ' * 100
        yaz(os.path.join(self.haf, 'a.md'), 'zürafa ' + dolgu + '\n')
        m = self.tek_satir('zürafa')
        self.assertTrue(m.startswith('zürafa dolgu') and m.endswith('…'), m)
        yaz(os.path.join(self.haf, 'a.md'), dolgu + 'zürafa\n')
        m = self.tek_satir('zürafa')
        self.assertTrue(m.startswith('…') and m.endswith('kelime zürafa'), m)
        kisa = ('zürafa ' + 'x' * 300)[:300]
        yaz(os.path.join(self.haf, 'a.md'), kisa + '\n')
        self.assertEqual(self.tek_satir('zürafa'), kisa)
        self.assertNotIn('--hepsi', self.ara('zürafa')[0])

    def test_kirpma_terimleri_bir_arada_gosterir(self):
        dolgu = 'dolgu kelime ' * 100
        yaz(os.path.join(self.haf, 'a.md'), 'zürafa ' + dolgu + 'zürafa ile kunduz ' + dolgu + '\n')
        self.assertIn('zürafa ile kunduz', self.tek_satir('kunduz', 'zürafa'))

    def test_kirpmada_konum_katlama_uzunlugundan_etkilenmez(self):
        # ayrık yazılmış harfler (İ = I + U+0307, ö = o + U+0308) katlanınca kısalır; konum özgün metinde aranmalı
        for on in ('İĞÜÖ ' * 400, unicodedata.normalize('NFD', 'İğüö â ' * 400), 'İ' * 2000):
            with self.subTest(on=on[:6]):
                yaz(os.path.join(self.haf, 'a.md'), on + ' ZİRVE ' + on + '\n')
                m = self.tek_satir('zirve')
                self.assertIn('ZİRVE', m)
                self.assertLessEqual(len(m), 303)
                self.assertFalse(unicodedata.combining(m.lstrip('…')[0]))
        ayrik = unicodedata.normalize('NFD', 'ZİRVEÖ')
        yaz(os.path.join(self.haf, 'a.md'), 'x' * 400 + ayrik + 'x' * 400 + '\n')
        self.assertIn(ayrik, self.tek_satir('zirveö'))

    def test_kirpma_terim_sinirdan_uzunsa(self):
        yaz(os.path.join(self.haf, 'a.md'), 'x ' * 300 + 'z' * 350 + ' x' * 300 + '\n')
        self.assertIn('z' * 350, self.tek_satir('z' * 350))

    def test_sapkali_harf_katlanir(self):
        yaz(os.path.join(self.haf, 'a.md'), 'Kâğıt hesabı\nmillî takım\nsükûn\nkağıt helva\n')
        for a, b in (('kağıt', 'kâğıt'), ('milli', 'MİLLÎ'), ('sükun', 'sükûn')):
            with self.subTest(a=a):
                self.assertEqual(self.ara(a), self.ara(b))
                self.assertEqual(self.ara(a)[1], 0)
        self.assertEqual(self.ara('kağıt')[0].split('\n')[0], 'ara: 2 satır · 1 dosya')

    def test_ham_sona_gider_ama_atlanmaz(self):
        yaz(os.path.join(self.haf, 'arastirma', 'ham', 'kunduz-2026-12-01.txt'), 'kunduz\n')
        yaz(os.path.join(self.haf, 'arastirma', 'hamur-2026-01-01.md'), 'kunduz\n' + 'x\n' * 5)
        b = [x for x in self.ara('kunduz')[0].split('\n') if x.startswith('[')]
        self.assertEqual(b, ['[kayıt] arastirma/hamur-2026-01-01.md (1)',
                             '[kayıt] arastirma/ham/kunduz-2026-12-01.txt (1)'])

    def test_olasi_yalniz_ayni_satirda_yoksa(self):
        yaz(os.path.join(self.haf, 'a.md'), 'kunduz barajı\n\nırmakta görüldü\n')
        yaz(os.path.join(self.haf, 'b.md'), 'kunduzlar\n')
        cikti, rc = self.ara('kunduzun', 'ırmak')
        s = cikti.split('\n')
        self.assertEqual(rc, 1)
        self.assertEqual(s[0], 'ara: sonuç yok')
        self.assertEqual(s[1], YENIDEN)
        self.assertTrue(s[2].startswith('olası ('), s[2])
        self.assertEqual([x for x in s if x.startswith('[')],
                         ['[olası · kayıt] a.md (2/2 kelime)', '[olası · kayıt] b.md (1/2 kelime)'])
        self.assertIn('  a.md:1: kunduz barajı', s)
        cikti, rc = self.ara('kunduz', 'barajı')
        self.assertEqual(rc, 0)
        self.assertNotIn('olası', cikti)

    def test_olasi_en_cok_bes_dosya_ve_kirpma(self):
        for i in range(8):
            yaz(os.path.join(self.haf, f'k{i}.md'), 'dolgu ' * 200 + 'KUNDUZLAR ' + 'dolgu ' * 200 + '\n')
        s = self.ara('kunduzun', 'mevcutdegil')[0].split('\n')
        self.assertEqual(sum(x.startswith('[olası') for x in s), 5)
        satir = [x for x in s if x.startswith('  ')]
        self.assertTrue(all('KUNDUZLAR' in x and len(x) < 330 for x in satir), satir)

    def test_olasi_ham_sonda_ve_yoldan_bulunur(self):
        yaz(os.path.join(self.haf, 'ham', 'x.txt'), 'kunduzlar\nırmakta\n')
        yaz(os.path.join(self.haf, 'alanlar', 'kunduz', 'bos.md'), 'başka söz\n')
        s = self.ara('kunduzun', 'ırmaklar')[0].split('\n')
        self.assertEqual([x for x in s if x.startswith('[')],
                         ['[olası · kayıt] alanlar/kunduz/bos.md (1/2 kelime)', '[olası · kayıt] ham/x.txt (2/2 kelime)'])

    def test_olasi_yalniz_soru_kelimesiyle_cikmaz(self):
        yaz(os.path.join(self.haf, 'a.md'), 'nasıl\nneden\n')
        self.assertEqual(self.ara('nasıl', 'neden'), (BOS, 1))

    def test_olasi_baslik_tutarsa_altindaki_satirlar_verilir(self):
        yaz(os.path.join(self.haf, 'a.md'), '# Kunduz\n\n- barajı yıkıldı\n- yenisi yapılıyor\n- üçüncü\n')
        s = self.ara('kunduz', 'ırmakta')[0].split('\n')
        self.assertEqual([x for x in s if x.startswith('  ')],
                         ['  a.md:1: # Kunduz', '  a.md:3: - barajı yıkıldı', '  a.md:4: - yenisi yapılıyor'])
        yaz(os.path.join(self.haf, 'a.md'), '# Kunduz\n## Alt\n- alt bölüm\n')
        s = self.ara('kunduz', 'ırmakta')[0].split('\n')
        self.assertEqual([x for x in s if x.startswith('  ')], ['  a.md:1: # Kunduz'])

    def ekli(self, metin, *terimler):
        yaz(os.path.join(self.haf, 'a.md'), metin + '\n')
        cikti, rc = self.ara(*terimler)
        return rc == 0 and 'a.md:1:' in cikti

    def test_bosluklu_proje_yolu(self):
        klasor = os.path.join(self.tmp, 'Benim Projem')
        yaz(os.path.join(klasor, 'DURUM.md'), 'kunduz burada\n')
        yaz(os.path.join(self.haf, 'projeler', 'bosluklu.md'), f'- Yol: `{klasor}`\n- Durum dosyası: `{klasor}/DURUM.md`\n')
        cikti, rc = self.ara('--projeler', 'kunduz')
        self.assertEqual(rc, 0, cikti)

    def test_ekli_hal_bulunur(self):
        for metin, terim in (('doktor kaydı alındı', 'kayıt'), ('randevu kayıtları', 'kaydım'), ('perdenin rengi', 'renk'),
                             ('yeni kitap', 'kitabım'), ('şehirde', 'şehri'), ('ders saati', 'dersimin'), ('ağız sağlığı', 'ağzı'),
                             ('aklı karışık', 'akıl'), ('harcadım', 'harcama'), ('taşınıyoruz', 'taşındık'), ('kiralamış', 'kiraladım'),
                             ('ağacın dalı', 'ağaçlar'), ('İznini aldı', 'izinli'), ('nikâhı kıyıldı', 'nikahlar')):
            self.assertTrue(self.ekli(metin, terim), (metin, terim))

    def test_ilgisiz_kelime_ekli_hal_sayilmaz(self):
        for metin, terim in (('Häbaläinen köyü', 'ballık'), ('balina resmi', 'ballık'), ('projeye girdi, git deposu', 'gitar'),
                             ('balkon', 'balık'), ('tur programı, her tür', 'turşu'), ('kas kütlesi', 'kasa'), ('may ayı', 'maymun'), ('sınır', 'sınav'), ('gün 2026-12-27', '2026-12-28')):
            self.assertFalse(self.ekli(metin, terim), (metin, terim))

    def test_ekli_hal_ayri_baslikta_ve_aynen_gecenden_sonra(self):
        yaz(os.path.join(self.haf, 'a.md'), 'kunduz kaydı\n')
        yaz(os.path.join(self.haf, 'b.md'), 'kunduz kayıt\nkunduz kaydı\n')
        s = self.ara('kunduz', 'kayıt')[0].split('\n')
        self.assertEqual(s[0], 'ara: 1 satır · 1 dosya · ayrıca ekli hâliyle 1 satır · 1 dosya')
        self.assertEqual(s[1:3], ['[kayıt] b.md (1)', '  b.md:1: kunduz kayıt'])
        self.assertTrue(s[3].startswith('ekli hâliyle ('))
        self.assertEqual(s[4:], ['[kayıt] a.md (1)', '  a.md:1: kunduz kaydı'])
        s = self.ara('kunduzun', 'kaydını')[0].split('\n')
        self.assertEqual(s[:2], ['ara: aynen geçen yok · ekli hâliyle 3 satır · 2 dosya', YENIDEN])

    def test_kisa_terim_ekli_halde_aynen_aranir(self):
        yaz(os.path.join(self.haf, 'a.md'), 'D sınıfları 7 gün\n')
        for terimler in (('B1', 'sınıfı'), ('C', 'sınıfı'), ('sınıfı', '4:15')):
            cikti, rc = self.ara(*terimler)
            self.assertEqual((rc, cikti.split('\n')[0]), (1, 'ara: sonuç yok'), terimler)
        self.assertEqual(self.ara('d', 'sınıfı')[1], 0)

    def test_uc_harfli_kok_yalniz_olasida(self):
        yaz(os.path.join(self.haf, 'a.md'), 'diş hekimi\n')
        cikti, rc = self.ara('dişçi')
        self.assertEqual(rc, 1)
        self.assertIn('[olası · kayıt] a.md (1/1 kelime)', cikti)

    def test_cok_uzun_satir_ve_kelime_takilmaz(self):
        yaz(os.path.join(self.haf, 'a.md'), '202111' * 50000 + '\n')
        yaz(os.path.join(self.haf, 'b.md'), 'kunduzları ' * 60000 + '\n')
        basla = time.monotonic()
        for terim in ('2026', 'kunduzun', 'kunduzları'):
            self.ara(terim)
        self.assertLess(time.monotonic() - basla, 15)

    def test_ekli_halde_kelimeler_ayni_satirda_olmali(self):
        yaz(os.path.join(self.haf, 'a.md'), 'kunduzlar\nkaydı\n')
        cikti, rc = self.ara('kunduzun', 'kayıt')
        self.assertEqual(rc, 1)
        self.assertIn('[olası · kayıt] a.md (2/2 kelime)', cikti)

    def test_ekli_hal_sinirlari_ve_hepsi(self):
        for i in range(14):
            yaz(os.path.join(self.haf, f'k{i:02}.md'), 'kunduzun kaydı\n' * 5)
        s = self.ara('kunduzlar')[0].split('\n')
        self.assertEqual((sum(x.startswith('[') for x in s), sum(x.startswith('  k') for x in s)), (10, 30))
        self.assertEqual(s[-1], '… 4 dosya daha (tamamı için --hepsi)')
        yaz(os.path.join(self.haf, 'tam.md'), 'kunduzlar\n')
        s = self.ara('kunduzlar')[0].split('\n')
        self.assertEqual((sum(x.startswith('[') for x in s), sum(x.startswith('  k') for x in s)), (6, 10))
        s = self.ara('--hepsi', 'kunduzlar')[0].split('\n')
        self.assertEqual((sum(x.startswith('[') for x in s), sum(x.startswith('  k') for x in s)), (15, 70))

    def test_ekli_halde_uzun_satir_eslesmenin_cevresinde_kirpilir(self):
        yaz(os.path.join(self.haf, 'a.md'), 'dolgu ' * 200 + 'KUNDUZUN KAYDI ' + 'dolgu ' * 200 + '\n')
        s = self.ara('kunduzlar', 'kayıt')[0].split('\n')
        satir = next(x for x in s if x.startswith('  a.md'))
        self.assertIn('KUNDUZUN KAYDI', satir)
        self.assertLess(len(satir), 330)

    def test_tarih_butun_aranir(self):
        yaz(os.path.join(self.haf, 'a.md'), 'kunduz\n2026-12-27\n')
        yaz(os.path.join(self.haf, 'b.md'), 'ırmak 2026-12-28 2025-12-27\n')
        s = self.ara('2026-12-27', 'ırmak', 'kunduz')[0].split('\n')
        self.assertEqual([x for x in s if x.startswith('[')], ['[olası · kayıt] a.md (2/3 kelime)', '[olası · kayıt] b.md (1/3 kelime)'])


class OrnekKayit(unittest.TestCase):
    def test_kacan_yok(self):
        """araclar/ara italyanca'nın kayıtlarda bulduğu satır = kelimenin her yazımını (italyanca, İtalyanca, İTALYANCA, …)
        içeren satır sayısı. Karşılaştırma bağımsız bir düzenli ifadeyle; ikili dosyalar ikisinde de atlanır."""
        yazimlar = re.compile('[iİ][tT][aA][lL][yY][aA][nN][cC][aA]')
        beklenen = 0
        for k, dizinler, adlar in os.walk(ORNEK):
            dizinler[:] = [d for d in dizinler if d != '.git' and not (k == ORNEK and d == 'araclar')]
            for a in adlar:
                with open(os.path.join(k, a), 'rb') as f:
                    ham = f.read()
                if b'\0' in ham:
                    continue
                try:
                    metin = ham.decode('utf-8')
                except UnicodeDecodeError:
                    continue
                beklenen += sum(1 for s in metin.split('\n') if yazimlar.search(unicodedata.normalize('NFC', s)))
        cikti, rc = kos('--hepsi', '--kok', ORNEK, '--defter', os.path.join(BURASI, 'olmayan-defter'), 'italyanca')
        self.assertEqual(rc, 0)
        bulunan = sum(1 for s in cikti.split('\n')[1:] if s.startswith('  '))
        self.assertEqual(cikti.split('\n')[0].split()[1], str(bulunan))
        self.assertGreater(beklenen, 10)
        self.assertEqual(bulunan, beklenen)


if __name__ == '__main__':
    unittest.main()
