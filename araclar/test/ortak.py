"""test/koruma ve test/kaydet için ortak kurulum: örnek kaydın geçici klonu.

Her test kendi çıplak "uzak" deposunu ve ondan klonlanan çalışma kopyalarını alır; kancalar kopyaya
`araclar/koruma kur` ile kurulur. Sabit dosyalar (2031 tarihli gün dosyaları, deneme alanı) kancadan önce eklenir.
"""
import datetime
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KORUMA = os.path.join(KOK, 'koruma')
KAYDET = os.path.join(KOK, 'kaydet')
DEPO = os.path.dirname(KOK)
BUGUN = datetime.date.today().isoformat()

SABIT = {
    'gunler/2031-01-01.md': '# 2031-01-01\n- a · bir → x\n- b · iki → y\n- c · üç → z\n',
    'gunler/2031-01-02.md': '- a · başlıksız dosya\n',
    'gunler/2031-01-03.md': 'eski biçimsiz satır\n- plan yarın bakılacak\n',
    'alanlar/deneme/degisiklikler.md': '- 2031-01-01 · ilk · neden\n- 2031-01-02 · ikinci · neden\n',
    'alanlar/deneme/kayit/olcum.md': '- 2031-01-01 · 70\n- 2031-01-02 · 71\n',
    'alanlar/deneme/durum.md': 'Güncelleme: 2031-01-01\n- şu an: deneme\n',
    'projeler/deneme-proje.md': '# deneme\n- yol: x\n',
    'deneme-defter/defter.md': '- kapsam dışı dosya\n',
}


def git(depo, *argv, kontrol=True, ortam=None, girdi=None):
    r = subprocess.run(['git', '-C', depo, *argv], capture_output=True, text=True, input=girdi,
                       env={**os.environ, **(ortam or {})})
    if kontrol and r.returncode:
        raise AssertionError(f"git {' '.join(argv)} → {r.returncode}\n{r.stdout}\n{r.stderr}")
    return r


def yaz(depo, yol, metin, kip='w'):
    tam = os.path.join(depo, yol)
    os.makedirs(os.path.dirname(tam), exist_ok=True)
    with open(tam, kip, encoding='utf-8') as f:
        f.write(metin)


def ornek_kur(hedef):
    """`kur --ornek` ile örnek kişinin kaydını geçici bir klasöre kurar."""
    kimlik = {f'GIT_{k}_{a}': d for k in ('AUTHOR', 'COMMITTER') for a, d in (('NAME', 'Test'), ('EMAIL', 'test@example.invalid'))}
    subprocess.run([sys.executable, os.path.join(DEPO, 'kur'), hedef, '--ornek'], check=True, capture_output=True,
                   env={**os.environ, **kimlik})
    return hedef


def oku(depo, yol):
    with open(os.path.join(depo, yol), encoding='utf-8') as f:
        return f.read()


class KayitKlonu(unittest.TestCase):
    """Alt sınıflar `self.a` (ve isterse `self.klon('b')`) üzerinde çalışır."""

    @classmethod
    def setUpClass(cls):
        cls.sinif_tmp = tempfile.mkdtemp(prefix='kayitlar-test-')
        cls.kaynak = os.path.join(cls.sinif_tmp, 'kaynak.git')
        ornek = ornek_kur(os.path.join(cls.sinif_tmp, 'ornek'))
        subprocess.run(['git', 'clone', '-q', '--bare', ornek, cls.kaynak], check=True, capture_output=True)
        # sabit dosyalar kaynağa bir kez, kancasız eklenir
        gecici = os.path.join(cls.sinif_tmp, 'kur')
        subprocess.run(['git', 'clone', '-q', cls.kaynak, gecici], check=True, capture_output=True)
        cls._kimlik(gecici)
        for yol, metin in SABIT.items():
            yaz(gecici, yol, metin)
        git(gecici, 'add', '--', *SABIT)
        git(gecici, 'commit', '-q', '-m', 'test: sabit dosyalar')
        git(gecici, 'push', '-q')
        git(cls.kaynak, 'gc', '-q')  # tek paket: test başına klon binlerce gevşek nesne yerine bir dosya bağlar

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(getattr(cls, 'sinif_tmp', ''), ignore_errors=True)

    @staticmethod
    def _kimlik(depo):
        git(depo, 'config', 'user.name', 'Test')
        git(depo, 'config', 'user.email', 'test@example.invalid')
        git(depo, 'config', 'commit.gpgsign', 'false')

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='kayitlar-test-')
        self.uzak = os.path.join(self.tmp, 'uzak.git')
        subprocess.run(['git', 'clone', '-q', '--bare', self.kaynak, self.uzak], check=True, capture_output=True)
        self.iz = os.path.join(self.tmp, 'iz.txt')
        self.a = self.klon('a')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def klon(self, ad):
        depo = os.path.join(self.tmp, ad)
        subprocess.run(['git', 'clone', '-q', self.uzak, depo], check=True, capture_output=True)
        self._kimlik(depo)
        r = subprocess.run([sys.executable, KORUMA, 'kur', depo], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return depo

    def commit(self, depo, yollar, mesaj='test'):
        """Kuraldaki elle adımlar: add -- yollar, commit -m … -- yollar. (kod, stderr) döner."""
        git(depo, 'add', '--', *yollar)
        r = git(depo, 'commit', '-m', mesaj, '--', *yollar, kontrol=False, ortam={'VAKANUVIS_KORUMA_IZ': self.iz})
        return r.returncode, r.stderr

    def kaydet(self, depo, yollar, mesaj='test'):
        r = subprocess.run([sys.executable, KAYDET, *yollar, '-m', mesaj, '--kok', depo], capture_output=True,
                           text=True, env={**os.environ, 'VAKANUVIS_KORUMA_IZ': self.iz})
        return r.returncode, r.stdout + r.stderr

    def uzaktaki(self, yol):
        return git(self.uzak, 'show', f'HEAD:{yol}').stdout

    def gonderilmemis(self, depo):
        return git(depo, 'log', '--oneline', '@{u}..HEAD').stdout.strip()
