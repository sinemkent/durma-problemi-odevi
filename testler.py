"""
testler.py - Durma analizcisinin test/demo örnekleri.
Çalıştırmak için:  python testler.py
"""
from durma_analizcisi import analiz_et, DURUR, DURMAZ, BILINMIYOR


# ---------------- Örnek programlar ----------------

def sayac(n):
    i = 0
    while i < n:
        i += 1
    return i


def geri_sayim(n):
    while n > 0:
        n -= 3
    return n


def ikiye_bol(n):
    adim = 0
    while n > 0:
        n //= 2
    return n


def for_toplam(n):
    s = 0
    for i in range(n):
        s += i
    return s


def sonsuz():
    x = 0
    while True:
        pass


def degismeyen_kosul(i):
    toplam = 0
    while i < 10:
        toplam += i
    return toplam


def dongusel_kalan(x):
    # x -> (x*x + 1) mod 10 ; bu dizi 3 değerine hiç ulaşmaz (x=3 hariç)
    while x != 3:
        x = (x * x + 1) % 10
    return x


def tek_cift(x):
    while x != 0:
        x -= 2
    return x


def collatz(n):
    adim = 0
    while n != 1:
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
        adim += 1
    return adim


def turing_makinesi(kurallar, bant, durum="A"):
    """Tek bantlı Turing makinesi simülatörü.
    kurallar[(durum, sembol)] = (yazılacak, yön(-1/+1), yeni_durum); 'H' = dur."""
    bant = dict(enumerate(bant))
    kafa = 0
    while durum != "H":
        sembol = bant.get(kafa, 0)
        yaz, yon, durum = kurallar[(durum, sembol)]
        bant[kafa] = yaz
        kafa += yon
    return sum(bant.values())


# 2 durumlu "Busy Beaver": durur, banta 4 tane 1 yazar
BB2 = {("A", 0): (1, +1, "B"), ("A", 1): (1, -1, "B"),
       ("B", 0): (1, -1, "A"), ("B", 1): (1, +1, "H")}
# İki hücre arasında sonsuza dek gidip gelen makine (sonlu konfigürasyon çevrimi)
GIDIP_GELEN = {("A", 0): (0, +1, "B"), ("B", 0): (0, -1, "A")}
# Sonsuza kadar sağa giden makine (konfigürasyonlar hiç tekrar etmez)
SAGA_KACAN = {("A", 0): (1, +1, "A")}


# ---------------- Testler ----------------
# (fonksiyon, girdiler, beklenen sonuç, açıklama)
TESTLER = [
    (sayac, (10,), DURUR, "Klasik sayaç; sıralama fonksiyonu n - i"),
    (geri_sayim, (100,), DURUR, "Azalan sayaç; sıralama fonksiyonu n - 0"),
    (ikiye_bol, (10**9,), DURUR, "Tamsayı bölme; n kesin azalır"),
    (for_toplam, (50,), DURUR, "range üzerinde for döngüsü"),
    (sonsuz, (), DURMAZ, "while True, çıkış yok"),
    (degismeyen_kosul, (3,), DURMAZ, "Koşul değişkeni i hiç değişmiyor"),
    (degismeyen_kosul, (20,), DURUR, "Aynı fonksiyon, döngüye hiç girilmiyor"),
    (dongusel_kalan, (0,), DURMAZ, "Değerler 0,1,2,5,6,7,0... çevrimine giriyor"),
    (dongusel_kalan, (3,), DURUR, "Başlangıçta koşul yanlış"),
    (tek_cift, (6,), DURUR, "Çift sayıdan 2'şer azalarak 0'a ulaşır"),
    (tek_cift, (7,), BILINMIYOR, "Gerçekte durmaz ama durum hiç tekrar etmez: "
                                 "analizcinin sınırı"),
    (collatz, (27,), DURUR, "Collatz, n=27 (111 adımda 1'e ulaşır)"),
    (turing_makinesi, (BB2, []), DURUR, "2 durumlu Busy Beaver TM"),
    (turing_makinesi, (GIDIP_GELEN, []), DURMAZ, "Konfigürasyon tekrarı olan TM"),
    (turing_makinesi, (SAGA_KACAN, []), BILINMIYOR, "Bant sonsuza büyüyor: "
                                                   "Durma Probleminin özü"),
]


def main():
    gecen = 0
    ozet = []
    for fonk, girdi, beklenen, aciklama in TESTLER:
        s = analiz_et(fonk, *girdi, max_adim=50_000)
        tamam = s.karar == beklenen
        gecen += tamam
        print(s.rapor())
        print(f"  Beklenen: {beklenen}  ->  {'GEÇTİ' if tamam else 'KALDI'}  ({aciklama})\n")
        g = ", ".join("..." if isinstance(a, dict) else repr(a) for a in girdi)
        ozet.append((f"{fonk.__name__}({g})", s.karar,
                     "EVET" if s.statik.tum_girdiler_icin_durur else "HAYIR",
                     "GEÇTİ" if tamam else "KALDI"))

    print("=" * 78)
    print(f"{'Program':<32}{'Sonuç':<14}{'Her girdi için durur?':<24}{'Test'}")
    print("-" * 78)
    for p, k, h, t in ozet:
        print(f"{p:<32}{k:<14}{h:<24}{t}")
    print("-" * 78)
    print(f"{gecen}/{len(TESTLER)} test geçti.")


if __name__ == "__main__":
    main()
