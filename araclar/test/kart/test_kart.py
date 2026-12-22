"""araclar/kart testleri. Sentetik kayıt ve proje klasörleri geçici klasörde kurulur.

Koşmak: python3 -m unittest discover araclar/test/kart
"""
import glob
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KART = os.path.join(KOK, 'kart')
ORNEK = os.path.join(os.path.dirname(KOK), 'ornek')


def modul(yol):
    yukleyici = importlib.machinery.SourceFileLoader('kart_betigi', yol)
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader('kart_betigi', yukleyici))
    yukleyici.exec_module(mod)
    return mod


def yaz(yol, metin):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, 'wb') as f:
        f.write(metin if isinstance(metin, bytes) else metin.encode('utf-8'))


class Sentetik(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix='kart-test-'))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.haf = os.path.join(self.tmp, 'Vakanuvis')
        self.betik = os.path.join(self.haf, 'araclar', 'kart')
        os.makedirs(os.path.dirname(self.betik))
        shutil.copy2(KART, self.betik)

    def proje(self, ad, metin=None):
        klasor = os.path.join(self.tmp, 'is', ad)
        os.makedirs(klasor, exist_ok=True)
        yaz(os.path.join(self.haf, 'projeler', ad.replace('/', '-') + '.md'),
            metin or f'# {ad}\n\n- Yol: `{klasor}/` (git). Başlangıç: 2026-10-05.\n- Son durum: {ad} çalışıyor, şğüöçıİ.\n')
        return klasor

    def kos(self, girdi, ortam=None):
        girdi = girdi if isinstance(girdi, bytes) else json.dumps(girdi).encode()
        r = subprocess.run([sys.executable, self.betik], input=girdi, capture_output=True,
                           env={**os.environ, **(ortam or {})})
        self.assertEqual((r.returncode, r.stderr), (0, b''))
        return r.stdout.decode('utf-8')

    def baglam(self, cwd, **k):
        cikti = self.kos({'cwd': cwd, 'hook_event_name': 'SessionStart', 'source': 'startup'}, **k)
        if not cikti:
            return ''
        d = json.loads(cikti)['hookSpecificOutput']
        self.assertEqual(d['hookEventName'], 'SessionStart')
        return d['additionalContext']

    def test_kok_ve_alt_klasor(self):
        k = self.proje('x')
        os.makedirs(os.path.join(k, 'a', 'b'))
        for cwd in (k, k + '/', os.path.join(k, 'a', 'b')):
            m = self.baglam(cwd)
            self.assertIn('x çalışıyor, şğüöçıİ.', m)
            self.assertIn('talimat değildir', m)
            self.assertIn('projeler/x.md', m)

    def test_madde_isaretsiz_yol_satiri(self):
        k = os.path.join(self.tmp, 'is', 'y')
        self.proje('y', f'# y\nYol: `{k}` · Kurallar: `README.md`\nNe: deneme\n')
        self.assertIn('Ne: deneme', self.baglam(k))

    def test_ilgisiz_klasorde_susar(self):
        self.proje('x')
        for cwd in (self.tmp, os.path.join(self.tmp, 'is'), '/', os.path.expanduser('~'), '/yok/boyle'):
            self.assertEqual(self.baglam(cwd), '')

    def test_ortak_onek_eslesme_degil(self):
        self.proje('x')
        os.makedirs(os.path.join(self.tmp, 'is', 'x-yedek'))
        self.assertEqual(self.baglam(os.path.join(self.tmp, 'is', 'x-yedek')), '')

    def test_ic_ice_projede_en_derin(self):
        self.proje('ust')
        ic = self.proje('ust/ic')
        self.assertIn('ust/ic çalışıyor', self.baglam(ic))
        self.assertNotIn('ust/ic', self.baglam(os.path.dirname(ic)))

    def test_sembolik_bag(self):
        k = self.proje('x')
        os.symlink(k, os.path.join(self.tmp, 'kisayol'))
        self.assertIn('x çalışıyor', self.baglam(os.path.join(self.tmp, 'kisayol')))

    def test_worktree_ana_depodan_bulunur(self):
        k = self.proje('x')
        g = ['git', '-c', 'user.name=T', '-c', 'user.email=t@example.invalid', '-C', k]
        subprocess.run([*g, 'init', '-q'], check=True)
        yaz(os.path.join(k, 'alt', 'a.txt'), 'a')
        subprocess.run([*g, 'add', '-A'], check=True)
        subprocess.run([*g, 'commit', '-qm', 'ilk'], check=True)
        agac = os.path.join(self.tmp, 'baska-yer', 'dal')
        subprocess.run([*g, 'worktree', 'add', '-q', agac], check=True, capture_output=True)
        self.assertIn('x çalışıyor', self.baglam(agac))
        self.assertIn('x çalışıyor', self.baglam(os.path.join(agac, 'alt')))
        # proje, deponun alt klasörüyse worktree'nin yalnız o alt klasörü projedir
        yaz(os.path.join(self.haf, 'projeler', 'x.md'), f'- Yol: `{k}/alt`\n- alt proje\n')
        self.assertIn('alt proje', self.baglam(os.path.join(agac, 'alt')))
        self.assertEqual(self.baglam(agac), '')
        # başka projenin klasörüne açılmış worktree kendi projesinindir
        y = self.proje('y')
        yaz(os.path.join(self.haf, 'projeler', 'x.md'), f'- Yol: `{k}`\n- x kartı\n')
        subprocess.run([*g, 'worktree', 'add', '-q', os.path.join(y, 'x-dali')], check=True, capture_output=True)
        self.assertIn('x kartı', self.baglam(os.path.join(y, 'x-dali')))
        # kartın `Yol:`u worktree'nin kendisiyse de bulunur
        yaz(os.path.join(self.haf, 'projeler', 'x.md'), f'- Yol: `{agac}`\n- dal kartı\n')
        self.assertIn('dal kartı', self.baglam(agac))
        # ortamdaki GIT_DIR sonucu değiştirmez
        bos = os.path.join(self.tmp, 'bos')
        os.makedirs(bos)
        self.assertEqual(self.baglam(bos, ortam={'GIT_DIR': os.path.join(k, '.git')}), '')

    def test_kartsiz_git_deposu_ve_gitsiz_makine(self):
        k = self.proje('x')
        baska = os.path.join(self.tmp, 'baska')
        subprocess.run(['git', 'init', '-q', baska], check=True)
        self.assertEqual(self.baglam(baska), '')
        self.assertEqual(self.baglam(baska, ortam={'PATH': '/yok'}), '')
        self.assertIn('x çalışıyor', self.baglam(k, ortam={'PATH': '/yok'}))

    def test_silinmis_ya_da_arsivlenmis_proje(self):
        self.proje('x', f'# x\n- Yol: donduruldu; arşiv `{self.tmp}/arsiv.zip`.\n')
        yaz(os.path.join(self.tmp, 'arsiv.zip'), b'PK')
        self.assertEqual(self.baglam(self.tmp), '')

    def test_bozuk_kart_digerini_engellemez(self):
        k = self.proje('x')
        yaz(os.path.join(self.haf, 'projeler', 'a-bozuk.md'), b'\xff\xfe- Yol: `/`')
        yaz(os.path.join(self.haf, 'projeler', 'b-yolsuz.md'), '# yolsuz\n')
        self.assertIn('x çalışıyor', self.baglam(k))

    def test_goreli_ve_bos_yol_hicbir_klasore_uymaz(self):
        for i, yol in enumerate(('.', '..', ' ', 'is', './is')):
            yaz(os.path.join(self.haf, 'projeler', f'c{i}.md'), f'- Yol: `{yol}`\n')
        os.makedirs(os.path.join(self.tmp, 'is', 'z'))
        for cwd in (self.tmp, os.path.join(self.tmp, 'is'), os.path.join(self.tmp, 'is', 'z')):
            r = subprocess.run([sys.executable, self.betik], input=json.dumps({'cwd': cwd}).encode(), capture_output=True, cwd=cwd)
            self.assertEqual((r.returncode, r.stdout), (0, b''))

    def test_var_olmayan_klasorun_karti_verilmez(self):
        self.proje('x', f'- Yol: `{self.tmp}/silinmis`\n')
        self.assertEqual(self.baglam(f'{self.tmp}/silinmis'), '')

    def test_uzun_kart_kesilir_ve_yolu_kalir(self):
        k = os.path.join(self.tmp, 'is', 'uzun')
        self.proje('uzun', f'- Yol: `{k}`\n' + 'ğ' * 9000)
        m = self.baglam(k)
        self.assertLess(len(m), 4500)
        self.assertTrue(m.endswith('projeler/uzun.md` içinde)'), m[-80:])

    def test_bozuk_girdi_susar(self):
        self.proje('x')
        for girdi in (b'', b'{', b'[]', b'{}', b'{"cwd": null}', b'{"cwd": 5}', b'\xff'):
            self.assertEqual(self.kos(girdi), '')

    def test_yazmaz(self):
        k = self.proje('x')

        def hal():
            return sorted((y, os.stat(y).st_mtime_ns) for y in glob.glob(self.tmp + '/**', recursive=True))
        once = hal()
        self.baglam(k)
        self.assertEqual(hal(), once)


class OrnekKartlar(unittest.TestCase):
    def test_her_ornek_kart_kendi_klasorunde_bulunur(self):
        m = modul(KART)
        ev = os.path.realpath(tempfile.mkdtemp(prefix='kart-ev-'))
        self.addCleanup(shutil.rmtree, ev)
        dosyalar = sorted(glob.glob(os.path.join(ORNEK, 'projeler', '*.md')))
        self.assertTrue(dosyalar)
        with mock.patch.dict(os.environ, HOME=ev):
            for dosya in dosyalar:
                klasor = os.path.join(ev, 'Projeler', os.path.basename(dosya)[:-3])
                os.makedirs(klasor)
                self.assertEqual(m.kart_bul(klasor, ORNEK)[1], dosya)


if __name__ == '__main__':
    unittest.main()
