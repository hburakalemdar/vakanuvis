"""araclar/acik testleri. Veri uydurmadır: veri/gunler geçici bir klasöre kopyalanır, veri/ek/*.md satırları aynı adlı
gün dosyasının sonuna eklenir (dosya yoksa açılır).

Koşmak: python3 -m unittest discover araclar/test/acik
"""
import datetime
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(os.path.dirname(BURASI))
ACIK = os.path.join(KOK, 'acik')
VERI = os.path.join(BURASI, 'veri')
YOK = os.path.join(VERI, 'olmayan-sifir-noktasi')
BOS_DEFTER = os.path.join(VERI, 'olmayan-defter')

sys.path.insert(0, KOK)
from _turkce import katla  # noqa: E402


def kos(*argv):
    r = subprocess.run([sys.executable, ACIK, *argv], capture_output=True, text=True)
    return r.stdout.rstrip('\n'), r.returncode


def beklenen(ad):
    with open(os.path.join(BURASI, ad), encoding='utf-8') as f:
        return '\n'.join(s.rstrip('\n') for s in f if not s.startswith('#'))


class Birlesik(unittest.TestCase):
    """veri/gunler ve veri/ek birlikte."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='acik-test-')
        hedef = os.path.join(cls.tmp, 'gunler')
        shutil.copytree(os.path.join(VERI, 'gunler'), hedef)
        for ad in sorted(os.listdir(os.path.join(VERI, 'ek'))):
            with open(os.path.join(VERI, 'ek', ad), encoding='utf-8') as k, \
                    open(os.path.join(hedef, ad), 'a', encoding='utf-8') as h:
                h.write(k.read())
        cls.kayitlar = cls.tmp

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_beklenen(self):
        cikti, rc = kos('--bugun', '2026-11-22', '--kok', self.kayitlar, '--sifir-noktasi', YOK,
                        '--defter', os.path.join(VERI, 'defter'))
        self.assertEqual(rc, 0)
        self.assertEqual(cikti, beklenen('beklenen.txt'))

    def test_beklenen_sifir_noktasi(self):
        cikti, rc = kos('--bugun', '2026-11-22', '--kok', self.kayitlar,
                        '--sifir-noktasi', os.path.join(VERI, 'sifir-noktasi'), '--defter', os.path.join(VERI, 'defter'))
        self.assertEqual(rc, 0)
        self.assertEqual(cikti, beklenen('beklenen-sifir.txt'))

    def test_sifir_noktasindan_onceki_plan_yok(self):
        sifir = datetime.date(2026, 10, 3)
        cikti, _ = kos('--bugun', '2026-11-22', '--kok', self.kayitlar,
                       '--sifir-noktasi', os.path.join(VERI, 'sifir-noktasi'), '--defter', os.path.join(VERI, 'defter'))
        for s in cikti.split('\n')[1:]:
            if s.startswith(('PLAN', 'ILGILI')) or ' · kapanış · ' not in s:
                alan = s.split(' · ')[1]
                if alan[:4].isdigit():
                    self.assertGreaterEqual(datetime.date.fromisoformat(alan), sifir, s)
                else:  # tarihsiz: yazıldığı gün
                    gun = s.split()[1].split('/')[1][:10]
                    self.assertGreaterEqual(datetime.date.fromisoformat(gun), sifir, s)

    def test_ilgili_degil_olmadan_ilk_aday(self):
        # defter yokken 2026-10-02.md:4 için ilk aday 2026-10-04.md:1; defterdeki ilgili-değil onu atlatıp :2'ye geçirir.
        # 10-04:1'i 09-28:14 de gösterdiği için 10-02:4 o kalemin altında `+` satırı olur.
        s = kos('--bugun', '2026-11-22', '--kok', self.kayitlar, '--sifir-noktasi', YOK, '--defter', BOS_DEFTER)[0].split('\n')
        i = [n for n, x in enumerate(s) if 'gunler/2026-10-02.md:4 ' in x][0]
        self.assertTrue(s[i].startswith('       + gunler/2026-10-02.md:4 '), s[i])
        bas = [x for x in s[:i] if not x.startswith(' ')][-1]
        self.assertTrue(bas.startswith('ILGILI gunler/2026-09-28.md:14 '), bas)
        self.assertIn('⇢ gunler/2026-10-04.md:1 ', bas)

    def test_tarih_adli_olmayan_defter_dosyasi_okunmaz(self):
        # BICIM.md'deki örnek ilgili-değil satırı gerçek ret sayılmaz; yalnız YYYY-MM-DD.md okunur
        defter = tempfile.mkdtemp(prefix='acik-defter-')
        try:
            with open(os.path.join(defter, 'BICIM.md'), 'w', encoding='utf-8') as f:
                f.write('- 09:03 · ilgili-değil · gunler/2026-10-02.md:4 · gunler/2026-10-04.md:1\n')
            argv = ('--bugun', '2026-11-22', '--kok', self.kayitlar, '--sifir-noktasi', YOK)
            self.assertEqual(kos(*argv, '--defter', defter), kos(*argv, '--defter', BOS_DEFTER))
            os.rename(os.path.join(defter, 'BICIM.md'), os.path.join(defter, '2026-11-20.md'))
            self.assertNotEqual(kos(*argv, '--defter', defter), kos(*argv, '--defter', BOS_DEFTER))
        finally:
            shutil.rmtree(defter)

    def test_bilinen_sinir_yazim_farki(self):
        # Bilinen sınır: plan konusu `yazilim`, sonucu `yazılım` diye ve 17 gün sonra yazılmış;
        # ILGILI kuralı ikisini de yakalamaz, kalem PLAN kalır.
        cikti, _ = kos('--bugun', '2026-11-22', '--kok', self.kayitlar, '--sifir-noktasi', YOK,
                       '--defter', os.path.join(VERI, 'defter'))
        satir = [s for s in cikti.split('\n') if 'gunler/2026-11-02.md:1 ' in s][0]
        self.assertTrue(satir.startswith('PLAN   '), satir)

    def test_konu_bos_plan(self):
        # Konusu boş planda ILGILI aranmaz (boş konu hiçbir satırla eşleşmez), kalem PLAN ve konu alanında konu yerine
        # (`konusuz`) yazar. Kapanışı `plan <tarih> konusuz` ile yazılır.
        cikti, _ = kos('--bugun', '2026-11-22', '--kok', self.kayitlar, '--sifir-noktasi', YOK,
                       '--defter', os.path.join(VERI, 'defter'))
        satir = [s for s in cikti.split('\n') if 'gunler/2026-11-16.md:2 ' in s][0]
        self.assertEqual(satir, 'PLAN   gunler/2026-11-16.md:2 · 2026-11-21 · 1 gün · konusuz · "Deniz arayacak"')

    def test_konusuz_kapanis(self):
        # konusu çıkarılamayan plan `plan <tarih> konusuz` ile kapanır (veri/ek 2026-11-05:4 ve 11-08:12)
        cikti, _ = kos('--bugun', '2026-11-22', '--kok', self.kayitlar, '--sifir-noktasi', YOK,
                       '--defter', os.path.join(VERI, 'defter'))
        self.assertNotIn('gunler/2026-11-05.md:4 ', cikti)


class YalnizGunler(unittest.TestCase):
    """Yalnız veri/gunler, ek satırlar yok."""

    def test_yalniz_gunler(self):
        cikti, rc = kos('--bugun', '2026-11-22', '--kok', VERI, '--sifir-noktasi', YOK, '--defter', BOS_DEFTER)
        self.assertEqual(rc, 0)
        s = cikti.split('\n')
        self.assertEqual(s[0], 'acik: 8 kalem')
        yer = {x.split()[1]: x for x in s[1:]}
        self.assertTrue(yer['gunler/2026-11-13.md:5'].startswith('PLAN   gunler/2026-11-13.md:5 · 2026-11-16 · 6 gün · '))
        self.assertTrue(yer['gunler/2026-09-30.md:9'].startswith('BICIM  gunler/2026-09-30.md:9 · tarihsiz · site · "'))
        self.assertTrue(yer['gunler/2026-10-01.md:4'].startswith('BICIM  gunler/2026-10-01.md:4 · tarihsiz · dukkan · "'))
        # 10-04:1 üç spor planını tek kalemde toplar; 10-15:8 iki İngilizce planını
        self.assertIn('⇢ gunler/2026-10-04.md:1 ', yer['gunler/2026-09-28.md:14'])
        self.assertTrue(yer['gunler/2026-10-02.md:4'].startswith('       + '))
        self.assertTrue(yer['gunler/2026-10-02.md:25'].startswith('       + '))
        self.assertTrue(yer['gunler/2026-10-07.md:3'].startswith('       + '))
        self.assertIn(' · ingilizce ', yer['gunler/2026-09-28.md:13'])
        self.assertEqual(sum(1 for x in s[1:] if x.startswith('PLAN')), 2)
        self.assertEqual(sum(1 for x in s[1:] if x.startswith('ILGILI')), 4)
        self.assertEqual(sum(1 for x in s[1:] if x.startswith('       + ')), 3)
        self.assertEqual(sum(1 for x in s[1:] if x.startswith('BICIM')), 2)


class Sentetik(unittest.TestCase):
    """Küçük, elle kurulan durumlar."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='acik-sentetik-')
        os.mkdir(os.path.join(self.tmp, 'gunler'))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def yaz(self, gun, *satirlar):
        with open(os.path.join(self.tmp, 'gunler', gun + '.md'), 'a', encoding='utf-8') as f:
            f.write(''.join(s + '\n' for s in satirlar))

    def kos(self, *ek):
        return kos('--bugun', '2026-11-22', '--kok', self.tmp, '--sifir-noktasi', YOK, '--defter', BOS_DEFTER, *ek)

    def test_kelime_siniri(self):
        self.yaz('2026-11-01', '- bütçe · hesaplandı', '- bütçe · planlama yapıldı', '- spor · planı değişti',
                 'okul · sınav planı yazıldı → x')
        self.assertEqual(self.kos()[0], 'acik: 0 kalem')

    def test_cok_tarihli_en_son_tarih(self):
        self.yaz('2026-11-01', '- plan 2026-11-02/03, 2026-11-05 · spor · koşu')
        self.assertEqual(self.kos()[0].split('\n')[1],
                         'PLAN   gunler/2026-11-01.md:1 · 2026-11-05 · 17 gün · spor · "koşu"')

    def test_kisa_gun_geri_gidemez(self):
        # kısa gün önceki tarihten büyük olmalı: `2026-11-30/02` ay değişimini bilmez, okunamadı (BICIM) olur;
        # tam tarihli aralığın sonu da başından büyük olmalı
        self.yaz('2026-11-01', '- plan 2026-11-30/02 · spor · koşu', '- plan 2026-11-05/05 · okul · x',
                 '- plan 2026-11-12/2026-11-10 · tatil · y', '- plan 2026-11-02, 01 · ev · z')
        s = self.kos()[0].split('\n')
        self.assertEqual(s[0], 'acik: 4 kalem')
        self.assertTrue(all(x.startswith('BICIM  gunler/2026-11-01.md:') and ' · tarih okunamadı · ' in x
                            for x in s[1:]), s)

    def test_gun_kumesi_ve_aralik(self):
        a = self.acik_modul()
        g = datetime.date.fromisoformat
        self.assertEqual(a.plan_gunleri('2026-09-29/30, 2026-10-03'),
                         [(g('2026-09-29'), g('2026-09-29')), (g('2026-09-30'), g('2026-09-30')),
                          (g('2026-10-03'), g('2026-10-03'))])
        self.assertEqual(a.plan_gunleri('2026-12-28/2027-01-05'), [(g('2026-12-28'), g('2027-01-05'))])
        self.assertEqual(a.plan_gunleri('2026-12-28/2027-01-05, 07'),
                         [(g('2026-12-28'), g('2027-01-05')), (g('2027-01-07'), g('2027-01-07'))])
        for ham in ('2026-11-30/02', '2026-11-05/05', '2026-11-12/2026-11-10', '2026-11-31'):
            self.assertIsNone(a.plan_gunleri(ham), ham)
        # en geç tarih sözleşmesi aynı: tarihi geçmiş plan en geç tarihe göre (PLAN)
        self.assertEqual(a.plan_coz('- plan 2026-12-28/2027-01-05 · okul · final')[:2],
                         (g('2027-01-05'), '2027-01-05'))

    def acik_modul(self):
        import importlib.machinery
        import importlib.util
        y = importlib.machinery.SourceFileLoader('_acik_test', ACIK)
        m = importlib.util.module_from_spec(importlib.util.spec_from_loader('_acik_test', y))
        y.exec_module(m)
        return m

    def test_turkce_konu_ve_aday(self):
        self.yaz('2026-11-01', '- plan 2026-11-02 · İngilizce sınavı', '- plan 2026-11-02 · IŞIK · lamba alınacak')
        self.yaz('2026-11-03', '- ingilizce · sınav yapıldı', '- ışık: lamba alındı')
        s = self.kos()[0].split('\n')
        self.assertIn('· ingilizce  ⇢ gunler/2026-11-03.md:1 "sınav yapıldı"', s[1])
        self.assertIn('· ışık  ⇢ gunler/2026-11-03.md:2 "lamba alındı"', s[2])

    def test_aday_penceresi(self):
        # aday dosya tarihi plan tarihinden önce olamaz, en çok 14 gün sonra olabilir
        self.yaz('2026-11-01', '- plan 2026-11-03 · spor · koşu', '- spor · erken satır')
        self.yaz('2026-11-02', '- spor · tarihten önce')
        self.yaz('2026-11-18', '- spor · 15 gün sonra')
        self.assertTrue(self.kos()[0].split('\n')[1].startswith('PLAN'))
        self.yaz('2026-11-17', '- spor · 14 gün sonra')
        self.assertIn('⇢ gunler/2026-11-17.md:1 ', self.kos()[0].split('\n')[1])

    def test_bugun_ve_gelecek_listelenmez(self):
        self.yaz('2026-11-01', '- plan 2026-11-22 · spor · bugün', '- plan 2026-12-01 · spor · gelecek')
        self.assertEqual(self.kos()[0], 'acik: 0 kalem')

    def test_tarihsiz_kapanis_yanlis_tur(self):
        self.yaz('2026-11-01', '- plan (bir ara) · okul · x')
        self.yaz('2026-11-02', '- sonuç · gunler/2026-11-01.md:1 · plan tarihsiz okul · oldu')
        s = self.kos()[0].split('\n')
        self.assertEqual(s[0], 'acik: 2 kalem')
        self.assertIn('tarihsiz plan sonuç ile değil kapandı ile kapanır', s[2])

    def test_yeniden_yazildi_ve_sifir_noktasi_kapanisi(self):
        self.yaz('2026-11-01', '- plan (bir ara) · okul · x', '- plan 2026-11-02 · spor · y')
        self.yaz('2026-11-03', '- plan 2026-11-10 · okul · x yeni hâli',
                 '- kapandı · gunler/2026-11-01.md:1 · plan tarihsiz okul · yeniden yazıldı → gunler/2026-11-03.md:1',
                 '- kapandı · gunler/2026-11-01.md:2 · plan 2026-11-02 spor · sıfır noktası')
        s = self.kos()[0].split('\n')
        self.assertEqual(s[0], 'acik: 1 kalem')
        self.assertTrue(s[1].startswith('PLAN   gunler/2026-11-03.md:1 · 2026-11-10 · 12 gün · okul'))

    def test_ertelendi_hedefi_plan_degil(self):
        self.yaz('2026-11-01', '- plan 2026-11-02 · spor · y', '- spor · not')
        self.yaz('2026-11-03', '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-02 spor · ertelendi → gunler/2026-11-01.md:2')
        s = self.kos()[0].split('\n')
        self.assertIn('→ gunler/2026-11-01.md:2 plan satırı değil', s[-1])

    def test_ayni_aday_tek_kalem(self):
        # İki plan aynı ilgili kaydı gösterirse tek kalem olur: en eski plan başta, ötekiler `+` satırıyla altında
        self.yaz('2026-11-01', '- plan 2026-11-02 · spor · koşu', '- plan 2026-11-03 · spor · koşu ertelendi',
                 '- plan 2026-11-04 · okul · ödev')
        self.yaz('2026-11-04', '- spor · koşuldu', '- okul · ödev verildi')
        s = self.kos()[0].split('\n')
        self.assertEqual(s, ['acik: 2 kalem',
                             'ILGILI gunler/2026-11-01.md:1 · 2026-11-02 · 20 gün · spor  ⇢ gunler/2026-11-04.md:1 "koşuldu"',
                             '       + gunler/2026-11-01.md:2 · 2026-11-03 · 19 gün · aynı kayıt',
                             'ILGILI gunler/2026-11-01.md:3 · 2026-11-04 · 18 gün · okul  ⇢ gunler/2026-11-04.md:2 "ödev verildi"'])

    def test_konusuz_gecersiz(self):
        # `konusuz` yalnız konusu boş planı kapatır; konulu plana yazılırsa kapanış da plan da BICIM
        self.yaz('2026-11-01', '- plan 2026-11-02: Deniz arayacak', '- plan 2026-11-02 · spor · koşu')
        self.yaz('2026-11-03', '- kapandı · gunler/2026-11-01.md:1 · plan 2026-11-02 konusuz · boş ver (kullanıcı)',
                 '- sonuç · gunler/2026-11-01.md:2 · plan 2026-11-02 konusuz · oldu')
        s = self.kos()[0].split('\n')
        self.assertEqual(s[0], 'acik: 2 kalem')
        self.assertTrue(s[1].startswith('BICIM  gunler/2026-11-01.md:2 · 2026-11-02 · spor · kapanışı geçersiz'), s[1])
        self.assertIn('konu tutmuyor (konusuz ≠ spor)', s[2])

    def test_ozel_karakterli_konu_kapanir(self):
        # plan_coz'un ilk kelimeden çıkardığı konu `'`, `:` ya da `/` içerebilir; aynen yazılan kapanış planı kapatır
        for konu in ("deniz'in", 'a:b', 'a/b', "Deniz'İN"):
            with self.subTest(konu=konu):
                self.tmp2 = tempfile.mkdtemp(prefix='acik-sentetik-')
                try:
                    os.mkdir(os.path.join(self.tmp2, 'gunler'))
                    with open(os.path.join(self.tmp2, 'gunler', '2026-11-01.md'), 'w', encoding='utf-8') as f:
                        f.write(f'- plan 2026-11-02 · {konu} kitabı\n')
                        f.write(f'- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-02 {konu} · oldu\n')
                    cikti, _ = kos('--bugun', '2026-11-22', '--kok', self.tmp2, '--sifir-noktasi', YOK,
                                   '--defter', BOS_DEFTER)
                    self.assertEqual(cikti, 'acik: 0 kalem')
                finally:
                    shutil.rmtree(self.tmp2)

    def test_yanlis_sonra_dogru_kapanis(self):
        self.yaz('2026-11-01', '- plan 2026-11-02 · spor · koşu')
        self.yaz('2026-11-03', '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-09 spor · oldu',
                 '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-02 yuzme · oldu',
                 '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-02 spor · oldu')
        self.assertEqual(self.kos()[0], 'acik: 0 kalem')

    def test_dogru_sonra_yanlis_kapanis(self):
        self.yaz('2026-11-01', '- plan 2026-11-02 · spor · koşu')
        self.yaz('2026-11-03', '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-02 spor · oldu',
                 '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-09 spor · oldu')
        self.assertEqual(self.kos()[0], 'acik: 0 kalem')

    def test_yalniz_yanlis_kapanis_eski_davranis(self):
        self.yaz('2026-11-01', '- plan 2026-11-02 · spor · koşu')
        self.yaz('2026-11-03', '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-09 spor · oldu')
        s = self.kos()[0].split('\n')
        self.assertEqual(s[0], 'acik: 2 kalem')
        self.assertIn('kapanışı geçersiz ⇢ gunler/2026-11-03.md:1', s[1])
        self.assertIn('tarih tutmuyor', s[2])

    def test_gecerli_kapanisla_ilgisiz_bicim_kalir(self):
        # yalnız tarih/konu tutmayan kapanış düşer; değeri tanınmayan kapanış ayrı BICIM kalır
        self.yaz('2026-11-01', '- plan 2026-11-02 · spor · koşu')
        self.yaz('2026-11-03', '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-02 spor · belki',
                 '- sonuç · gunler/2026-11-01.md:1 · plan 2026-11-02 spor · oldu')
        s = self.kos()[0].split('\n')
        self.assertEqual(s[0], 'acik: 1 kalem')
        self.assertIn('sonuç değeri tanınmadı', s[1])

    def test_konusuz_tarihsiz_ve_buyuk_harf(self):
        self.yaz('2026-11-01', '- plan (bir ara)', '- plan 2026-11-02: biri aranacak')
        self.yaz('2026-11-03', '- kapandı · gunler/2026-11-01.md:1 · plan tarihsiz konusuz · boş ver (kullanıcı)',
                 '- kapandı · gunler/2026-11-01.md:2 · plan 2026-11-02 KONUSUZ · boş ver (kullanıcı)')
        self.assertEqual(self.kos()[0], 'acik: 0 kalem')

    def test_kirpma_gruplu_kalem(self):
        # gruplu kalemin `+` satırları da 4.000 karakter sınırına sayılır
        planlar = []
        for i in range(40):
            planlar += [f'- plan 2026-10-02 · konu{i} · {"x" * 60}', f'- plan 2026-10-03 · konu{i} · {"y" * 60}']
        self.yaz('2026-10-01', *planlar)
        self.yaz('2026-10-05', *[f'- konu{i} · {"z" * 70}' for i in range(40)])
        cikti = self.kos()[0]
        s = cikti.split('\n')
        self.assertLessEqual(len(cikti), 4000)
        self.assertEqual(s[0], 'acik: 40 kalem')
        self.assertRegex(s[-1], r'^… \d+ kalem daha$')
        self.assertTrue(s[-2].startswith('       + '))  # grup bölünmez

    def test_kirpma_4000(self):
        self.yaz('2026-10-01', *[f'- plan 2026-10-{g:02d} · spor · {"x" * 100}' for g in range(2, 31)] * 3)
        cikti = self.kos()[0]
        s = cikti.split('\n')
        self.assertLessEqual(len(cikti), 4000)
        self.assertEqual(s[0], 'acik: 87 kalem')
        self.assertRegex(s[-1], r'^… \d+ kalem daha$')
        gosterilen = len(s) - 2
        self.assertEqual(int(s[-1].split()[1]), 87 - gosterilen)
        self.assertIn('2026-10-02', s[1])  # en eski önce

    def test_hata_satiri(self):
        cikti, rc = kos('--bugun', '2026-11-22', '--kok', os.path.join(self.tmp, 'yok'), '--sifir-noktasi', YOK)
        self.assertTrue(cikti.startswith('acik: HATA '), cikti)
        self.assertNotEqual(rc, 0)
        cikti, _ = kos('--bugun', '22-11-2026', '--kok', self.tmp)
        self.assertTrue(cikti.startswith('acik: HATA '), cikti)
        bozuk = os.path.join(self.tmp, 'sifir')
        with open(bozuk, 'w') as f:
            f.write('dün\n')
        cikti, _ = kos('--bugun', '2026-11-22', '--kok', self.tmp, '--sifir-noktasi', bozuk)
        self.assertTrue(cikti.startswith('acik: HATA '), cikti)

    def test_cokme_de_ilk_satir(self):
        with open(os.path.join(self.tmp, 'gunler', '2026-11-01.md'), 'wb') as f:
            f.write(b'- plan 2026-11-02 \xff\xfe bozuk\n')
        cikti, rc = self.kos()
        self.assertTrue(cikti.startswith('acik: HATA '), cikti)

    def test_yazmaz(self):
        self.yaz('2026-11-01', '- plan 2026-11-02 · spor · y')
        once = {k: os.path.getmtime(os.path.join(k)) for k in [os.path.join(self.tmp, 'gunler', '2026-11-01.md')]}
        with open(os.path.join(self.tmp, 'gunler', '2026-11-01.md'), 'rb') as f:
            icerik = f.read()
        self.kos()
        self.assertEqual(sorted(os.listdir(self.tmp)), ['gunler'])
        self.assertEqual(sorted(os.listdir(os.path.join(self.tmp, 'gunler'))), ['2026-11-01.md'])
        with open(os.path.join(self.tmp, 'gunler', '2026-11-01.md'), 'rb') as f:
            self.assertEqual(f.read(), icerik)
        self.assertEqual(once, {k: os.path.getmtime(k) for k in once})


class Katlama(unittest.TestCase):
    def test_katla(self):
        self.assertEqual(katla('İngilizce'), 'ingilizce')
        self.assertEqual(katla('İNGİLİZCE'), 'ingilizce')
        self.assertEqual(katla('IŞIK'), 'ışık')
        self.assertNotEqual(katla('INGILIZCE'), 'ingilizce')  # ASCII I Türkçede ı'dır
        self.assertEqual(katla('İstanbul'), 'istanbul')  # ayrık yazılmış İ
        self.assertNotEqual('İ'.lower(), 'i')  # Python lower() İ'yi bozar; bu yüzden katla


if __name__ == '__main__':
    unittest.main()
