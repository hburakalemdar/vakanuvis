"""araclar/koruma testleri. Örnek kaydın geçici klonunda koşar.

Koşmak: python3 -m unittest discover araclar/test/koruma
"""
import importlib.machinery
import importlib.util
import os
import shutil
import subprocess
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import BUGUN, KORUMA, KayitKlonu, git, oku, yaz  # noqa: E402

RET = 'içinde silinen/araya eklenen satır var. --no-verify kullanma, kullanıcıya bildir.'
G1, G2, G3 = 'gunler/2031-01-01.md', 'gunler/2031-01-02.md', 'gunler/2031-01-03.md'
BUGUN_DOSYA = f'gunler/{BUGUN}.md'

def kanca_yaz(govde, ad):
    """`kur`un verilen gövde yolu için yazdığı kanca metni."""
    y = importlib.machinery.SourceFileLoader('koruma_betigi', KORUMA)
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader('koruma_betigi', y))
    y.exec_module(m)
    return m.kanca_metni(m.KANCA, govde, ad)


class Eklemeli(KayitKlonu):
    def reddedildi(self, yol, mesaj='test', ek_yollar=()):
        once = git(self.a, 'rev-parse', 'HEAD').stdout
        kod, err = self.commit(self.a, [yol, *ek_yollar], mesaj)
        self.assertNotEqual(kod, 0, err)
        self.assertIn(f'eklemeli dosya: {yol} {RET}', err)
        self.assertEqual(git(self.a, 'rev-parse', 'HEAD').stdout, once)
        return err

    def gecti(self, yollar, mesaj='test'):
        kod, err = self.commit(self.a, yollar, mesaj)
        self.assertEqual(kod, 0, err)
        return err

    def test_sona_ekleme_gecer(self):
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        self.gecti([G1])
        self.assertTrue(oku(self.a, G1).endswith('- c · üç → z\n- d · dört → w\n'))

    def test_yeni_gun_dosyasi_gecer(self):
        yaz(self.a, 'gunler/2031-02-01.md', '# 2031-02-01\n- a · yeni dosya → x\n')
        self.gecti(['gunler/2031-02-01.md'])

    def test_satir_silme_reddedilir(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        self.reddedildi(G1)

    def test_satir_degistirme_reddedilir(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- b · İKİ → y\n- c · üç → z\n')
        self.reddedildi(G1)

    def test_araya_ekleme_reddedilir(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- araya · giren → q\n- b · iki → y\n- c · üç → z\n')
        self.reddedildi(G1)

    def test_sonradan_baslik_reddedilir(self):
        # biçim denetimi (pre-commit) eklemeli denetiminden (commit-msg) önce çalışır ve başlığı o yakalar
        yaz(self.a, G2, '# 2031-01-02\n- a · başlıksız dosya\n')
        kod, err = self.commit(self.a, [G2])
        self.assertNotEqual(kod, 0)
        self.assertIn('başlık yalnız yeni dosyanın ilk satırı olabilir', err)
        # kancasız atılırsa push'ta eklemeli denetimi de yakalar
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'başlık', '--', G2)
        r = git(self.a, 'push', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'eklemeli dosya: {G2} {RET}', r.stderr)

    def test_baslik_kalir_satirlar_ezilir(self):
        yaz(self.a, G1, '# 2031-01-01\n- robot · tek satır → x\n')
        self.reddedildi(G1)

    def test_ornek_gun_dosyasinda_ilk_satir_kalir_gerisi_ezilir(self):
        # örnek kaydın gün dosyasında aynı bozulma: ilk satır kalır, alt satırlar silinir, yerine tek satır yazılır
        yol = 'gunler/2026-03-27.md'
        ilk = oku(self.a, yol).split('\n')[0]
        yaz(self.a, yol, ilk + '\n- robot · tek satır → x\n')
        self.reddedildi(yol)

    def test_bastan_yazma_reddedilir(self):
        yaz(self.a, G1, '- tamamen · yeni içerik → x\n')
        self.reddedildi(G1)

    def test_dosya_silme_reddedilir(self):
        os.remove(os.path.join(self.a, G1))
        self.reddedildi(G1)

    def test_diger_eklemeli_dosyalar(self):
        for yol in ('alanlar/deneme/degisiklikler.md', 'alanlar/deneme/kayit/olcum.md', 'bekleyen.md', 'defter.md',
                    'degisiklikler.md'):
            with self.subTest(yol=yol):
                asil = oku(self.a, yol)
                satirlar = asil.split('\n')
                self.assertGreater(len(satirlar), 2, yol)
                yaz(self.a, yol, '\n'.join(satirlar[1:]))  # ilk satır silinir
                self.reddedildi(yol)
                git(self.a, 'reset', '-q', 'HEAD', '--', yol)
                yaz(self.a, yol, asil + '- sona · eklenen satır\n')
                self.gecti([yol])

    def test_kapsam_disi_dosya_serbest(self):
        yaz(self.a, 'deneme-defter/defter.md', '- baştan yazıldı\n')
        yaz(self.a, 'alanlar/deneme/durum.md', 'Güncelleme: 2031-01-05\n- şu an: değişti\n')
        self.gecti(['deneme-defter/defter.md', 'alanlar/deneme/durum.md'])

    def test_kullanici_istedi_gun_satiriyla_gecer(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        yaz(self.a, BUGUN_DOSYA, '- düzeltme · 2031-01-01 dosyasından b satırı silindi (Kullanıcı istedi)\n', 'a')
        self.gecti([G1, BUGUN_DOSYA], 'Kullanıcı istedi: b satırı silinsin')

    def test_silinen_satirin_yerine_iz_birakilir(self):
        gun = '- düzeltme · b satırı silindi (Kullanıcı istedi)\n'
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- silindi · kullanıcı istedi\n- c · üç → z\n')
        self.reddedildi(G1)  # iz satırı tek başına izin değildir
        yaz(self.a, BUGUN_DOSYA, gun, 'a')
        self.gecti([G1, BUGUN_DOSYA], 'Kullanıcı istedi: b satırı silinsin')
        r = git(self.a, 'push', kontrol=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        # iz satırından başka metin silinenin yerine geçemez
        yaz(self.a, G1, '# 2031-01-01\n- a · uydurma → x\n- silindi · kullanıcı istedi\n- c · üç → z\n')
        yaz(self.a, BUGUN_DOSYA, gun, 'a')
        self.reddedildi(G1, 'Kullanıcı istedi: a satırı silinsin', ek_yollar=[BUGUN_DOSYA])

    def test_kullanici_istedi_gun_satiri_yoksa_reddedilir(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        err = self.reddedildi(G1, 'Kullanıcı istedi: b satırı silinsin')
        self.assertIn(f'gunler/{BUGUN}.md dosyasına satır eklemiyor', err)

    def test_kullanici_istedi_yerinde_degistirmeyi_gecirmez(self):
        # commit-msg ile pre-push aynı kuralı uygular: yalnız silme; yoksa commit geçer, push'ta takılır
        for yeni in ('# 2031-01-01\n- a · bir → x\n- b · iki (düzeltildi) → y\n- c · üç → z\n',
                     '# 2031-01-01\n- araya · giren → q\n- a · bir → x\n- b · iki → y\n- c · üç → z\n'):
            with self.subTest(yeni=yeni):
                asil_bugun = oku(self.a, BUGUN_DOSYA) if os.path.exists(os.path.join(self.a, BUGUN_DOSYA)) else None
                yaz(self.a, G1, yeni)
                yaz(self.a, BUGUN_DOSYA, '- düzeltme · b düzeltildi (Kullanıcı istedi)\n', 'a')
                err = self.reddedildi(G1, 'Kullanıcı istedi: b düzeltilsin', ek_yollar=[BUGUN_DOSYA])
                self.assertIn('yalnız satır silmeye izin verir', err)
                git(self.a, 'reset', '-q', 'HEAD', '--', G1, BUGUN_DOSYA)
                git(self.a, 'checkout', '-q', '--', G1)
                if asil_bugun is None:
                    os.remove(os.path.join(self.a, BUGUN_DOSYA))
                else:
                    yaz(self.a, BUGUN_DOSYA, asil_bugun)

    def test_kullanici_istedi_bos_gun_satiri_yetmez(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        yaz(self.a, BUGUN_DOSYA, '\n', 'a')
        self.reddedildi(G1, 'Kullanıcı istedi: b satırı silinsin', ek_yollar=[BUGUN_DOSYA])

    def test_son_satiri_satirsonsuz_dosyaya_ekleme_gecer(self):
        git(self.a, 'config', 'core.hooksPath', '/dev/null')
        yaz(self.a, 'gunler/2031-06-01.md', '- a · satırsonu yok')
        git(self.a, 'add', '--', 'gunler/2031-06-01.md')
        git(self.a, 'commit', '-q', '-m', 'sabit', '--', 'gunler/2031-06-01.md')
        git(self.a, 'config', '--unset', 'core.hooksPath')
        yaz(self.a, 'gunler/2031-06-01.md', '\n- b · sonradan → x\n', 'a')
        self.gecti(['gunler/2031-06-01.md'])

    def test_yeniden_adlandirma_ve_bosluklu_yol(self):
        yeni = 'alanlar/deneme/kayit/ölçüm kaydı.md'
        os.rename(os.path.join(self.a, 'alanlar/deneme/kayit/olcum.md'), os.path.join(self.a, yeni))
        git(self.a, 'add', '-A', '--', 'alanlar/deneme/kayit')
        r = git(self.a, 'commit', '-m', 'ad değişti', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'eklemeli dosya: alanlar/deneme/kayit/olcum.md {RET}', r.stderr)

    def test_gun_satiri_var_mesaj_yoksa_reddedilir(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        yaz(self.a, BUGUN_DOSYA, '- düzeltme · b satırı silindi\n', 'a')
        self.reddedildi(G1, 'düzeltme: Kullanıcı istedi: b satırı', ek_yollar=[BUGUN_DOSYA])

    def test_baska_oturumun_stage_ettigi_dosya_karismaz(self):
        # başka oturum bozuk bir değişikliği stage etmiş; bu commit yalnız kendi yolunu taşır ve geçer
        yaz(self.a, G1, '- tamamen · yeni içerik → x\n')
        git(self.a, 'add', '--', G1)
        yaz(self.a, G2, '- b · sona eklendi → y\n', 'a')
        kod, err = self.commit(self.a, [G2])
        self.assertEqual(kod, 0, err)
        self.assertEqual(git(self.a, 'show', '--name-only', '--format=', 'HEAD').stdout.strip(), G2)


class Bicim(KayitKlonu):
    def ekle(self, satir, yol=G1):
        yaz(self.a, yol, satir + '\n', 'a')
        return self.commit(self.a, [yol])

    def test_bozuk_satirlar_reddedilir(self):
        for satir, neden in (('okul · tire yok → x', "'- ' ile başlamıyor"),
                             ('- ayraçsız düz cümle', "' · ' ayracı yok"),
                             ('- okul · plan yarın hocayla konuşulacak', 'plan parçasında ISO tarih'),
                             ('- plan 2031-13-45 · okul · bozuk tarih', 'plan parçasında ISO tarih'),
                             ('- plan · okul · tarihi unutulmuş', 'plan parçasında ISO tarih'),
                             ('# 2031-01-01 sonradan başlık', 'başlık yalnız yeni dosyanın ilk satırı'),
                             # araclar/acik'in listelemeyeceği ya da kalıcı BICIM sayacağı satırlar
                             ('- sonuç · MAT101 vizesi 78 → alanlar/okul/durum.md', 'kapanış satırıdır'),
                             ('- kapandı · konu · bitti', 'kapanış satırıdır'),
                             ('- plan 2030-01-15 · okul · yılı yanlış yazılmış', 'yazıldığı günden'),
                             ('- plan 2031-02-01 · okul · belirtildi, hoca onayladı', "'belirtildi' ile başlayamaz")):
            with self.subTest(satir=satir):
                asil = oku(self.a, G1)
                kod, err = self.ekle(satir)
                self.assertNotEqual(kod, 0, satir)
                self.assertIn(neden, err)
                self.assertIn('doğru örnek: - konu · ne oldu → yol', err)
                self.assertIn('- plan 2026-12-01 · konu · …', err)
                git(self.a, 'reset', '-q', 'HEAD', '--', G1)
                yaz(self.a, G1, asil)

    def test_dogru_satirlar_gecer(self):
        for satir in ('- okul · vize notu geldi → alanlar/okul/durum.md',
                      '- plan 2031-02-01 · okul · hocayla konuşulacak',
                      '- okul · plan 2031-02-01 · hocayla konuşulacak',
                      '- plan 2031-02-01/03, 2031-02-10 · spor · üç koşu',
                      '- plan (sergi bitince) · dukkan · kurulacak',
                      # dar kural: `plan` kelimesi parçanın başında değilse satır plan satırı sayılmaz
                      '- bütçe · telefon için yeni plan alındı → alanlar/butce/durum.md',
                      '- robot · 2. adım bitti, PLAN.md güncellendi → projeler/robot.md',
                      '- robot · planlama oturumu yapıldı → projeler/robot.md',
                      # kapanış satırları plan denetiminden muaf (tarihsiz kapanış dahil)
                      '- kapandı · gunler/2026-09-30.md:9 · plan tarihsiz site · sıfır noktası',
                      '- sonuç · gunler/2026-11-13.md:5 · plan 2026-11-16 gezi · oldu → projeler/gezi.md',
                      '- kapandı · gunler/2026-10-01.md:4 · plan tarihsiz dukkan · yeniden yazıldı → gunler/2031-01-01.md:5'):
            with self.subTest(satir=satir):
                kod, err = self.ekle(satir)
                self.assertEqual(kod, 0, err)

    def test_eski_satirlara_bakilmaz(self):
        kod, err = self.ekle('- okul · yeni satır → x', yol=G3)  # dosyanın eski satırları biçimsiz
        self.assertEqual(kod, 0, err)

    def test_yeni_dosyada_baslik_ve_bos_satir(self):
        yaz(self.a, 'gunler/2031-03-01.md', '# 2031-03-01\n\n- a · bir → x\n')
        kod, err = self.commit(self.a, ['gunler/2031-03-01.md'])
        self.assertEqual(kod, 0, err)

    def test_gecersiz_adli_ve_utf8_olmayan_gun_dosyasi_reddedilir(self):
        for yol, icerik, neden in (('gunler/2031-11-31.md', b'- a \xc2\xb7 bir\n', 'geçerli bir tarih olmalı'),
                                   ('gunler/notlar.md', b'- a \xc2\xb7 bir\n', 'geçerli bir tarih olmalı'),
                                   ('gunler/2031-07-01.md', b'- okul \xc2\xb7 ders\xfe\n', 'UTF-8 değil')):
            with self.subTest(yol=yol):
                with open(os.path.join(self.a, yol), 'wb') as f:
                    f.write(icerik)
                kod, err = self.commit(self.a, [yol])
                self.assertNotEqual(kod, 0, yol)
                self.assertIn(neden, err)
                git(self.a, 'reset', '-q', 'HEAD', '--', yol)

    def test_yeni_dosyada_bozuk_satir_reddedilir(self):
        yaz(self.a, 'gunler/2031-03-02.md', '# 2031-03-02\ndüz cümle\n')
        kod, err = self.commit(self.a, ['gunler/2031-03-02.md'])
        self.assertNotEqual(kod, 0)
        self.assertIn('gunler/2031-03-02.md:2', err)

    def test_plan_gecen_dogru_satirlar_dar_kuraldan_gecer(self):
        """Örnek kaydın plan satırları ve `plan` kelimesi geçtiği hâlde plan satırı olmayan doğru satırlar."""
        import glob
        import re
        secilen = []
        for dosya in sorted(glob.glob(os.path.join(self.a, 'gunler', '2026-*.md'))):
            for s in oku(self.a, os.path.relpath(dosya, self.a)).split('\n'):
                if s.startswith('- ') and ' · ' in s and re.search(r'plan', s, re.I):
                    secilen.append(s)
        self.assertGreaterEqual(len(secilen), 3)
        secilen += ['- seramik · planlanan sır denemesi yapıldı', '- iş · yeni kat planı asıldı', '- spor · parkur planı değişti',
                    '- bitki-gunlugu · adımlar PLAN.md dosyasına yazıldı → projeler/bitki-gunlugu.md']
        # geniş kuralın ("plan geçen satırda tarih ya da `plan (`") reddedeceği satırlar listede var
        genis_ret = [s for s in secilen if not re.search(r'\d{4}-\d{2}-\d{2}|plan \(', s)]
        self.assertGreater(len(genis_ret), 0)
        yaz(self.a, 'gunler/2026-01-01.md', '\n'.join(secilen) + '\n')  # plan tarihleri dosya tarihinden sonra
        kod, err = self.commit(self.a, ['gunler/2026-01-01.md'])
        self.assertEqual(kod, 0, err)


class Uyari(KayitKlonu):
    def test_guncel_dosya_ve_sinir_uyarir_ama_gecer(self):
        yaz(self.a, 'projeler/deneme-proje.md', ''.join(f'- satır {i}\n' for i in range(12)))
        yaz(self.a, 'alanlar/deneme/durum.md', ''.join(f'- satır {i}\n' for i in range(41)))
        kod, err = self.commit(self.a, ['projeler/deneme-proje.md', 'alanlar/deneme/durum.md'])
        self.assertEqual(kod, 0, err)
        self.assertIn('karar, kural, tamamlanma ya da başlangıçsa gunler/ satırı ekle', err)
        self.assertIn('projeler/deneme-proje.md 12/10 satır', err)
        self.assertIn('alanlar/deneme/durum.md 41/40 satır', err)

    def test_gunler_de_degisirse_gunluk_uyarisi_yok(self):
        yaz(self.a, 'alanlar/deneme/durum.md', 'Güncelleme: 2031-01-05\n- şu an: değişti\n')
        yaz(self.a, 'gunler/2031-01-01.md', '- deneme · durum değişti → alanlar/deneme/durum.md\n', 'a')
        kod, err = self.commit(self.a, ['alanlar/deneme/durum.md', 'gunler/2031-01-01.md'])
        self.assertEqual(kod, 0, err)
        self.assertNotIn('uyarı', err)

    def test_guncel_dosyadan_cikan_satirlar_gosterilir(self):
        yol = 'alanlar/deneme/durum.md'
        yaz(self.a, yol, ''.join(f'- {ad} bilgisi burada duruyor\n' for ad in ('birinci', 'ikinci', 'üçüncü', 'dördüncü')), 'a')
        self.assertEqual(self.commit(self.a, [yol])[0], 0)
        yaz(self.a, yol, oku(self.a, yol).replace('- ikinci bilgisi burada duruyor\n', ''))
        kod, err = self.commit(self.a, [yol])
        self.assertEqual(kod, 0, err)
        self.assertIn(f'{yol} şu bilgileri yitiriyor', err)
        self.assertIn('    - ikinci bilgisi burada duruyor', err)
        self.assertNotIn('üçüncü', err)
        # tarihçeye aynen taşınan satır kayıp değildir
        yaz(self.a, yol, oku(self.a, yol).replace('- üçüncü bilgisi burada duruyor\n', ''))
        yaz(self.a, 'alanlar/deneme/gecmis.md', '- üçüncü bilgisi burada duruyor\n', 'a')
        kod, err = self.commit(self.a, [yol, 'alanlar/deneme/gecmis.md'])
        self.assertEqual(kod, 0, err)
        self.assertNotIn('yitiriyor', err)

    def test_arac_degisince_ve_md_silinince_uyarir(self):
        yaz(self.a, 'araclar/koruma', '# ek\n', 'a')
        os.remove(os.path.join(self.a, 'deneme-defter/defter.md'))
        kod, err = self.commit(self.a, ['araclar/koruma', 'deneme-defter/defter.md'])
        self.assertEqual(kod, 0, err)
        self.assertIn('kaydı koruyan araçlar değişiyor (araclar/koruma)', err)
        self.assertIn('deneme-defter/defter.md siliniyor (1 dolu satır)', err)

    def test_kurallar_ve_baslangic_siniri(self):
        # var olan metin korunur, altına satır eklenir: baştan yazmayı güncel dosya koruması reddeder
        for yol, n in (('KURALLAR.md', 51), ('BASLANGIC.md', 16)):
            satirlar = oku(self.a, yol).splitlines() + [f'- satır {i}' for i in range(n)]
            yaz(self.a, yol, '\n'.join(satirlar[:n]) + '\n')
        kod, err = self.commit(self.a, ['KURALLAR.md', 'BASLANGIC.md'])
        self.assertEqual(kod, 0, err)
        self.assertIn('KURALLAR.md 51/50 satır', err)
        self.assertIn('BASLANGIC.md 16/15 satır', err)

    def test_karakter_siniri_uyarir_ama_gecer(self):
        yaz(self.a, 'alanlar/deneme/durum.md', 'ğ' * 499 + '\n', 'a')
        yaz(self.a, 'projeler/deneme-proje.md', 'ü' * 600 + '\n', 'a')
        kod, err = self.commit(self.a, ['alanlar/deneme/durum.md', 'projeler/deneme-proje.md'])
        self.assertEqual(kod, 0, err)
        self.assertNotIn('karakter', err)  # bayt değil karakter sayılır; 600 karakterlik satır sınırdadır
        yaz(self.a, 'alanlar/deneme/durum.md', ('ğ' * 499 + '\n') * 10, 'a')
        yaz(self.a, 'projeler/deneme-proje.md', 'ü' * 601 + '\n' + 'ş' * 1500 + '\n', 'a')
        yaz(self.a, 'fikirler/deneme-fikir.md', 'uzun ' * 2000 + '\n')
        kod, err = self.commit(self.a, ['alanlar/deneme/durum.md', 'projeler/deneme-proje.md', 'fikirler/deneme-fikir.md'])
        self.assertEqual(kod, 0, err)
        n = len(oku(self.a, 'alanlar/deneme/durum.md'))
        self.assertIn(f'uyarı: alanlar/deneme/durum.md {n}/5000 karakter; ayrıntıyı silme, aynen başka dosyaya taşı', err)
        n = len(oku(self.a, 'projeler/deneme-proje.md'))
        self.assertIn(f'uyarı: projeler/deneme-proje.md {n}/2500 karakter; ayrıntıyı silme', err)
        self.assertIn('projeler/deneme-proje.md içinde 2 satır 600 karakterden uzun (en uzunu 5. satır, 1500)', err)
        self.assertNotIn('deneme-fikir', err)
        self.assertNotIn('durum.md içinde', err)


class EskiKalan(KayitKlonu):
    """gunler/ satırı `→` ile güncel bir dosyayı gösteriyor ama dosya aynı kayıtta değişmiyor."""
    DURUM, KART = 'alanlar/deneme/durum.md', 'projeler/deneme-proje.md'

    def eskit(self, *yollar, saat=2):
        """Dosyaları `saat` önce kaydedilmiş gibi yeniden kaydeder."""
        for yol in yollar:
            yaz(self.a, yol, '- eski kayıt\n', 'a')
        zaman = f'{int(time.time()) - saat * 3600} +0000'
        git(self.a, 'add', '--', *yollar)
        git(self.a, 'commit', '-q', '-m', 'eski', '--', *yollar, ortam={'GIT_COMMITTER_DATE': zaman, 'GIT_AUTHOR_DATE': zaman})

    def gun(self, satir, *ek):
        yaz(self.a, G1, satir + '\n', 'a')
        kod, err = self.commit(self.a, [G1, *ek])
        self.assertEqual(kod, 0, err)  # hiçbir durumda engellemez
        return [s for s in err.split('\n') if 'dosyasını gösteriyor' in s]

    def test_degismeyen_dosya_uyarir_ama_gecer(self):
        self.eskit(self.DURUM, self.KART)
        u = self.gun(f'- deneme · karar değişti → {self.DURUM}, `~/Vakanuvis/{self.KART}`')
        self.assertEqual(len(u), 2, u)
        self.assertIn(f'uyarı: gunler/ satırı (5. satır) {self.DURUM} dosyasını gösteriyor', u[0])
        self.assertIn(self.KART, u[1])

    def test_ayni_kayitta_degisen_dosya_uyarmaz(self):
        self.eskit(self.DURUM, self.KART)
        yaz(self.a, self.DURUM, '- yeni bilgi\n', 'a')
        u = self.gun(f'- deneme · karar değişti → {self.DURUM}, {self.KART}', self.DURUM)
        self.assertEqual(len(u), 1, u)
        self.assertIn(self.KART, u[0])

    def test_az_once_kaydedilen_dosya_uyarmaz(self):
        self.eskit(self.DURUM, saat=0)
        self.assertEqual(self.gun(f'- deneme · karar değişti → {self.DURUM}'), [])

    def test_plan_kapanis_ve_oksuz_satir_uyarmaz(self):
        self.eskit(self.DURUM)
        for s in (f'- plan 2031-05-01 · deneme · bakılacak → {self.DURUM}', f'- deneme · {self.DURUM} okundu',
                  f'- sonuç · gunler/2031-01-01.md:2 · plan 2031-01-01 deneme · oldu → {self.DURUM}'):
            self.assertEqual(self.gun(s), [], s)

    def test_guncel_olmayan_ve_olmayan_yol_uyarmaz(self):
        self.eskit(self.DURUM, 'alanlar/deneme/degisiklikler.md')
        for s in ('- deneme · ölçüm → alanlar/deneme/kayit/olcum.md', '- deneme · yok → projeler/boyle-kart-yok.md',
                  '- deneme · başka depo → ~/Developer/x/alanlar/deneme/durum.md', '- deneme · klasör → projeler/',
                  '- deneme · tarihçe → alanlar/deneme/degisiklikler.md', f'- {self.DURUM} · okundu → alanlar/deneme/kayit/olcum.md'):
            self.assertEqual(self.gun(s), [], s)

    def test_yeni_dosya_ve_ayni_dosya_bir_kez(self):
        self.eskit(self.DURUM)
        yaz(self.a, 'projeler/yeni.md', '# yeni\n')
        u = self.gun(f'- a · açıldı → projeler/yeni.md\n- b · bir → {self.DURUM}\n- c · iki → {self.DURUM}', 'projeler/yeni.md')
        self.assertEqual(len(u), 1, u)

    def test_yeni_acilan_gun_dosyasi(self):
        self.eskit(self.DURUM)
        yaz(self.a, 'gunler/2031-02-02.md', f'- deneme · karar değişti → {self.DURUM}\n')
        kod, err = self.commit(self.a, ['gunler/2031-02-02.md'])
        self.assertEqual(kod, 0, err)
        self.assertIn(f'(1. satır) {self.DURUM} dosyasını gösteriyor', err)

    def test_uyariya_uyunca_ters_uyari_cikmaz(self):
        self.eskit(self.DURUM, self.KART)
        self.assertEqual(len(self.gun(f'- deneme · karar değişti → {self.DURUM}')), 1)
        yaz(self.a, self.DURUM, '- düzeltildi\n', 'a')
        kod, err = self.commit(self.a, [self.DURUM])
        self.assertEqual((kod, 'uyarı' in err), (0, False), err)
        yaz(self.a, self.KART, '- günlükte adı geçmeyen dosya\n', 'a')
        kod, err = self.commit(self.a, [self.KART])
        self.assertEqual(kod, 0, err)
        self.assertIn('güncel dosya değişti, gunler/ değişmedi', err)

    def test_tam_kayittan_sonra_gunluksuz_degisiklik_uyarir(self):
        self.eskit(self.DURUM)
        yaz(self.a, self.DURUM, '- ilk karar\n', 'a')
        self.assertEqual(self.gun(f'- deneme · ilk karar → {self.DURUM}', self.DURUM), [])
        yaz(self.a, self.DURUM, '- ikinci karar\n', 'a')
        kod, err = self.commit(self.a, [self.DURUM])
        self.assertEqual(kod, 0, err)
        self.assertIn('güncel dosya değişti, gunler/ değişmedi', err)

    def test_ters_uyari_butun_dosyalara_bakar(self):
        self.eskit(self.DURUM, self.KART)
        self.gun(f'- deneme · karar değişti → {self.DURUM}')
        for yol in (self.DURUM, self.KART):
            yaz(self.a, yol, '- ek\n', 'a')
        kod, err = self.commit(self.a, [self.DURUM, self.KART])
        self.assertEqual(kod, 0, err)
        self.assertIn('güncel dosya değişti, gunler/ değişmedi', err)

    def test_ciktiyi_okuyan_kapansa_da_kayit_durmaz(self):
        self.eskit(self.DURUM)
        yaz(self.a, G1, f'- deneme · karar değişti → {self.DURUM}\n', 'a')
        git(self.a, 'add', '--', G1)
        oku, yazma = os.pipe()
        os.close(oku)
        try:
            r = subprocess.run([sys.executable, KORUMA, 'pre-commit'], cwd=self.a, stdout=subprocess.DEVNULL, stderr=yazma)
        finally:
            os.close(yazma)
        self.assertEqual(r.returncode, 0)

    def test_uyari_kodu_cokerse_kayit_durmaz_ama_ret_durur(self):
        betik = os.path.join(self.tmp, 'araclar', 'koruma')
        shutil.copytree(os.path.dirname(KORUMA), os.path.dirname(betik), ignore=shutil.ignore_patterns('test'))
        with open(betik, encoding='utf-8') as f:
            kod = f.read()
        self.assertIn('def uyarilar(fark):\n', kod)
        with open(betik, 'w', encoding='utf-8') as f:
            f.write(kod.replace('def uyarilar(fark):\n', 'def uyarilar(fark):\n    raise ValueError("deneme")\n'))
        yaz(self.a, G1, '- deneme · satır → x\n', 'a')
        git(self.a, 'add', '--', G1)
        r = subprocess.run([sys.executable, betik, 'pre-commit'], cwd=self.a, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('uyarı denetimi çalışamadı (ValueError: deneme)', r.stderr)
        yaz(self.a, G1, 'biçimsiz satır\n', 'a')
        git(self.a, 'add', '--', G1)
        r = subprocess.run([sys.executable, betik, 'pre-commit'], cwd=self.a, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stderr)

    def test_kaydet_ciktisinda_gorunur(self):
        self.eskit(self.DURUM)
        yaz(self.a, G1, f'- deneme · karar değişti → {self.DURUM}\n', 'a')
        kod, cikti = self.kaydet(self.a, [G1])
        self.assertEqual(kod, 0, cikti)
        self.assertIn(f'{self.DURUM} dosyasını gösteriyor', cikti)


def paragraf(n, on='madde'):
    return ''.join(f'- {on} {i} hakkında yazılmış {i * 7} sayılı ayrıntı ve gerekçesi\n' for i in range(n))


class Guncel(KayitKlonu):
    """Güncel dosyalar: silme, yeniden adlandırma ve metnin yarıdan fazlasının kaybı."""
    KART = 'projeler/koruma-kart.md'
    GECMIS = 'alanlar/deneme/gecmis.md'
    METIN = '# kart\n' + paragraf(20)

    def setUp(self):
        super().setUp()
        yaz(self.a, self.KART, self.METIN)
        self.gecti([self.KART])
        git(self.a, 'push')

    def gecti(self, yollar, mesaj='test'):
        kod, err = self.commit(self.a, yollar, mesaj)
        self.assertEqual(kod, 0, err)

    def reddedildi(self, yol, *ek_yollar, mesaj='test'):
        kod, err = self.commit(self.a, [yol, *ek_yollar], mesaj)
        self.assertNotEqual(kod, 0, err)
        self.assertIn(f'güncel dosya: {yol} metnini kaybediyor', err)
        self.assertIn('Ayrıntıyı silme, taşı', err)
        return err

    def kancasiz(self, *yollar, mesaj='kaza'):
        git(self.a, 'add', '-A', '--', *yollar)
        git(self.a, 'commit', '-q', '--no-verify', '-m', mesaj, '--', *yollar)

    def push_reddedildi(self, yol):
        r = git(self.a, 'push', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'güncel dosya: {yol} metnini kaybediyor', r.stderr)

    def test_her_guncel_dosyanin_silinmesi_reddedilir(self):
        yaz(self.a, 'fikirler/koruma-fikir.md', '# f\n')  # çok küçük dosya da silinemez
        self.gecti(['fikirler/koruma-fikir.md'])
        yaz(self.a, self.GECMIS, self.METIN)  # taşınan ayrıntının durduğu dosya
        self.gecti([self.GECMIS])
        for yol in (self.KART, self.GECMIS, 'proje-gecmisi.md', 'fikirler/koruma-fikir.md', 'alanlar/deneme/durum.md', 'profil.md', 'program.md',
                    'BASLANGIC.md', 'KURALLAR.md'):
            with self.subTest(yol=yol):
                os.remove(os.path.join(self.a, yol))
                self.assertIn('dosya silinmiş', self.reddedildi(yol))
                git(self.a, 'checkout', '-q', 'HEAD', '--', yol)

    def test_yeniden_adlandirma_reddedilir(self):
        yeni = 'projeler/yeni ad.md'
        os.rename(os.path.join(self.a, self.KART), os.path.join(self.a, yeni))
        self.assertIn('adı değişmiş', self.reddedildi(self.KART, yeni))

    def test_bosaltma_ve_yaridan_fazla_kayip_reddedilir(self):
        satirlar = self.METIN.splitlines(True)
        for yeni in ('', '\n \n', '# kart\n', ''.join(satirlar[:9]), '# kart\n' + paragraf(20, 'bambaşka').replace(
                'hakkında yazılmış', 'üstüne').replace('sayılı ayrıntı ve gerekçesi', 'kere uydurma söz')):
            with self.subTest(yeni=yeni[:60]):
                yaz(self.a, self.KART, yeni)
                self.reddedildi(self.KART)
                git(self.a, 'checkout', '-q', 'HEAD', '--', self.KART)

    def test_rette_kaybolan_satirlar_sayilir(self):
        satirlar = self.METIN.splitlines(True)
        yaz(self.a, self.KART, ''.join(satirlar[:5]))
        err = self.reddedildi(self.KART)
        self.assertIn('    - ' + satirlar[6].strip().removeprefix('- ')[:60], err)
        self.assertIn('satır daha', err)
        self.assertNotIn(satirlar[2].strip(), err)

    def test_yaridan_az_kayip_gecer(self):
        yaz(self.a, self.KART, ''.join(self.METIN.splitlines(True)[:13]))
        self.gecti([self.KART])

    def test_kayip_satirla_degil_karakterle_olculur(self):
        uzun = 'uzun satırın ' + ' '.join(f'sözcük{i}' for i in range(300))
        yaz(self.a, self.KART, self.METIN + uzun + '\n')
        self.gecti([self.KART])
        # 22 satırın yalnız biri gidiyor ama metnin yarıdan fazlası o satırda
        yaz(self.a, self.KART, self.METIN)
        self.reddedildi(self.KART)
        # aynı uzun satırda küçük düzeltme, satırların yeniden bölünmesi ve yer değiştirmesi kayıp değildir
        yaz(self.a, self.KART, uzun.replace('sözcük150 ', 'düzeltme ').replace(' sözcük200', '\nsözcük200') + '\n' + self.METIN)
        self.gecti([self.KART])

    def test_kucuk_dosyada_yanlis_alarm_yok(self):
        kucuk = 'projeler/deneme-proje.md'
        yaz(self.a, kucuk, '# başka\n- bütünüyle yeniden yazıldı\n')
        self.gecti([kucuk])
        yaz(self.a, kucuk, 'x\n')  # fiilen boşaltma küçük dosyada da yakalanır
        self.reddedildi(kucuk)

    def test_alt_esik_iki_yuz_karakter(self):
        for silinen, gecer in ((150, True), (300, False)):  # kalan hep daha az, yani kayıp yarıdan fazla
            with self.subTest(silinen=silinen):
                kart = f'projeler/esik-{silinen}.md'
                yaz(self.a, kart, '# kart\n' + 'k' * 100 + '\n' + 's' * silinen + '\n')
                self.gecti([kart])
                yaz(self.a, kart, '# kart\n' + 'k' * 100 + '\n')
                self.gecti([kart]) if gecer else self.reddedildi(kart)

    def test_tekrar_eden_kalip_silinen_satirlari_ortmez(self):
        def satir(i):
            return f'- madde{i}: bu ortak kalıp cümlesi bütün satırlarda aynen geçiyor ve uzayıp gidiyor\n'
        yaz(self.a, self.KART, '# kart\n' + ''.join(map(satir, range(20))))
        self.kancasiz(self.KART)
        yaz(self.a, self.KART, '# kart\n' + satir(99))
        self.reddedildi(self.KART)

    def test_gonderilmemis_ekleme_soft_reset_ile_geri_alinir(self):
        yaz(self.a, self.KART, self.METIN + paragraf(80, 'ek'))
        self.gecti([self.KART])
        git(self.a, 'reset', '-q', '--soft', 'HEAD~1')
        yaz(self.a, self.KART, self.METIN + paragraf(2, 'ek'))
        self.gecti([self.KART])

    def test_ayni_committe_aynen_tasinan_satir_kayip_degil(self):
        satirlar = self.METIN.splitlines(True)
        yaz(self.a, self.GECMIS, '# geçmiş\n' + ''.join(satirlar[1:]))
        yaz(self.a, self.KART, f'# kart\n- geçmiş: `{self.GECMIS}`\n')
        self.gecti([self.KART, self.GECMIS])
        git(self.a, 'push')

    def test_degistirilerek_tasinan_ve_md_disina_tasinan_satir_kayiptir(self):
        govde = ''.join(self.METIN.splitlines(True)[1:])
        for yol, metin in ((self.GECMIS, govde.replace('gerekçesi', 'nedeni')), ('alanlar/deneme/gecmis.txt', govde),
                           ('araclar/gecmis.md', govde)):
            with self.subTest(yol=yol):
                yaz(self.a, yol, metin)
                yaz(self.a, self.KART, '# kart\n')
                self.reddedildi(self.KART, yol)
                git(self.a, 'reset', '-q', '--hard', 'HEAD')

    def test_onceden_kopyalanmis_satir_tasinmis_sayilmaz(self):
        yaz(self.a, self.GECMIS, self.METIN)
        self.gecti([self.GECMIS])
        yaz(self.a, self.KART, '# kart\n')
        yaz(self.a, self.GECMIS, '- ilgisiz ek\n', 'a')
        self.reddedildi(self.KART, self.GECMIS)

    def test_kullanici_istedi_yolu(self):
        yaz(self.a, self.KART, '# kart\n')
        err = self.reddedildi(self.KART, mesaj='Kullanıcı istedi: kart boşalsın')
        self.assertIn(f'gunler/{BUGUN}.md dosyasına satır eklemiyor', err)
        yaz(self.a, BUGUN_DOSYA, '- kart · içeriği silindi (Kullanıcı istedi)\n', 'a')
        self.reddedildi(self.KART, BUGUN_DOSYA, mesaj='kart boşalsın')
        self.gecti([self.KART, BUGUN_DOSYA], 'Kullanıcı istedi: kart boşalsın')
        os.remove(os.path.join(self.a, self.KART))
        yaz(self.a, BUGUN_DOSYA, '- kart · silindi (Kullanıcı istedi)\n', 'a')
        self.gecti([self.KART, BUGUN_DOSYA], 'Kullanıcı istedi: kart silinsin')
        git(self.a, 'push')

    def test_kancasiz_kayip_pushta_durur_geri_yazilinca_gecer(self):
        os.remove(os.path.join(self.a, self.KART))
        self.kancasiz(self.KART)
        self.push_reddedildi(self.KART)
        yaz(self.a, G1, '- sonraki · ilgisiz commit → x\n', 'a')
        self.gecti([G1])
        self.push_reddedildi(self.KART)
        yaz(self.a, self.KART, self.METIN)
        self.gecti([self.KART])
        git(self.a, 'push')

    def test_zorla_push_uzaktaki_metni_atamaz(self):
        for ad in ('silinen', 'kuculen'):
            with self.subTest(ad=ad):
                yol = f'projeler/zorla-{ad}.md'
                if ad == 'kuculen':
                    yaz(self.a, yol, '# kart\n')
                    self.gecti([yol])
                yaz(self.a, yol, self.METIN)
                self.gecti([yol])
                git(self.a, 'push')
                git(self.a, 'reset', '-q', '--hard', 'HEAD~1')
                r = git(self.a, 'push', '--force', kontrol=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(f'güncel dosya: {yol} metnini kaybediyor', r.stderr)
                git(self.a, 'reset', '-q', '--hard', 'origin/main')

    def test_zorla_push_kayipsiz_ve_izinli_silmede_gecer(self):
        yaz(self.a, self.KART, self.METIN + '- ek satır\n')
        self.gecti([self.KART])
        git(self.a, 'push')
        git(self.a, 'reset', '-q', '--hard', 'HEAD~1')
        git(self.a, 'push', '--force')
        ilgisiz = 'alanlar/deneme/ilgisiz.md'  # korunmayan dosya
        yaz(self.a, ilgisiz, 'not\n')
        self.gecti([ilgisiz])
        git(self.a, 'push')
        git(self.a, 'reset', '-q', '--hard', 'HEAD~1')  # uzakta fazladan commit kalsın ki push ileri sarma olmasın
        yaz(self.a, self.KART, '# kart\n')
        yaz(self.a, BUGUN_DOSYA, '- kart · silindi (Kullanıcı istedi)\n', 'a')
        self.gecti([self.KART, BUGUN_DOSYA], 'Kullanıcı istedi: kart boşalsın')
        git(self.a, 'commit', '-q', '--amend', '--no-verify', '-m', 'Kullanıcı istedi: kart boşaltılsın')
        git(self.a, 'push', '--force')

    def test_izinli_silme_zorla_pushun_attigi_metni_ortmez(self):
        yaz(self.a, self.KART, self.METIN + paragraf(80, 'ek'))
        self.gecti([self.KART])
        git(self.a, 'push')
        git(self.a, 'reset', '-q', '--hard', 'HEAD~1')
        yaz(self.a, self.KART, '# kart\n')  # izin yalnız eski, kısa hâlin silinmesi için
        yaz(self.a, BUGUN_DOSYA, '- kart · silindi (Kullanıcı istedi)\n', 'a')
        self.gecti([self.KART, BUGUN_DOSYA], 'Kullanıcı istedi: kart boşalsın')
        r = git(self.a, 'push', '--force', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'güncel dosya: {self.KART} metnini kaybediyor', r.stderr)

    def test_paralel_daldaki_commit_kaybi_gidermis_sayilmaz(self):
        git(self.a, 'checkout', '-q', '-b', 'yan')
        yaz(self.a, G2, '- b · yan dal → y\n', 'a')
        self.gecti([G2])
        git(self.a, 'checkout', '-q', 'main')
        os.remove(os.path.join(self.a, self.KART))
        self.kancasiz(self.KART)
        for sira in (('main', 'yan'), ('yan', 'main')):  # iki birleştirme yönü
            with self.subTest(sira=sira):
                git(self.a, 'checkout', '-q', '-B', 'deneme', sira[0])
                git(self.a, 'merge', '-q', '--no-verify', '--no-ff', '-m', 'birleşme', sira[1])
                r = git(self.a, 'push', 'origin', 'deneme:main', kontrol=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(f'güncel dosya: {self.KART} metnini kaybediyor', r.stderr)

    def test_kullanici_istedi_baska_committeki_kaybi_ortmez(self):
        yaz(self.a, self.KART, '# kart\n')
        self.kancasiz(self.KART)
        os.remove(os.path.join(self.a, 'projeler/deneme-proje.md'))
        yaz(self.a, BUGUN_DOSYA, '- proje · silindi (Kullanıcı istedi)\n', 'a')
        self.gecti(['projeler/deneme-proje.md', BUGUN_DOSYA], 'Kullanıcı istedi: proje silinsin')
        self.push_reddedildi(self.KART)

    def test_yeni_dalda_push_da_denetlenir(self):
        git(self.a, 'checkout', '-q', '-b', 'deneme-dal')
        yaz(self.a, self.KART, '# kart\n')
        self.kancasiz(self.KART)
        r = git(self.a, 'push', '-u', 'origin', 'deneme-dal', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'güncel dosya: {self.KART}', r.stderr)

    def _uzakta_izinli_silme(self):
        b = self.klon('b')
        yaz(b, self.KART, '# kart\n')
        yaz(b, BUGUN_DOSYA, '- kart · içeriği silindi (Kullanıcı istedi)\n', 'a')
        kod, err = self.commit(b, [self.KART, BUGUN_DOSYA], 'Kullanıcı istedi: kart boşalsın')
        self.assertEqual(kod, 0, err)
        git(b, 'push')

    def test_rebase_uzaktaki_izinli_silmeye_takilmaz(self):
        self._uzakta_izinli_silme()
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        kod, cikti = self.kaydet(self.a, [G1])
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(oku(self.a, self.KART), '# kart\n')

    def test_birlesme_izinli_silmeye_takilmaz_kendi_kaybinda_durur(self):
        self._uzakta_izinli_silme()
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        self.gecti([G1])
        git(self.a, 'fetch', '-q')
        git(self.a, 'merge', '-q', '--no-verify', '-m', 'birleşme', 'origin/main')
        git(self.a, 'push')
        # merge commit'i içinde, iki tarafta da olmayan bir kayıp
        git(self.a, 'checkout', '-q', '-b', 'yan')
        yaz(self.a, G2, '- b · yan dal → y\n', 'a')
        self.gecti([G2])
        git(self.a, 'checkout', '-q', 'main')
        git(self.a, 'merge', '-q', '--no-ff', '--no-commit', 'yan')
        yaz(self.a, 'profil.md', 'boşaldı\n')
        git(self.a, 'add', '--', 'profil.md')
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'birleşme 2')
        self.push_reddedildi('profil.md')


class PrePush(KayitKlonu):
    def test_kancasiz_atilan_ihlal_pushta_durur(self):
        yaz(self.a, G1, '# 2031-01-01\n- robot · ezdi → x\n')
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'ezme', '--', G1)
        r = git(self.a, 'push', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'eklemeli dosya: {G1} {RET}', r.stderr)
        self.assertIn('- b · iki → y', self.uzaktaki(G1))
        # satırlar geri yazılıp sona eklenince (net etki yalnız ekleme) push geçer
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- b · iki → y\n- c · üç → z\n- robot · ezdi → x\n')
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'geri yazıldı', '--', G1)
        git(self.a, 'push')
        self.assertEqual(self.gonderilmemis(self.a), '')

    def test_kancasiz_bozuk_bicim_pushta_durur(self):
        yaz(self.a, G1, 'düz cümle\n', 'a')
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'bozuk', '--', G1)
        r = git(self.a, 'push', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("'- ' ile başlamıyor", r.stderr)

    def test_kullanici_istedi_pushta_gecer(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        yaz(self.a, BUGUN_DOSYA, '- düzeltme · b satırı silindi (Kullanıcı istedi)\n', 'a')
        kod, err = self.commit(self.a, [G1, BUGUN_DOSYA], 'Kullanıcı istedi: b satırı silinsin')
        self.assertEqual(kod, 0, err)
        git(self.a, 'push')
        self.assertNotIn('- b · iki → y', self.uzaktaki(G1))

    def test_kullanici_istedi_ayni_pushtaki_baska_silmeyi_ortmez(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        yaz(self.a, BUGUN_DOSYA, '- düzeltme · b satırı silindi (Kullanıcı istedi)\n', 'a')
        self.assertEqual(self.commit(self.a, [G1, BUGUN_DOSYA], 'Kullanıcı istedi: b satırı silinsin')[0], 0)
        yaz(self.a, G1, '# 2031-01-01\n- c · üç → z\n')  # kancasız ikinci silme: a satırı
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'kaza', '--', G1)
        r = git(self.a, 'push', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'eklemeli dosya: {G1} {RET}', r.stderr)
        self.assertIn('- a · bir → x', self.uzaktaki(G1))

    def test_kullanici_istedi_ayni_pushtaki_araya_eklemeyi_ortmez(self):
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        yaz(self.a, BUGUN_DOSYA, '- düzeltme · b satırı silindi (Kullanıcı istedi)\n', 'a')
        self.assertEqual(self.commit(self.a, [G1, BUGUN_DOSYA], 'Kullanıcı istedi: b satırı silinsin')[0], 0)
        yaz(self.a, G1, '# 2031-01-01\n- araya · giren → q\n- a · bir → x\n- c · üç → z\n')
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'kaza', '--', G1)
        r = git(self.a, 'push', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'eklemeli dosya: {G1} {RET}', r.stderr)

    def test_yeni_dal_ve_dal_silme(self):
        git(self.a, 'checkout', '-q', '-b', 'deneme-dal')
        yaz(self.a, G1, '# 2031-01-01\n- robot · ezdi → x\n')
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'ezme', '--', G1)
        r = git(self.a, 'push', '-u', 'origin', 'deneme-dal', kontrol=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f'eklemeli dosya: {G1} {RET}', r.stderr)
        git(self.a, 'reset', '-q', '--hard', 'origin/main')
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        self.assertEqual(self.commit(self.a, [G1])[0], 0)
        git(self.a, 'push', '-u', 'origin', 'deneme-dal')
        git(self.a, 'push', 'origin', '--delete', 'deneme-dal')

    def test_ikinci_uzaga_push_bilinen_gecmise_takilmaz(self):
        import subprocess
        bos = os.path.join(self.tmp, 'bos.git')
        subprocess.run(['git', 'init', '-q', '--bare', bos], check=True, capture_output=True)
        git(self.a, 'remote', 'add', 'yedek', bos)
        git(self.a, 'push', 'yedek', 'main')  # geçmişte `- `siz satırlar var; biçim denetimi onlara uygulanmaz

    def test_izleme_dali_olmayan_bos_uzaga_ilk_push_gecer(self):
        import subprocess
        bos = os.path.join(self.tmp, 'bos2.git')
        subprocess.run(['git', 'init', '-q', '--bare', bos], check=True, capture_output=True)
        git(self.a, 'remote', 'remove', 'origin')
        git(self.a, 'remote', 'add', 'yedek', bos)
        git(self.a, 'push', 'yedek', 'main')  # bütün geçmiş yeni görünür; eski kayıplar aranmaz, push dakikalarca sürmez

    def test_normal_push_gecer(self):
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        self.assertEqual(self.commit(self.a, [G1])[0], 0)
        git(self.a, 'push')
        self.assertIn('- d · dört → w', self.uzaktaki(G1))


class Kurulum(KayitKlonu):
    def test_baska_adli_klasorde_kisa_ve_tam_yol_taninir(self):
        ev = self.tmp  # macOS'ta /var bağlantıdır: gerçek yol ile yazılan yol farklı olabilir
        kok = os.path.join(ev, 'baska-ad')
        shutil.copytree(os.path.dirname(KORUMA), os.path.join(kok, 'araclar'), ignore=shutil.ignore_patterns('test', '__pycache__'))
        kod = '''import importlib.machinery as m, importlib.util as u, sys
def al(ad):
    y = m.SourceFileLoader(ad, sys.argv[1] + '/araclar/' + ad); o = u.module_from_spec(u.spec_from_loader(ad, y)); y.exec_module(o); return o
for kok in ('~/baska-ad/', sys.argv[1] + '/', ''):
    assert al('koruma').GUNCEL_YOL.findall(' ' + kok + 'alanlar/spor/durum.md') == ['alanlar/spor/durum.md'], kok
    assert al('acik').ref_yalin(kok + 'gunler/2026-03-03.md:3') == 'gunler/2026-03-03.md:3', kok
assert not al('koruma').GUNCEL_YOL.findall(' ~/baska-depo/alanlar/spor/durum.md')
'''
        r = subprocess.run([sys.executable, '-B', '-c', kod, kok], capture_output=True, text=True, env={**os.environ, 'HOME': ev})
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_farkli_kancanin_ustune_yazmaz(self):
        import subprocess
        from ortak import KORUMA
        yol = os.path.join(self.a, '.git', 'hooks', 'pre-commit')
        with open(yol, 'w') as f:
            f.write('#!/araclar/sh\necho baska\n')
        r = subprocess.run([sys.executable, KORUMA, 'kur', self.a], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('dokunulmadı', r.stderr)
        self.assertEqual(oku(self.a, '.git/hooks/pre-commit'), '#!/araclar/sh\necho baska\n')

    def kur(self, koruma=KORUMA):
        return subprocess.run([sys.executable, koruma, 'kur', self.a], capture_output=True, text=True)

    def kanca(self, ad):
        return os.path.join(self.a, '.git', 'hooks', ad)

    def test_kur_kanca_degiskeninden_etkilenmez(self):
        r = subprocess.run([sys.executable, KORUMA, 'kur', self.a], capture_output=True, text=True,
                           env={**os.environ, 'VAKANUVIS_KORUMA_KANCA': '1'})
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_baska_yerden_kurulmus_kendi_kancasini_gunceller(self):
        yeni = {ad: oku(self.a, f'.git/hooks/{ad}') for ad in ('pre-commit', 'commit-msg', 'pre-push')}
        for govde in (KORUMA, '/eski yer/araclar/koruma'):
            with self.subTest(govde=govde):
                for ad in yeni:
                    yaz(self.a, f'.git/hooks/{ad}', kanca_yaz(govde, ad))
                r = self.kur()
                self.assertEqual(r.returncode, 0, r.stderr)
                for ad in yeni:
                    self.assertEqual(oku(self.a, f'.git/hooks/{ad}'), yeni[ad])
                    self.assertTrue(os.access(self.kanca(ad), os.X_OK))
        self.assertEqual(sorted(x for x in os.listdir(os.path.dirname(self.kanca('x'))) if not x.endswith('.sample')),
                         sorted(yeni))

    def test_ortak_kanca_klasorune_yazmaz(self):
        ortak = os.path.join(self.tmp, 'ortak')
        os.mkdir(ortak)
        yaz(self.tmp, 'gitconfig', f'[core]\n hooksPath = {ortak}\n')
        ortam = {**os.environ, 'GIT_CONFIG_GLOBAL': os.path.join(self.tmp, 'gitconfig')}
        r = subprocess.run([sys.executable, KORUMA, 'kur', self.a], capture_output=True, text=True, env=ortam)
        self.assertEqual(r.returncode, 1)
        self.assertIn('config core.hooksPath', r.stderr)
        self.assertEqual(os.listdir(ortak), [])
        git(self.a, 'config', 'core.hooksPath', '.git/hooks')  # yalnız bu depoya özel ayar kurulumu durdurmaz
        r = subprocess.run([sys.executable, KORUMA, 'kur', self.a], capture_output=True, text=True, env=ortam)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_elle_degistirilmis_ve_baglantili_kancaya_dokunmaz(self):
        eski = {ad: kanca_yaz(KORUMA, ad) for ad in ('pre-commit', 'commit-msg', 'pre-push')}
        eski['pre-push'] += 'echo elle eklendi\n'
        for ad, metin in eski.items():
            yaz(self.a, f'.git/hooks/{ad}', metin)
        r = self.kur()
        self.assertEqual(r.returncode, 1)
        self.assertIn('pre-push zaten var ve farklı; dokunulmadı', r.stderr)
        for ad, metin in eski.items():  # biri yabancıysa hiçbiri yazılmaz
            self.assertEqual(oku(self.a, f'.git/hooks/{ad}'), metin)
        os.remove(self.kanca('pre-push'))
        os.symlink(os.path.join(self.tmp, 'olmayan-hedef'), self.kanca('pre-push'))
        self.assertEqual(self.kur().returncode, 1)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, 'olmayan-hedef')))

    def test_govde_yoksa_ya_da_bozuksa_kanca_reddeder(self):
        araclar = os.path.join(self.tmp, 'araclar')
        os.mkdir(araclar)
        for ad in ('koruma', 'acik', '_turkce.py'):
            shutil.copy(os.path.join(os.path.dirname(KORUMA), ad), araclar)
        govde = os.path.join(araclar, 'koruma')
        self.assertEqual(self.kur(govde).returncode, 0)
        saglam = oku(araclar, 'koruma')

        def dene():
            yaz(self.a, G1, '- d · dört → w\n', 'a')
            return self.commit(self.a, [G1])
        kod, err = dene()
        self.assertEqual(kod, 0, err)

        def boz(icerik, kip=0o755):
            if icerik is None:
                os.remove(govde)
                return
            yaz(araclar, 'koruma', icerik)
            os.chmod(govde, kip)
        for ad, icerik, kip in (('çalıştırma izni yok', saglam, 0o644), ('boş', '', 0o755),
                                ('yarım', saglam[:saglam.index("if __name__ == '__main__'")], 0o755),
                                ('sözdizimi', saglam[:len(saglam) // 2] + '\n(((', 0o755),
                                ('yorumlayıcı yok', '#!/olmayan/python3\n', 0o755), ('yok', None, None)):
            with self.subTest(ad=ad):
                boz(icerik, kip)
                kod, err = dene()
                self.assertNotEqual(kod, 0, ad)
                self.assertIn('kayıt koruması çalışmadı, işlem durduruldu', err)
                self.assertIn('araclar/koruma kur <depo>', err)
                r = git(self.a, 'push', kontrol=False)  # ilk denemenin commit'i bekliyor; pre-push de reddeder
                self.assertNotEqual(r.returncode, 0)
                self.assertIn('kayıt koruması çalışmadı', r.stderr)
        boz(saglam)
        kod, err = dene()
        self.assertEqual(kod, 0, err)
        git(self.a, 'push')


if __name__ == '__main__':
    unittest.main()
