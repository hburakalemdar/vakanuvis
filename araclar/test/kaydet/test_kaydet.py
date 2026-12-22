"""araclar/kaydet testleri. Örnek kaydın geçici klonunda koşar.

Koşmak: python3 -m unittest discover araclar/test/kaydet
"""
import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import BUGUN, KayitKlonu, git, oku, yaz  # noqa: E402

G1, G2 = 'gunler/2031-01-01.md', 'gunler/2031-01-02.md'
DURUM = 'alanlar/deneme/durum.md'
ASIL_G1 = ['# 2031-01-01', '- a · bir → x', '- b · iki → y', '- c · üç → z']


class Kaydet(KayitKlonu):
    def test_uzak_depo_yokken_degisiklik_de_yoksa_hata_vermez(self):
        git(self.a, 'remote', 'remove', 'origin')
        kod, cikti = self.kaydet(self.a, [G1], 'boş')
        self.assertEqual(kod, 0, cikti)
        self.assertNotIn('commit yerelde', cikti)
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        kod, cikti = self.kaydet(self.a, [G1], 'dolu')
        self.assertEqual(kod, 4, cikti)
        self.assertIn('commit yerelde', cikti)

    def test_yalniz_verilen_yollar(self):
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        yaz(self.a, G2, '- başka oturumun yarım işi\n', 'a')
        yaz(self.a, 'yeni-izlenmeyen.md', 'başka oturumun dosyası\n')
        kod, cikti = self.kaydet(self.a, [G1], 'gün: dört')
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(git(self.a, 'show', '--name-only', '--format=', 'HEAD').stdout.strip(), G1)
        self.assertEqual(self.gonderilmemis(self.a), '')
        self.assertIn('- d · dört → w', self.uzaktaki(G1))
        self.assertNotIn('yarım işi', self.uzaktaki(G2))
        # başka oturumun değişikliği yerinde, commit edilmemiş
        self.assertIn('yarım işi', oku(self.a, G2))
        durum = git(self.a, 'status', '--short').stdout
        self.assertIn(f' M {G2}', durum)
        self.assertIn('?? yeni-izlenmeyen.md', durum)

    def test_tam_yol_ve_kayit_disi_yol(self):
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        kod, cikti = self.kaydet(self.a, [os.path.join(self.a, G1)], 'tam yol')
        self.assertEqual(kod, 0, cikti)
        kod, cikti = self.kaydet(self.a, ['/etc/hosts'], 'dışarı')
        self.assertEqual(kod, 2)
        self.assertIn('kayıt klasörünün dışında', cikti)
        self.assertEqual(self.kaydet(self.a, [G1], '')[0], 2)

    def test_degisiklik_yoksa_commit_atmaz(self):
        once = git(self.a, 'rev-parse', 'HEAD').stdout
        kod, cikti = self.kaydet(self.a, [G1], 'boş')
        self.assertEqual(kod, 0, cikti)
        self.assertIn('değişiklik yok', cikti)
        self.assertEqual(git(self.a, 'rev-parse', 'HEAD').stdout, once)

    def test_m1b_iki_klon_ayni_gun_dosyasi(self):
        """iki klon aynı gün dosyasının sonuna ekler; ikisi de kaydeder. Hiçbir satır kaybolmaz."""
        b = self.klon('b')
        yaz(self.a, G1, '- a-oturumu · birinci satır → x\n- a-oturumu · ikinci satır → x\n', 'a')
        yaz(b, G1, '- b-oturumu · kendi satırı → y\n', 'a')
        yaz(b, DURUM, '- b oturumunun commit etmediği değişiklik\n', 'a')  # autostash'ten sağ çıkmalı
        kod, cikti = self.kaydet(self.a, [G1], 'a: iki satır')
        self.assertEqual(kod, 0, cikti)
        if os.path.exists(self.iz):
            os.remove(self.iz)
        kod, cikti = self.kaydet(b, [G1], 'b: bir satır')
        self.assertEqual(kod, 0, cikti)
        son = self.uzaktaki(G1).split('\n')
        self.assertEqual(son, ASIL_G1 + ['- a-oturumu · birinci satır → x', '- a-oturumu · ikinci satır → x',
                                         '- b-oturumu · kendi satırı → y', ''])
        self.assertEqual(self.gonderilmemis(b), '')
        self.assertIn('commit etmediği değişiklik', oku(b, DURUM))
        self.assertEqual(git(b, 'stash', 'list').stdout, '')
        # rebase sırasında hangi kancalar çalıştı: yalnız pre-push beklenir
        iz = oku(self.tmp, 'iz.txt').split()
        self.assertEqual(iz, ['pre-commit', 'commit-msg', 'pre-push'])  # rebase sırasında hiçbir kanca çağrılmadı

    def test_iki_taraf_yeni_dosya_acti_baslik_tek_kalir(self):
        b = self.klon('b')
        yeni = 'gunler/2031-05-01.md'
        yaz(self.a, yeni, '# 2031-05-01\n- a · a satırı → x\n')
        yaz(b, yeni, '# 2031-05-01\n- b · b satırı → y\n')
        self.assertEqual(self.kaydet(self.a, [yeni], 'a')[0], 0)
        kod, cikti = self.kaydet(b, [yeni], 'b')
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(self.uzaktaki(yeni), '# 2031-05-01\n- a · a satırı → x\n- b · b satırı → y\n')

    def test_baslik_yalniz_bizde_ise_ortaya_dusmez(self):
        b = self.klon('b')
        yeni = 'gunler/2031-05-02.md'
        yaz(self.a, yeni, '- a · başlıksız açtı → x\n')
        yaz(b, yeni, '# 2031-05-02\n- b · başlıklı açtı → y\n')
        self.assertEqual(self.kaydet(self.a, [yeni], 'a')[0], 0)
        kod, cikti = self.kaydet(b, [yeni], 'b')
        self.assertEqual(kod, 0, cikti)
        self.assertIn('başlık satırı', cikti)
        self.assertEqual(self.uzaktaki(yeni), '- a · başlıksız açtı → x\n- b · başlıklı açtı → y\n')

    def test_ortak_baslayan_eklemelerde_betik_satir_atmaz(self):
        b = self.klon('b')
        yol = 'alanlar/deneme/kayit/olcum.md'
        yaz(self.a, yol, '- 2031-01-03 · kahve · 85\n- 2031-01-03 · a oturumu\n', 'a')
        yaz(b, yol, '- 2031-01-03 · kahve · 85\n- 2031-01-03 · b oturumu\n', 'a')
        self.assertEqual(self.kaydet(self.a, [yol], 'a')[0], 0)
        kod, cikti = self.kaydet(b, [yol], 'b')
        self.assertEqual(kod, 0, cikti)
        son = self.uzaktaki(yol)
        self.assertEqual(son.count('- 2031-01-03 · kahve · 85'), 2)  # çakışmayı betik çözdü: iki tarafın satırı da durur
        self.assertIn('a oturumu', son)
        self.assertIn('b oturumu', son)

    def test_bilinen_sinir_birebir_ayni_ekleme_gitte_tek_satir(self):
        # İki taraf dosyaya BİREBİR aynı eklemeyi yaparsa git bunu çakışma saymaz ve tek satır bırakır; betik devreye girmez.
        b = self.klon('b')
        yol = 'alanlar/deneme/kayit/olcum.md'
        yaz(self.a, yol, '- 2031-01-03 · kahve · 85\n', 'a')
        yaz(b, yol, '- 2031-01-03 · kahve · 85\n', 'a')
        self.assertEqual(self.kaydet(self.a, [yol], 'a')[0], 0)
        kod, cikti = self.kaydet(b, [yol], 'b')
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(self.uzaktaki(yol).count('- 2031-01-03 · kahve · 85'), 1)

    def test_cakismada_kayan_satir_atfi_duzeltilir(self):
        yaz(self.a, G1, '- plan 2031-01-05 · spor · koşu\n', 'a')
        self.assertEqual(self.kaydet(self.a, [G1], 'plan')[0], 0)
        b = self.klon('b')
        yaz(self.a, G1, '- a-oturumu · araya giren satır → x\n', 'a')
        self.assertEqual(self.kaydet(self.a, [G1], 'a')[0], 0)
        # b kendi 6. satırına plan, 7. satırına o plana atıf yazıyor; uzaktan 1 satır gelince ikisi de 1 kayar
        yaz(b, G1, f'- plan 2031-02-01 · spor · koşu\n- sonuç · {G1}:5 · plan 2031-01-05 spor · ertelendi → {G1}:6\n', 'a')
        kod, cikti = self.kaydet(b, [G1], 'b')
        self.assertEqual(kod, 0, cikti)
        self.assertIn('1 satır aşağı kaydı', cikti)
        son = self.uzaktaki(G1).split('\n')
        self.assertEqual(son[6], '- plan 2031-02-01 · spor · koşu')
        self.assertEqual(son[7], f'- sonuç · {G1}:5 · plan 2031-01-05 spor · ertelendi → {G1}:7')

    def test_klonda_kanca_yoksa_kurulur_ve_ezme_reddedilir(self):
        c = os.path.join(self.tmp, 'c')
        git(self.tmp, 'clone', '-q', self.uzak, c)  # `koruma kur` çağrılmadı: yeni bilgisayardaki klon
        self._kimlik(c)
        yaz(c, G1, '# 2031-01-01\n- robot · ezdi → x\n')
        kod, cikti = self.kaydet(c, [G1], 'ezme')
        self.assertEqual(kod, 1, cikti)
        self.assertIn('koruma kancaları eksikti, kuruldu', cikti)
        self.assertIn(f'eklemeli dosya: {G1}', cikti)
        self.assertNotIn('ezdi', self.uzaktaki(G1))

    def test_kanca_kurulamiyorsa_kayit_durur(self):
        for hazirla in (lambda: yaz(self.a, '.git/hooks/pre-commit', '#!/bin/sh\necho baska\n'),
                        lambda: git(self.a, 'config', 'core.hooksPath', '/dev/null')):
            hazirla()
            yaz(self.a, G1, '- d · dört → w\n', 'a')
            kod, cikti = self.kaydet(self.a, [G1], 'x')
            self.assertEqual(kod, 1, cikti)
            self.assertIn('kayıt yapılmadı', cikti)
            self.assertNotIn('Traceback', cikti)
            self.assertNotIn('- d · dört', self.uzaktaki(G1))
        self.assertIn('echo baska', oku(self.a, '.git/hooks/pre-commit'))

    def test_reddedilen_commit_indekste_kalmaz(self):
        yaz(self.a, G1, '# 2031-01-01\n- robot · ezdi → x\n')
        self.assertEqual(self.kaydet(self.a, [G1], 'ezme')[0], 1)
        self.assertEqual(git(self.a, 'diff', '--cached', '--name-only').stdout, '')
        self.assertIn('ezdi', oku(self.a, G1))

    def test_klasor_ve_desen_kabul_edilmez(self):
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        yaz(self.a, G2, '- başka oturumun yarım işi\n', 'a')
        for yol in ('gunler', '.', self.a):
            kod, cikti = self.kaydet(self.a, [yol], 'x')
            self.assertEqual(kod, 2, cikti)
        kod, cikti = self.kaydet(self.a, ['gunler/2031-01-0*.md'], 'desen')
        self.assertNotEqual(kod, 0, cikti)
        self.assertEqual(self.gonderilmemis(self.a), '')
        self.assertIn('yarım işi', oku(self.a, G2))
        self.assertIn(f' M {G2}', git(self.a, 'status', '--short').stdout)

    def test_birden_cok_m_birlesir(self):
        bugun = f'gunler/{BUGUN}.md'
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        yaz(self.a, bugun, '- düzeltme · b satırı silindi (Kullanıcı istedi)\n', 'a')
        r = __import__('subprocess').run([sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__)))), 'kaydet'), G1, bugun, '-m', 'Kullanıcı istedi: b silinsin', '-m', 'ayrıntı',
            '--kok', self.a], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(git(self.a, 'log', '-1', '--format=%B').stdout.strip(), 'Kullanıcı istedi: b silinsin\n\nayrıntı')

    def test_autostash_cakismasi_bildirilir(self):
        b = self.klon('b')
        yaz(self.a, DURUM, 'Güncelleme: 2031-01-05\n- şu an: a değiştirdi\n')
        self.assertEqual(self.kaydet(self.a, [DURUM], 'a')[0], 0)
        yaz(b, DURUM, 'Güncelleme: 2031-01-06\n- şu an: başka oturumun commit etmediği değişiklik\n')
        yaz(b, G1, '- d · dört → w\n', 'a')
        kod, cikti = self.kaydet(b, [G1], 'b')
        self.assertEqual(kod, 5, cikti)
        self.assertIn("stash'te duruyor", cikti)
        self.assertEqual(self.gonderilmemis(b), '')
        self.assertIn('- d · dört → w', self.uzaktaki(G1))
        self.assertIn('commit etmediği değişiklik', git(b, 'stash', 'show', '-p', 'stash@{0}').stdout)
        # çakışmalı dosya bu hâliyle kaydedilemez: işaretler uzağa gitmez
        kod, cikti = self.kaydet(b, [DURUM], 'yanlışlıkla')
        self.assertNotEqual(kod, 0, cikti)
        self.assertNotIn('<<<<<<<', self.uzaktaki(DURUM))
        self.assertEqual(self.gonderilmemis(b), '')

    def test_yarim_merge_varsa_dokunmaz(self):
        yaz(self.a, '.git/MERGE_HEAD', git(self.a, 'rev-parse', 'HEAD').stdout)
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        kod, cikti = self.kaydet(self.a, [G1], 'x')
        self.assertEqual(kod, 3)
        self.assertIn('yarım kalmış merge', cikti)
        os.remove(os.path.join(self.a, '.git', 'MERGE_HEAD'))

    def test_eklemeli_olmayan_cakismada_durur(self):
        b = self.klon('b')
        yaz(self.a, DURUM, 'Güncelleme: 2031-01-05\n- şu an: a değiştirdi\n')
        yaz(b, DURUM, 'Güncelleme: 2031-01-06\n- şu an: b değiştirdi\n')
        self.assertEqual(self.kaydet(self.a, [DURUM], 'a')[0], 0)
        kod, cikti = self.kaydet(b, [DURUM], 'b')
        self.assertEqual(kod, 3, cikti)
        self.assertIn('rebase --abort yapıldı', cikti)
        self.assertIn('Commit yerelde duruyor', cikti)
        self.assertFalse(os.path.isdir(os.path.join(b, '.git', 'rebase-merge')))
        self.assertIn('b değiştirdi', oku(b, DURUM))
        self.assertNotEqual(self.gonderilmemis(b), '')
        self.assertIn('a değiştirdi', self.uzaktaki(DURUM))

    def test_kanca_reddini_oldugu_gibi_gosterir(self):
        once = git(self.a, 'rev-parse', 'HEAD').stdout
        yaz(self.a, G1, '# 2031-01-01\n- robot · ezdi → x\n')
        kod, cikti = self.kaydet(self.a, [G1], 'ezme')
        self.assertEqual(kod, 1, cikti)
        self.assertIn(f"eklemeli dosya: {G1} içinde silinen/araya eklenen satır var. --no-verify kullanma, kullanıcıya bildir.",
                      cikti)
        self.assertEqual(git(self.a, 'rev-parse', 'HEAD').stdout, once)
        self.assertIn('- b · iki → y', self.uzaktaki(G1))

    def test_kullanici_istedi_mesaji_kancaya_ulasir(self):
        bugun = f'gunler/{BUGUN}.md'
        yaz(self.a, G1, '# 2031-01-01\n- a · bir → x\n- c · üç → z\n')
        yaz(self.a, bugun, '- düzeltme · b satırı silindi (Kullanıcı istedi)\n', 'a')
        kod, cikti = self.kaydet(self.a, [G1, bugun], 'Kullanıcı istedi: b satırı silinsin')
        self.assertEqual(kod, 0, cikti)
        self.assertNotIn('- b · iki → y', self.uzaktaki(G1))

    def test_push_duserse_sonraki_cagri_gonderir(self):
        sakli = self.uzak + '.yok'
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        os.rename(self.uzak, sakli)  # ağ yok
        kod, cikti = self.kaydet(self.a, [G1], 'birinci')
        self.assertEqual(kod, 4, cikti)
        self.assertIn('commit yerelde', cikti)
        self.assertNotEqual(self.gonderilmemis(self.a), '')
        os.rename(sakli, self.uzak)
        yaz(self.a, G2, '- e · beş → v\n', 'a')
        kod, cikti = self.kaydet(self.a, [G2], 'ikinci')
        self.assertEqual(kod, 0, cikti)
        self.assertIn('gönderilmemiş commit var', cikti)
        self.assertEqual(self.gonderilmemis(self.a), '')
        self.assertIn('- d · dört → w', self.uzaktaki(G1))
        self.assertIn('- e · beş → v', self.uzaktaki(G2))

    def test_kancasiz_ihlal_pushta_durur_ve_bildirilir(self):
        yaz(self.a, G1, '# 2031-01-01\n- robot · ezdi → x\n')
        git(self.a, 'commit', '-q', '--no-verify', '-m', 'ezme', '--', G1)
        yaz(self.a, G2, '- e · beş → v\n', 'a')
        kod, cikti = self.kaydet(self.a, [G2], 'sonraki')
        self.assertEqual(kod, 4, cikti)
        self.assertIn('eklemeli dosya: ' + G1, cikti)
        self.assertIn('- b · iki → y', self.uzaktaki(G1))

    def test_yarim_rebase_varsa_dokunmaz(self):
        os.makedirs(os.path.join(self.a, '.git', 'rebase-merge'))
        yaz(self.a, G1, '- d · dört → w\n', 'a')
        kod, cikti = self.kaydet(self.a, [G1], 'x')
        self.assertEqual(kod, 3)
        self.assertIn('yarım kalmış bir rebase', cikti)
        shutil.rmtree(os.path.join(self.a, '.git', 'rebase-merge'))


if __name__ == '__main__':
    unittest.main()
