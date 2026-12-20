# Durma Problemi: Döngü Bitecek mi?

Formal Diller ve Otomata dersi ek puan ödevi · Sinem Kent · Ankara Üniversitesi, Yapay Zeka ve Veri Mühendisliği

> **Ödev:** Döngünün bitip bitmeyeceğini önceden bulan bir algoritma yaz.

Her program için bu soruyu doğru cevaplayan bir algoritma **yazılamaz**. Turing 1936'da bunun imkânsız olduğunu kanıtladı (Durma Problemi). Bu depoda:

1. Genel algoritmanın neden var olamayacağının kanıtı ([rapor.md](rapor.md), Bölüm 2),
2. Karar verilebilir alt sınıflarda doğru cevap veren, geri kalanında dürüstçe **"bilinmiyor"** diyen, Python'da yazılmış bir **kısmi analizci** bulunur.

## Analizci ne yapar?

`analiz_et(fonksiyon, *girdiler)` üç cevaptan birini verir:

| Cevap | Anlamı |
| --- | --- |
| `DURUR` | Durduğu kesin olarak gösterildi |
| `DURMAZ` | Durmadığı kesin olarak gösterildi |
| `BİLİNMİYOR` | İkisi de kanıtlanamadı |

İki yöntem kullanır:

- **Statik analiz (AST):** Sıralama fonksiyonu kalıpları (`while i < n: i += 1`, `while n > 0: n //= 2` …) ile döngünün **her girdi için** bittiğini kanıtlar; `while True` veya hiç değişmeyen koşullar gibi sonsuz döngü kalıplarını tanır.
- **Dinamik analiz (`sys.settrace`):** Programı adım adım çalıştırır. Aynı tam durum (satır + tüm değişkenler) ikinci kez görülürse program deterministik olduğundan sonsuza dek döner. Bu, LBA'larda durma probleminin karar verilebilir olmasının kanıtındaki konfigürasyon tekrarı fikridir.

## Çalıştırma

Python 3.10+ gerekir, ek paket gerekmez.

```bash
python testler.py
```

Örnek kullanım:

```python
from durma_analizcisi import analiz_et

def sayac(n):
    i = 0
    while i < n:
        i += 1
    return i

print(analiz_et(sayac, 10).rapor())
```

## Test sonuçları

15 testin 15'i beklenen sonucu verir. Testler arasında Collatz döngüsü ve küçük bir Turing makinesi simülatörü (2 durumlu Busy Beaver, çevrime giren makine, sonsuza giden makine) de vardır. Tam çıktı: [test_ciktisi.txt](test_ciktisi.txt).

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| [rapor.md](rapor.md) / [rapor.pdf](rapor.pdf) | Ödev raporu: tanım, kanıt, otomata hiyerarşisi, tasarım, sonuçlar, kaynaklar |
| [durma_analizcisi.py](durma_analizcisi.py) | Analizci |
| [testler.py](testler.py) | Test programları ve sonuç tablosu |
| [test_ciktisi.txt](test_ciktisi.txt) | Testlerin tam çıktısı |
