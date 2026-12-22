"""kur testleri: kurulumun sağlam bittiği ve engel varken hiçbir şey bırakmadığı durumlar.

Koşmak: python3 -m unittest discover araclar/test/kur
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import DEPO, git, oku, yaz  # noqa: E402

KIMLIK = '[user]\n name = Test\n email = test@example.invalid\n'
KANCALAR = ['commit-msg', 'pre-commit', 'pre-push']


class Kur(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix='kur-test-'))
        self.hedef = os.path.join(self.tmp, 'kayit')
        self.ayar = os.path.join(self.tmp, 'gitconfig')
        yaz(self.tmp, 'gitconfig', KIMLIK)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def kur(self, *argv):
        ortam = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        r = subprocess.run([sys.executable, os.path.join(DEPO, 'kur'), *argv], capture_output=True, text=True,
                           env={**ortam, 'GIT_CONFIG_GLOBAL': self.ayar, 'GIT_CONFIG_NOSYSTEM': '1'})
        return r.returncode, r.stdout + r.stderr

    def kancalar(self, klasor):
        return sorted(x for x in os.listdir(klasor) if not x.endswith('.sample'))

    def test_kurulum_temiz_biter(self):
        for ek in ((), ('--ornek',)):
            with self.subTest(ek=ek):
                hedef = self.hedef + ''.join(ek)
                kod, cikti = self.kur(hedef, *ek)
                self.assertEqual(kod, 0, cikti)
                self.assertEqual(git(hedef, 'status', '--short').stdout, '')
                self.assertEqual(self.kancalar(os.path.join(hedef, '.git', 'hooks')), KANCALAR)
                self.assertNotIn('{KOK}', oku(hedef, 'BASLANGIC.md') + oku(hedef, 'KURALLAR.md'))

    def test_kimlik_yoksa_hicbir_sey_birakmaz(self):
        yaz(self.tmp, 'gitconfig', '[user]\n useConfigOnly = true\n')
        kod, cikti = self.kur(self.hedef)
        self.assertEqual(kod, 1, cikti)
        self.assertIn('git config --global user.email', cikti)
        self.assertFalse(os.path.exists(self.hedef))

    def test_ortak_kanca_klasorune_yazmaz(self):
        ortak = os.path.join(self.tmp, 'ortak')
        os.mkdir(ortak)
        yaz(self.tmp, 'gitconfig', KIMLIK + f'[core]\n hooksPath = {ortak}\n')
        kod, cikti = self.kur(self.hedef)
        self.assertEqual(kod, 1, cikti)
        self.assertIn('--ayri-kanca', cikti)
        self.assertFalse(os.path.exists(self.hedef))
        kod, cikti = self.kur(self.hedef, '--ayri-kanca')
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(self.kancalar(os.path.join(self.hedef, '.git', 'hooks')), KANCALAR)
        self.assertEqual(os.listdir(ortak), [])
        kod, cikti = self.kur('--guncelle', self.hedef)  # deponun kendi ayarı var: ortak ayar güncellemeyi durdurmaz
        self.assertEqual(kod, 0, cikti)

    def test_dolu_klasore_dokunmaz(self):
        yaz(self.hedef, 'not.md', 'benim\n')
        kod, cikti = self.kur(self.hedef)
        self.assertEqual(kod, 1, cikti)
        self.assertEqual(os.listdir(self.hedef), ['not.md'])

    def test_yarida_kalan_kurulum_kaldirilir(self):
        yaz(self.tmp, 'gitconfig', KIMLIK + '[commit]\n gpgsign = true\n[gpg]\n program = /olmayan/gpg\n')
        kod, cikti = self.kur(self.hedef)
        self.assertEqual(kod, 1, cikti)
        self.assertIn('git commit yapılamadı', cikti)
        self.assertFalse(os.path.exists(self.hedef))

    def test_bosluklu_klasorde_yol_kacirilir(self):
        hedef = os.path.join(self.tmp, 'kayıt klasörü')
        kod, cikti = self.kur(hedef)
        self.assertEqual(kod, 0, cikti)
        self.assertIn('@' + hedef.replace(' ', '\\ ') + '/BASLANGIC.md', cikti)

    def test_guncelle_yalniz_araclari_degistirir(self):
        self.kur(self.hedef)
        for k, d in (('user.name', 'Test'), ('user.email', 'test@example.invalid')):
            git(self.hedef, 'config', k, d)
        yaz(self.hedef, 'araclar/ara', '# eski sürüm\n')
        yaz(self.hedef, 'KURALLAR.md', '- kendi kuralım\n', 'a')
        git(self.hedef, 'commit', '-q', '-am', 'eski sürüm')
        yaz(self.hedef, 'profil.md', '- yarım iş\n', 'a')
        os.remove(os.path.join(self.hedef, '.git', 'hooks', 'pre-push'))
        kod, cikti = self.kur('--guncelle', self.hedef)
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(oku(self.hedef, 'araclar/ara'), oku(DEPO, 'araclar/ara'))
        self.assertEqual(git(self.hedef, 'show', '--name-only', '--format=', 'HEAD').stdout.split(), ['araclar/ara'])
        self.assertIn('- kendi kuralım', oku(self.hedef, 'KURALLAR.md'))
        self.assertIn(' M profil.md', git(self.hedef, 'status', '--short').stdout)
        self.assertEqual(self.kancalar(os.path.join(self.hedef, '.git', 'hooks')), KANCALAR)
        self.assertIn('zaten güncel', self.kur('--guncelle', self.hedef)[1])
        self.assertEqual(self.kur('--guncelle', self.tmp)[0], 1)


if __name__ == '__main__':
    unittest.main()
