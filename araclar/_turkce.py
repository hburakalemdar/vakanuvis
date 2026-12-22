"""Türkçe harf katlama (araclar/acik ve araclar/ara ortak) ve ek almış kelimeleri eşleştirme (araclar/ara).

`İ→i`, `I→ı` önce elle çevrilir; Python `lower()` `İ`'yi `i̇` (i + birleşik nokta) yapar, bu yüzden
tek başına kullanılmaz. Metin önce NFC'ye getirilir (ayrık yazılmış `İ` = `I` + U+0307 de `i` olur).
"""
import functools
import re
import unicodedata

_TR = str.maketrans({'İ': 'i', 'I': 'ı'})


def katla(s):
    s = unicodedata.normalize('NFC', s).translate(_TR).lower()
    return s.replace('i̇', 'i')


# Ek kalıpları ASCII katlanmış kelimede çalışır (ç→c, ı→i …), bu yüzden kalın ve ince ünlü ayrı yazılmaz.
# İsim: (yapım eki) çoğul + iyelik + durum + ki. Fiil: çatı + olumsuz + zaman + kişi.
_ISIM = (r'(?:[cl][iu]|l[iu][kg]|s[iu]z)?(?:l[ae]r)?(?:[iu]?m|[iu]?n|s?[iu]|[iu]?[mn][iu]z)?'
         r'(?:[yn]?[iuae]|n?[dt][ae]n?|n?[iu]n|y?l[ae])?(?:ki)?')
_FIIL = (r'(?:[iu]?[ln])?(?:m[ae])?(?:[iu]yor|[dt][iu]|m[iu]s|y?[ae]c[ae][kg]|[iuae]?r|m[ae][kl]?|m[ae]s[iu])'
         r'(?:d[iu])?(?:[iu]?m|n|k|[iu]z|l[ae]r)?')
_EK = re.compile(f'(?:{_ISIM}|{_FIIL})$')
_ISIM_EKI = re.compile(f'(?:{_ISIM})$')
_UNLU = re.compile('[aeiou]')
_SERT = str.maketrans('bdg', 'ptk')  # kitab-ı → kitap, reng-i → renk
_DUSEN = re.compile(r'^([^aeiou]?[aeiou][^aeiou])[iu]([^aeiou])$')  # kayit → kayt, sehir → sehr
EN_KISA_KOK = 3
EN_UZUN_EK = 20  # harf; uzun harf ya da rakam dizisinde her yerden ek aranmasın


def _kalip(kok):
    """Kökün yumuşamadan ve ünlü düşmesinden etkilenmeyen yazımı: `kayıt` ile `kayd-ı` aynı kalıba iner."""
    return _DUSEN.sub(r'\1\2', kok[:-1] + kok[-1:].translate(_SERT))


@functools.lru_cache(maxsize=None)
def kok_adaylari(kelime):
    """{kök kalıbı: kökün harf sayısı}: kelimenin kendisi ve sonundan ek olabilecek parça atılınca kalanlar. Sözlük yok, bu
    yüzden aday."""
    adaylar = {_kalip(kelime): len(kelime)}
    for i in range(max(EN_KISA_KOK, len(kelime) - EN_UZUN_EK), len(kelime)):
        ek = _EK if i > EN_KISA_KOK else _ISIM_EKI  # `gitar` = `git` + ar, `yazar` = `yaz` + ar sayılmasın
        if _UNLU.search(kelime, 0, i) and ek.match(kelime, i):
            adaylar[_kalip(kelime[:i])] = max(i, adaylar.get(_kalip(kelime[:i]), 0))
    return adaylar


def ayni_kok(a, b, kisa=True):
    """ASCII katlanmış iki kelime aynı kökten gelebilir mi. Üç harfli ortak kök yalnız kelimelerden biri o kökün kendisiyse
    sayılır: `dişçi` = `diş`, ama `ballık` ≠ `balina`. Ünlüsü düşen kök (`izin`, `izn-i`) düşmemiş boyuyla ölçülür. `kisa=False` üç harfli ortak kökü hiç saymaz: `turşu` = `tur` gibi tesadüfler oradan gelir."""
    ka, kb = kok_adaylari(a), kok_adaylari(b)
    return a == b or any(max(ka[k], kb[k]) > EN_KISA_KOK or kisa and k in (_kalip(a), _kalip(b))
                         for k in ka.keys() & kb.keys())
