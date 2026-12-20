"""
durma_analizcisi.py
===================
Otomata Teorisi - Ek Puan Ödevi
"Döngünün bitip bitmeyeceğini önceden bulan bir algoritma"

ÖNEMLİ NOT
----------
Turing (1936) her program için bu soruyu doğru cevaplayan bir algoritmanın
OLAMAYACAĞINI kanıtlamıştır (Durma Problemi). Bu yüzden bu modül genel bir
çözüm iddia etmez. Üç değerli bir KISMİ karar prosedürüdür:

    DURUR       -> kesin olarak durduğu gösterildi
    DURMAZ      -> kesin olarak durmadığı gösterildi
    BİLİNMİYOR  -> ne biri ne diğeri kanıtlanabildi

"DURUR" veya "DURMAZ" cevabı verildiğinde bu cevap (aşağıdaki varsayımlar
altında) her zaman doğrudur. Analizci emin olmadığında tahmin yürütmez,
"BİLİNMİYOR" der.

İki aşama kullanılır:

1) STATİK ANALİZ (kodu çalıştırmadan, AST üzerinde):
   - Sıralama fonksiyonu (ranking function / variant) kalıpları:
       while i < n:  i += c   (c > 0 sabit, n döngüde değişmiyor)
       while n > k:  n -= c   (c > 0 sabit)
       while n > 0:  n //= c  (c >= 2 tamsayı sabit)
     Her adımda kesin azalan ve alttan sınırlı bir nicelik varsa döngü biter.
   - for i in range(...) döngüleri: range nesnesi başta sabitlenir -> biter.
   - while True / sabit doğru koşul + çıkış ifadesi yok -> girilirse bitmez.
   - Koşuldaki değişkenler döngü içinde hiç değişmiyorsa -> girilirse bitmez.

2) DİNAMİK ANALİZ (verilen girdiyle, adım adım izleyerek):
   - Program adım sınırı içinde biterse -> DURUR.
   - Aynı TAM DURUM (satır + tüm yerel değişkenler) ikinci kez görülürse
     deterministik program aynı yolu sonsuza dek tekrarlar -> DURMAZ.
     (Bu, LBA'larda durma probleminin karar verilebilir olmasının
     kanıtındaki "konfigürasyon tekrarı" fikrinin aynısıdır.)
   - Adım sınırı aşılırsa -> BİLİNMİYOR.

VARSAYIMLAR (raporda da belirtilmiştir)
---------------------------------------
- Analiz edilen fonksiyon deterministiktir: rastgelelik, saat, dosya/ağ
  girdisi kullanmaz.
- Global değişkenleri değiştirmez; durumu yalnızca yerel değişkenlerindedir.
- Statik kalıplarda sayaç değişkenleri sayıdır (// kalıbında tamsayı).
- Durumlar bellekte 128 bitlik özet (hash) olarak saklanır; çakışma
  olasılığı ~2^-128'dir.
- Durum tekrarı yalnızca, gizli durum taşımayan noktalarda (bir for/with
  bloğunun içinde olmayan while döngülerinin başında) ve özyineleme yokken
  kontrol edilir. Böylece Python'un görünmeyen iterator/yığın durumu
  yüzünden yanlış "DURMAZ" denmez.
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import sys
import textwrap
from dataclasses import dataclass, field

DURUR = "DURUR"
DURMAZ = "DURMAZ"
BILINMIYOR = "BİLİNMİYOR"
HATA = "HATA İLE DURDU"

# Statik döngü kararları
D_DURUR = "DURUR"                      # her girdi için biter
D_DURMAZ_GIRILIRSE = "GİRİLİRSE DURMAZ"  # döngüye bir kez girilirse asla bitmez
D_BILINMIYOR = "BİLİNMİYOR"

# Sonlandığını varsaydığımız yerleşik fonksiyonlar
GUVENLI_YERLESIKLER = {
    "len", "abs", "min", "max", "int", "float", "str", "bool", "range",
    "print", "sum", "round", "divmod", "pow", "sorted", "list", "tuple",
    "dict", "set", "isinstance", "enumerate", "zip", "reversed",
}
# Listeler / sözlükler üzerinde değiştirici metotlar
DEGISTIRICI_METOTLAR = {
    "append", "extend", "insert", "pop", "remove", "clear", "sort",
    "reverse", "update", "add", "discard", "popitem", "setdefault",
}


# ---------------------------------------------------------------------------
# Yardımcılar
# ---------------------------------------------------------------------------

def _isimler(dugum: ast.AST) -> set[str]:
    """Bir ifadede okunan tüm değişken isimleri."""
    return {n.id for n in ast.walk(dugum) if isinstance(n, ast.Name)}


def _atanan_isimler(govde: list[ast.stmt]) -> set[str]:
    """Gövdede atanan, değiştirilen veya metotla mutasyona uğrayan isimler."""
    sonuc: set[str] = set()
    for stmt in govde:
        for n in ast.walk(stmt):
            if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
                sonuc.add(n.id)
            elif isinstance(n, ast.Subscript) and isinstance(n.ctx, (ast.Store, ast.Del)):
                sonuc |= _isimler(n.value)          # a[i] = ...
            elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store):
                sonuc |= _isimler(n.value)          # a.x = ...
            elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                  and n.func.attr in DEGISTIRICI_METOTLAR):
                sonuc |= _isimler(n.func.value)     # a.append(...)
            elif isinstance(n, ast.NamedExpr):
                sonuc.add(n.target.id)
    return sonuc


def _cikis_var_mi(govde: list[ast.stmt]) -> bool:
    """Döngüden çıkış sağlayabilecek break / return / raise var mı?
    (İç döngülerdeki break, dış döngüden çıkarmaz.)"""
    def tara(stmts, ic_dongude):
        for s in stmts:
            if isinstance(s, (ast.Return, ast.Raise)):
                return True
            if isinstance(s, ast.Break) and not ic_dongude:
                return True
            if isinstance(s, (ast.While, ast.For)):
                if tara(s.body, True) or tara(s.orelse, ic_dongude):
                    return True
            elif isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            else:
                for alan in ("body", "orelse", "finalbody"):
                    if tara(getattr(s, alan, []) or [], ic_dongude):
                        return True
                for h in getattr(s, "handlers", []) or []:
                    if tara(h.body, ic_dongude):
                        return True
        return False
    return tara(govde, False)


def _continue_var_mi(govde: list[ast.stmt]) -> bool:
    def tara(stmts):
        for s in stmts:
            if isinstance(s, ast.Continue):
                return True
            if isinstance(s, (ast.While, ast.For, ast.FunctionDef)):
                continue  # iç döngünün continue'su bizi ilgilendirmez
            for alan in ("body", "orelse", "finalbody"):
                if tara(getattr(s, alan, []) or []):
                    return True
            for h in getattr(s, "handlers", []) or []:
                if tara(h.body):
                    return True
        return False
    return tara(govde)


def _cagri_icerir(dugum: ast.AST, izinli=frozenset({"len", "abs"})) -> bool:
    for n in ast.walk(dugum):
        if isinstance(n, ast.Call):
            if not (isinstance(n.func, ast.Name) and n.func.id in izinli):
                return True
    return False


def _sabit_sayi(dugum: ast.AST):
    """Sayısal sabit ise değerini, değilse None döndürür (-3 gibi ifadeler dahil)."""
    if isinstance(dugum, ast.Constant) and isinstance(dugum.value, (int, float)) \
            and not isinstance(dugum.value, bool):
        return dugum.value
    if isinstance(dugum, ast.UnaryOp) and isinstance(dugum.op, ast.USub):
        v = _sabit_sayi(dugum.operand)
        return -v if v is not None else None
    return None


# ---------------------------------------------------------------------------
# 1) STATİK ANALİZ
# ---------------------------------------------------------------------------

@dataclass
class DonguKarari:
    satir: int
    tur: str            # "while" / "for"
    karar: str
    gerekce: str
    govde_ilk_satir: int


@dataclass
class StatikSonuc:
    donguler: list[DonguKarari] = field(default_factory=list)
    ozyineleme: bool = False
    bilinmeyen_cagrilar: set[str] = field(default_factory=set)
    kontrol_noktalari: set[int] = field(default_factory=set)

    @property
    def tum_girdiler_icin_durur(self) -> bool:
        return (not self.ozyineleme and not self.bilinmeyen_cagrilar
                and all(d.karar == D_DURUR for d in self.donguler))


def _siralama_fonksiyonu(dongu: ast.While) -> str | None:
    """while döngüsü için sıralama fonksiyonu bulmaya çalışır.
    Bulursa gerekçe metnini, bulamazsa None döndürür."""
    kosul = dongu.test
    if not (isinstance(kosul, ast.Compare) and len(kosul.ops) == 1):
        return None
    sol, op, sag = kosul.left, kosul.ops[0], kosul.comparators[0]

    # Biçimi "v OP e" olacak şekilde normalleştir
    ters = {ast.Lt: ast.Gt, ast.LtE: ast.GtE, ast.Gt: ast.Lt, ast.GtE: ast.LtE}
    adaylar = []
    if isinstance(sol, ast.Name):
        adaylar.append((sol.id, type(op), sag))
    if isinstance(sag, ast.Name) and type(op) in ters:
        adaylar.append((sag.id, ters[type(op)], sol))

    if _cikis_var_mi(dongu.body) or _continue_var_mi(dongu.body):
        return None  # çıkış/continue varsa basit argüman geçerli olmayabilir
    atananlar = _atanan_isimler(dongu.body)

    for v, op_t, e in adaylar:
        if v in _isimler(e) or _cagri_icerir(e):
            continue
        if _isimler(e) & atananlar:
            continue  # sınır döngü içinde değişiyor
        # v yalnızca gövdenin EN ÜST seviyesinde, KOŞULSUZ, TEK bir
        # artırımlı atamayla değişmeli (if içindeyse her turda çalışmayabilir)
        ust_seviye = [s for s in dongu.body
                      if isinstance(s, ast.AugAssign)
                      and isinstance(s.target, ast.Name) and s.target.id == v]
        if len(ust_seviye) != 1:
            continue
        aug = ust_seviye[0]
        diger_atamalar = _atanan_isimler([s for s in dongu.body if s is not aug])
        if v in diger_atamalar:
            continue
        c = _sabit_sayi(aug.value)
        if c is None:
            continue
        e_metin = ast.unparse(e)

        if op_t in (ast.Lt, ast.LtE):
            if isinstance(aug.op, ast.Add) and c > 0:
                return (f"Sıralama fonksiyonu: {e_metin} - {v}. Her turda {c} "
                        f"azalır; 0'ın altına inince koşul yanlış olur.")
            if isinstance(aug.op, ast.Sub) and c < 0:
                return (f"Sıralama fonksiyonu: {e_metin} - {v}. Her turda {-c} "
                        f"azalır.")
        if op_t in (ast.Gt, ast.GtE):
            if isinstance(aug.op, ast.Sub) and c > 0:
                return (f"Sıralama fonksiyonu: {v} - {e_metin}. Her turda {c} "
                        f"azalır; 0'ın altına inince koşul yanlış olur.")
            if isinstance(aug.op, ast.Add) and c < 0:
                return (f"Sıralama fonksiyonu: {v} - {e_metin}. Her turda {-c} "
                        f"azalır.")
            k = _sabit_sayi(e)
            if (isinstance(aug.op, ast.FloorDiv) and isinstance(c, int) and c >= 2
                    and k is not None and ((op_t is ast.Gt and k >= 0)
                                           or (op_t is ast.GtE and k >= 1))):
                return (f"Sıralama fonksiyonu: {v} (tamsayı). {v} >= 1 iken "
                        f"{v} // {c} < {v} olduğundan kesin azalır ve "
                        f"pozitif tamsayılar sonsuza kadar azalamaz.")
    return None


def statik_analiz(fonksiyon) -> StatikSonuc:
    kaynak = textwrap.dedent(inspect.getsource(fonksiyon))
    agac = ast.parse(kaynak)
    fdef = agac.body[0]
    kaydirma = fonksiyon.__code__.co_firstlineno - fdef.lineno
    sonuc = StatikSonuc()

    # Özyineleme ve bilinmeyen fonksiyon çağrıları
    for n in ast.walk(fdef):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            ad = n.func.id
            if ad == fdef.name:
                sonuc.ozyineleme = True
            elif ad not in GUVENLI_YERLESIKLER:
                sonuc.bilinmeyen_cagrilar.add(ad)

    # Döngüleri, gizli durumlu bir bloğun (for / with) içinde olup
    # olmadıklarını da bilerek dolaş
    def dolas(stmts, gizli_durum_icinde):
        for s in stmts:
            if isinstance(s, ast.While):
                sonuc.donguler.append(_while_karari(s, kaydirma))
                if not gizli_durum_icinde:
                    sonuc.kontrol_noktalari.add(s.lineno + kaydirma)
                    sonuc.kontrol_noktalari.add(s.body[0].lineno + kaydirma)
                dolas(s.body, gizli_durum_icinde)
                dolas(s.orelse, gizli_durum_icinde)
            elif isinstance(s, (ast.For, ast.AsyncFor)):
                sonuc.donguler.append(_for_karari(s, kaydirma))
                dolas(s.body, True)
                dolas(s.orelse, gizli_durum_icinde)
            elif isinstance(s, (ast.With, ast.AsyncWith)):
                dolas(s.body, True)
            elif isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            else:
                for alan in ("body", "orelse", "finalbody"):
                    dolas(getattr(s, alan, []) or [], gizli_durum_icinde)
                for h in getattr(s, "handlers", []) or []:
                    dolas(h.body, gizli_durum_icinde)
    dolas(fdef.body, False)
    return sonuc


def _while_karari(d: ast.While, kaydirma: int) -> DonguKarari:
    satir, ilk = d.lineno + kaydirma, d.body[0].lineno + kaydirma
    cikis = _cikis_var_mi(d.body)

    # (a) Sabit doğru koşul: while True / while 1
    if isinstance(d.test, ast.Constant) and d.test.value:
        if not cikis:
            return DonguKarari(satir, "while", D_DURMAZ_GIRILIRSE,
                               "Koşul sabit olarak doğru ve gövdede break/return/"
                               "raise yok.", ilk)
        return DonguKarari(satir, "while", D_BILINMIYOR,
                           "Sonsuz döngü kalıbı ama gövdede çıkış ifadesi var; "
                           "çıkışa ulaşılıp ulaşılmadığı genel olarak "
                           "karar verilemez.", ilk)

    # (b) Sıralama fonksiyonu
    gerekce = _siralama_fonksiyonu(d)
    if gerekce:
        return DonguKarari(satir, "while", D_DURUR, gerekce, ilk)

    # (c) Koşuldaki değişkenler hiç değişmiyor
    kosul_isimleri = _isimler(d.test)
    if (not cikis and not _cagri_icerir(d.test)
            and not (kosul_isimleri & _atanan_isimler(d.body))):
        return DonguKarari(satir, "while", D_DURMAZ_GIRILIRSE,
                           f"Koşuldaki değişkenler ({', '.join(sorted(kosul_isimleri)) or '-'}) "
                           f"döngü içinde hiç değişmiyor ve çıkış ifadesi yok; "
                           f"koşul bir kez doğruysa hep doğru kalır.", ilk)

    return DonguKarari(satir, "while", D_BILINMIYOR,
                       "Bilinen bir sonlanma kalıbına uymuyor.", ilk)


def _for_karari(d: ast.For, kaydirma: int) -> DonguKarari:
    satir, ilk = d.lineno + kaydirma, d.body[0].lineno + kaydirma
    it = d.iter
    if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range":
        return DonguKarari(satir, "for", D_DURUR,
                           "range(...) nesnesi döngü başında bir kez oluşturulur "
                           "ve sonlu sayıda eleman üretir.", ilk)
    if isinstance(it, ast.Name) and it.id not in _atanan_isimler(d.body):
        return DonguKarari(satir, "for", D_DURUR,
                           f"'{it.id}' döngü içinde değiştirilmiyor; sonlu bir "
                           f"koleksiyon olduğu varsayımıyla biter.", ilk)
    return DonguKarari(satir, "for", D_BILINMIYOR,
                       "Üzerinde dönülen nesnenin sonlu olduğu gösterilemedi.", ilk)


# ---------------------------------------------------------------------------
# 2) DİNAMİK ANALİZ
# ---------------------------------------------------------------------------

class _AdimSiniri(BaseException):
    """BaseException: analiz edilen koddaki 'except Exception' bunu yakalamasın."""


class _DurumTekrari(BaseException):
    def __init__(self, ilk_adim, simdiki_adim, satir):
        self.ilk_adim, self.simdiki_adim, self.satir = ilk_adim, simdiki_adim, satir


class _Dondurulemez(Exception):
    pass


def dondur(x):
    """Bir değeri, karşılaştırılabilir ve hash'lenebilir değişmez bir
    biçime çevirir (durumun 'fotoğrafı')."""
    if x is None or isinstance(x, (bool, int, float, complex, str, bytes)):
        return (type(x).__name__, x)
    if isinstance(x, (list, tuple)):
        return (type(x).__name__, tuple(dondur(e) for e in x))
    if isinstance(x, dict):
        return ("dict", tuple(sorted(((dondur(k), dondur(v)) for k, v in x.items()),
                                     key=repr)))
    if isinstance(x, (set, frozenset)):
        return ("set", tuple(sorted((dondur(e) for e in x), key=repr)))
    raise _Dondurulemez(type(x).__name__)


def _ozet(durum) -> bytes:
    """Durumun 128 bitlik özeti (BLAKE2b). Tam durumu saklamak yerine özeti
    saklamak bellek kullanımını sabit tutar; iki farklı durumun aynı özete
    sahip olma olasılığı ~2^-128 olduğundan pratikte ihmal edilebilir."""
    return hashlib.blake2b(repr(durum).encode(), digest_size=16).digest()


@dataclass
class DinamikSonuc:
    karar: str
    adim: int
    aciklama: str
    donus_degeri: object = None
    ziyaret_edilen_satirlar: set[int] = field(default_factory=set)


def dinamik_analiz(fonksiyon, girdiler, kontrol_noktalari, max_adim) -> DinamikSonuc:
    kod = fonksiyon.__code__
    gorulen: dict = {}
    ziyaret: set[int] = set()
    adim = 0
    tekrar_aktif = True

    def derinlik(frame):
        d = 0
        while frame is not None:
            if frame.f_code is kod:
                d += 1
            frame = frame.f_back
        return d

    def yerel_izleyici(frame, olay, arg):
        nonlocal adim, tekrar_aktif
        if olay == "line":
            adim += 1
            ziyaret.add(frame.f_lineno)
            if adim > max_adim:
                raise _AdimSiniri()
            if (tekrar_aktif and frame.f_lineno in kontrol_noktalari
                    and derinlik(frame) == 1):
                try:
                    durum = _ozet((frame.f_lineno, dondur(dict(frame.f_locals))))
                except _Dondurulemez:
                    tekrar_aktif = False   # durumu tam yakalayamıyoruz -> kontrol etme
                    return yerel_izleyici
                if durum in gorulen:
                    raise _DurumTekrari(gorulen[durum], adim, frame.f_lineno)
                gorulen[durum] = adim
        return yerel_izleyici

    def genel_izleyici(frame, olay, arg):
        return yerel_izleyici if frame.f_code is kod else None

    eski = sys.gettrace()
    sys.settrace(genel_izleyici)
    try:
        deger = fonksiyon(*girdiler)
    except _AdimSiniri:
        return DinamikSonuc(BILINMIYOR, max_adim,
                            f"{max_adim:,} adımda bitmedi ve hiçbir tam durum "
                            f"tekrar etmedi.", ziyaret_edilen_satirlar=ziyaret)
    except _DurumTekrari as t:
        periyot = t.simdiki_adim - t.ilk_adim
        return DinamikSonuc(DURMAZ, t.simdiki_adim,
                            f"Satır {t.satir} üzerindeki tam durum {t.ilk_adim}. adımda "
                            f"görülmüştü, {t.simdiki_adim}. adımda aynen tekrar "
                            f"etti. Program deterministik olduğundan bu "
                            f"{periyot} adımlık çevrim sonsuza dek sürer.",
                            ziyaret_edilen_satirlar=ziyaret)
    except RecursionError:
        return DinamikSonuc(HATA, adim, "Özyineleme sınırı aşıldı (RecursionError).",
                            ziyaret_edilen_satirlar=ziyaret)
    except Exception as h:  # programın kendi hatası: yine de DURMUŞTUR
        return DinamikSonuc(HATA, adim, f"{type(h).__name__}: {h}",
                            ziyaret_edilen_satirlar=ziyaret)
    finally:
        sys.settrace(eski)
    return DinamikSonuc(DURUR, adim, f"{adim} adımda normal olarak bitti.",
                        donus_degeri=deger, ziyaret_edilen_satirlar=ziyaret)


# ---------------------------------------------------------------------------
# 3) BİRLEŞTİRME
# ---------------------------------------------------------------------------

@dataclass
class AnalizSonucu:
    fonksiyon: str
    girdiler: tuple
    karar: str
    gerekce: str
    statik: StatikSonuc
    dinamik: DinamikSonuc

    def rapor(self) -> str:
        g = ", ".join(map(repr, self.girdiler))
        satirlar = [f"== {self.fonksiyon}({g}) ==",
                    f"  SONUÇ   : {self.karar}",
                    f"  Gerekçe : {self.gerekce}",
                    "  Statik analiz:"]
        for d in self.statik.donguler:
            satirlar.append(f"    - satır {d.satir} ({d.tur}): {d.karar} -> {d.gerekce}")
        if self.statik.ozyineleme:
            satirlar.append("    - özyineleme var")
        if self.statik.bilinmeyen_cagrilar:
            satirlar.append("    - bilinmeyen çağrılar: "
                            + ", ".join(sorted(self.statik.bilinmeyen_cagrilar)))
        satirlar.append(f"    => Tüm girdiler için durduğu kanıtlandı mı? "
                        f"{'EVET' if self.statik.tum_girdiler_icin_durur else 'HAYIR'}")
        satirlar.append(f"  Dinamik analiz: {self.dinamik.karar} - {self.dinamik.aciklama}")
        if self.dinamik.karar == DURUR:
            satirlar.append(f"    dönüş değeri: {self.dinamik.donus_degeri!r}")
        return "\n".join(satirlar)


def analiz_et(fonksiyon, *girdiler, max_adim: int = 100_000) -> AnalizSonucu:
    """Verilen fonksiyonun verilen girdilerle durup durmayacağını analiz eder."""
    st = statik_analiz(fonksiyon)
    dn = dinamik_analiz(fonksiyon, girdiler, st.kontrol_noktalari, max_adim)

    if dn.karar in (DURUR, HATA):
        karar, gerekce = DURUR, ("Program çalıştırıldı ve durdu"
                                 + (" (hata ile)" if dn.karar == HATA else "") + ".")
    elif dn.karar == DURMAZ:
        karar, gerekce = DURMAZ, "Tam durum tekrarı tespit edildi (çevrim)."
    else:
        # Dinamik analiz sonuç vermedi: statik bilgiyle birleştir
        girilen_sonsuz = [d for d in st.donguler
                          if d.karar == D_DURMAZ_GIRILIRSE
                          and d.govde_ilk_satir in dn.ziyaret_edilen_satirlar]
        if girilen_sonsuz:
            d = girilen_sonsuz[0]
            karar = DURMAZ
            gerekce = (f"Satır {d.satir} üzerindeki döngüye girildi ve bu döngü "
                       f"statik olarak 'girilirse durmaz' olarak sınıflandı: {d.gerekce}")
        elif st.tum_girdiler_icin_durur:
            karar = DURUR
            gerekce = ("Adım sınırına ulaşıldı ama statik analiz tüm döngülerin "
                       "bittiğini kanıtladı (sadece uzun sürüyor).")
        else:
            karar = BILINMIYOR
            gerekce = ("Ne durduğu ne de durmadığı kanıtlanabildi. Durma Problemi "
                       "karar verilemez olduğundan bu cevap kaçınılmazdır.")
    return AnalizSonucu(fonksiyon.__name__, girdiler, karar, gerekce, st, dn)
