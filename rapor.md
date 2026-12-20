# Döngünün bitip bitmeyeceğini önceden bulan algoritma — Durma Problemi

Otomata Teorisi ek puan ödevi · Sinem Kent · Aralık 2026

## Özet

Her program için döngünün bitip bitmeyeceğini önceden doğru söyleyen bir algoritma yazılamaz. Bu soru, Alan Turing’in 1936’da karar verilemez olduğunu kanıtladığı **Durma Problemi**dir (Halting Problem). Bu ödevde önce bu imkânsızlık kanıtlanmış, ardından genel çözümün mümkün olmadığı kabul edilerek Python’da çalışan **üç değerli bir kısmi analizci** geliştirilmiştir. Analizci DURUR, DURMAZ veya BİLİNMİYOR cevabı verir. Kesin cevap verdiğinde (aşağıdaki varsayımlar altında) her zaman doğrudur. Emin olamadığında tahmin yürütmez. 15 test programının 15’inde beklenen sonucu vermiştir.

## Problemin tanımı

Bir Turing makinesi M ve bir girdi w verildiğinde, M’nin w üzerinde çalışırken sonunda durup durmayacağı sorulur. Biçimsel olarak dil şöyle tanımlanır:

```math
\mathrm{HALT} = \{\, \langle M, w \rangle \mid M \text{ bir Turing makinesidir ve } w \text{ girdisinde durur} \,\}
```

“Döngü biter mi?” sorusu bunun özel bir hâlidir: döngü içeren bir program, bir Turing makinesiyle simüle edilebilir. Programlama dillerinin Turing-tam olması bu yüzden önemlidir.

HALT dilinin iki özelliği vardır:

- **Tanınabilir (Turing-recognizable):** M’yi w üzerinde simüle eden bir makine, M durursa “kabul” der. M durmazsa simülasyon da sonsuza kadar sürer, ama bu tanınabilirlik için yeterlidir.
- **Karar verilebilir değil (undecidable):** Her girdide durup doğru evet/hayır cevabı veren bir makine yoktur. Kanıtı bir sonraki bölümdedir.

Bu iki özellikten şu da çıkar: HALT dilinin tümleyeni (durmayan programlar) tanınabilir bile değildir. Hem bir dil hem tümleyeni tanınabilir olsaydı, dil karar verilebilir olurdu.

## İmkânsızlık kanıtı

**Teorem.** HALT karar verilebilir değildir.

**Kanıt (çelişki ve köşegenleştirme).** Tersini varsayalım: her ⟨M, w⟩ için duran ve M, w girdisinde duruyorsa “evet”, durmuyorsa “hayır” diyen bir H makinesi olsun. H’yi kullanarak yeni bir D makinesi kuralım. D, girdi olarak bir makinenin kodu ⟨M⟩’yi alır:

1. H’yi ⟨M, ⟨M⟩⟩ girdisiyle çalıştırır. Yani “M kendi kodu üzerinde durur mu?” diye sorar.
2. H “evet” derse D sonsuz döngüye girer.
3. H “hayır” derse D hemen durur.

Şimdi D’yi kendi kodu ⟨D⟩ ile çalıştıralım:

- D, ⟨D⟩ üzerinde **duruyorsa** H “evet” der ve 2. adıma göre D sonsuz döngüye girer. Yani D durmaz. Çelişki.
- D, ⟨D⟩ üzerinde **durmuyorsa** H “hayır” der ve 3. adıma göre D hemen durur. Yani D durur. Yine çelişki.

İki durumda da çelişki çıktığına göre varsayım yanlıştır. Böyle bir H makinesi yoktur. ∎

**Aynı kanıtın kod hâli.** Kanıt herhangi bir programlama dilinde de aynen kurulabilir:

```python
def durur_mu(program, girdi):
    # Varsayım: her program için doğru cevap veren fonksiyon
    ...

def ters(program):
    if durur_mu(program, program):
        while True:      # "durur" dendiyse sonsuza dek dön
            pass
    else:
        return           # "durmaz" dendiyse hemen dur

ters(ters)  # durur_mu(ters, ters) ne cevap verirse versin yanlış olur
```

**Neden “köşegenleştirme”?** Tüm makineleri satırlara, tüm girdileri (yine makine kodlarını) sütunlara yazdığımız sonsuz bir tablo düşünelim. Hücreye M’nin o girdide durup durmadığını yazalım. D, köşegendeki her cevabı tersine çevirir: M\_i’nin ⟨M\_i⟩ üzerindeki davranışının tersini yapar. Bu yüzden D tablodaki hiçbir satırla aynı olamaz. Oysa D de bir makinedir ve tabloda bir satırı olmalıdır. Cantor’un gerçek sayıların sayılamaz olduğunu gösterdiği yöntemle aynı fikirdir.

**Analizcimiz için anlamı.** Bölüm 4’teki analizci bu kanıtla çelişmez, çünkü “her zaman cevap veren” bir H değildir. ters(ters) gibi programlarda kesin cevap veremez ve BİLİNMİYOR der. Üçüncü seçeneğin olması, kanıttaki çelişkiden kaçmanın tek dürüst yoludur.

## Otomata hiyerarşisinde durma sorusu

“Durur mu?” sorusunun cevabı makinenin belleğine bağlıdır. Bellek sonluysa soru çözülebilir. Bellek sınırsızsa çözülemez.

| Model | Bellek | Durma sorusu | Neden |
| --- | --- | --- | --- |
| DFA / NFA | Yalnızca sonlu durum | Her zaman durur | Her girdi sembolünü tam bir kez okur; n uzunluğunda girdide n adımda biter. |
| PDA (yığınlı otomat) | Sonsuz ama yalnızca üstten erişilen yığın | Karar verilebilir | Her DPDA, her girdide duran eşdeğer bir DPDA’ya dönüştürülebilir; bağlamdan bağımsız dillerde üyelik (örneğin CYK ile) karar verilebilir. |
| LBA (doğrusal sınırlı otomat) | Girdi uzunluğuyla sınırlı bant | Karar verilebilir | Konfigürasyon sayısı sonludur; bir konfigürasyon tekrar ederse makine sonsuz döngüdedir. |
| Turing makinesi | Sınırsız bant | Karar verilemez | Konfigürasyonlar sınırsız; Bölüm 2’deki kanıt. |

**LBA argümanı analizcinin temelidir.** Durum kümesi Q, bant alfabesi Γ ve girdi uzunluğu n olan bir LBA’nın farklı konfigürasyon (durum, kafa konumu, bant içeriği) sayısı en fazla şudur:

```math
|Q| \cdot n \cdot |\Gamma|^{n}
```

Makine bu kadar adımdan fazla çalışırsa güvercin yuvası ilkesine göre bir konfigürasyon tekrar etmiştir. Makine deterministik olduğundan aynı konfigürasyondan hep aynı yol izlenir; dolayısıyla sonsuza dek aynı çevrimi döner. Analizcinin dinamik kısmı tam olarak bu fikri uygular: programın “konfigürasyonu” = o anki satır + tüm değişkenlerin değerleri.

Turing makinesinde bant sınırsız olduğu için konfigürasyonlar hiç tekrar etmeden sonsuza kadar yeni değerler alabilir (örneğin sürekli sağa giden bir kafa). Bu yüzden tekrar arama yöntemi orada yalnızca bazı programlarda kesin cevap üretir, her programda değil.

## Kısmi analizcinin tasarımı

Analizci (`durma_analizcisi.py`), verilen bir Python fonksiyonunu ve girdilerini alır, iki aşamalı analizden sonra üç cevaptan birini verir. Kullanımı tek satırdır: `analiz_et(fonksiyon, *girdiler, max_adim=100000)`.

### 1. Aşama: Statik analiz (kodu çalıştırmadan)

Fonksiyonun kaynak kodu `ast` modülüyle sözdizim ağacına çevrilir ve her döngü bilinen kalıplara göre sınıflandırılır.

| Kalıp | Örnek | Karar | Gerekçe |
| --- | --- | --- | --- |
| Artan sayaç | `while i < n: i += c` (c > 0) | DURUR (her girdi) | n − i her turda c azalır, alttan sınırlıdır. |
| Azalan sayaç | `while n > k: n -= c` (c > 0) | DURUR (her girdi) | n − k her turda c azalır. |
| Tamsayı bölme | `while n > 0: n //= c` (c ≥ 2) | DURUR (her girdi) | Pozitif tamsayılar sonsuza kadar kesin azalamaz. |
| range üzerinde for | `for i in range(n)` | DURUR (her girdi) | range nesnesi başta bir kez oluşturulur ve sonludur. |
| Sabit doğru koşul | `while True:` (break/return yok) | GİRİLİRSE DURMAZ | Koşul hiçbir zaman yanlış olmaz. |
| Değişmeyen koşul | `while i < 10: toplam += i` | GİRİLİRSE DURMAZ | Koşuldaki değişkenler gövdede hiç atanmaz. |
| Diğer her şey | Collatz, `while x != 0` | BİLİNMİYOR | Bilinen bir kalıba uymuyor. |

Sayaç kalıplarında **sıralama fonksiyonu** (ranking function, variant) yöntemi kullanılır: her turda kesin olarak azalan ve alttan sınırlı bir nicelik bulunursa döngü sonlu sayıda turda biter. Yanlış “DURUR” demeyi önlemek için şu şartlar aranır: sayaç gövdenin en üst seviyesinde, koşulsuz, tek bir artırımlı atamayla değişmeli; sınır ifadesi döngüde değişmemeli; gövdede `break`, `continue`, `return` olmamalı. Örneğin `if i % 2 == 0: i += 1` şeklinde koşullu artış kalıba uymaz, çünkü artış her turda çalışmayabilir.

Tüm döngüler “DURUR” çıkarsa, özyineleme yoksa ve yalnızca bilinen yerleşik fonksiyonlar çağrılıyorsa program **her girdi için** durur sonucuna varılır.

### 2. Aşama: Dinamik analiz (verilen girdiyle izleyerek)

Fonksiyon, Python’un `sys.settrace` mekanizmasıyla satır satır izlenerek çalıştırılır.

1. Program adım sınırı içinde biterse sonuç DURUR olur (hata fırlatarak bitmesi de durmaktır).
2. Her while döngüsünün başında programın **tam durumu** (satır numarası + tüm yerel değişkenlerin değerleri) kaydedilir. Listeler, sözlükler ve kümeler değişmez bir “fotoğrafa” çevrilir.
3. Aynı tam durum ikinci kez görülürse sonuç DURMAZ olur. Program deterministik olduğundan aynı durumdan hep aynı yol izlenir (Bölüm 3’teki LBA argümanı).
4. Adım sınırı aşılırsa sonuç BİLİNMİYOR olur.

Bellek kullanımını sabit tutmak için durumların kendisi yerine 128 bitlik BLAKE2b özetleri saklanır. İki farklı durumun aynı özete sahip olma olasılığı yaklaşık 2⁻¹²⁸’dir.

### 3. Aşama: Birleştirme

Dinamik analiz kesin cevap verdiyse o cevap kullanılır. Vermediyse statik bilgiye bakılır: “girilirse durmaz” sınıfındaki bir döngünün gövdesine girildiyse sonuç DURMAZ, tüm döngülerin bittiği statik olarak kanıtlandıysa sonuç DURUR olur. İkisi de yoksa sonuç BİLİNMİYOR’dur.

### Varsayımlar ve yanlış cevabı önleyen önlemler

- Analiz edilen fonksiyon deterministiktir: rastgelelik, saat, dosya veya ağ girdisi kullanmaz. Global değişkenleri değiştirmez.
- Python’un for döngüleri, kullanıcıya görünmeyen bir iterator durumu taşır. Bu yüzden durum tekrarı yalnızca for veya with bloğunun içinde olmayan while döngülerinde kontrol edilir. Aksi hâlde `for c in "aaa"` gibi bir döngüde aynı görünen durumlar yanlışlıkla “DURMAZ” sonucu verebilirdi.
- Özyinelemeli çağrılar sırasında durum karşılaştırması yapılmaz, çünkü tek bir çerçevenin değişkenleri tüm durumu göstermez.
- Analizcinin kendi kesme sinyalleri `BaseException` sınıfından türetilmiştir; böylece analiz edilen koddaki `except Exception` blokları analizi bozamaz.
- Durumu fotoğraflanamayan bir nesne (örneğin dosya) varsa tekrar kontrolü kapatılır ve analizci yanlış kesin cevap vermek yerine BİLİNMİYOR der.

## Test sonuçları

Analizci 15 test programının 15’inde beklenen sonucu verdi (adım sınırı 50.000). Testler `testler.py` dosyasındadır ve `python testler.py` komutuyla yeniden çalıştırılabilir.

| Program (girdi) | Sonuç | Her girdi için durur? | Nasıl karar verildi |
| --- | --- | --- | --- |
| sayac(10) | DURUR | Evet | Sıralama fonksiyonu n − i |
| geri\_sayim(100) | DURUR | Evet | Sıralama fonksiyonu n − 0 |
| ikiye\_bol(10⁹) | DURUR | Evet | Tamsayı bölme kalıbı |
| for\_toplam(50) | DURUR | Evet | range üzerinde for |
| sonsuz() | DURMAZ | Hayır | while True + 2 adımlık durum çevrimi |
| degismeyen\_kosul(3) | DURMAZ | Hayır | Döngüye girildi, koşuldaki i hiç değişmiyor |
| degismeyen\_kosul(20) | DURUR | Hayır | Döngüye hiç girilmedi, 3 adımda bitti |
| dongusel\_kalan(0) | DURMAZ | Hayır | x → (x² + 1) mod 10 dizisi 12 adımlık çevrime girdi |
| dongusel\_kalan(3) | DURUR | Hayır | Koşul başta yanlış |
| tek\_cift(6) | DURUR | Hayır | Çalıştırıldı, 8 adımda bitti |
| tek\_cift(7) | BİLİNMİYOR | Hayır | Gerçekte durmaz, ama durum hiç tekrar etmiyor |
| collatz(27) | DURUR | Hayır | Çalıştırıldı, 111 Collatz adımında 1’e ulaştı |
| Turing makinesi: 2 durumlu Busy Beaver | DURUR | Hayır | Banta 4 tane 1 yazıp durdu |
| Turing makinesi: iki hücre arası gidip gelen | DURMAZ | Hayır | Konfigürasyon tekrarı (10 adımlık çevrim) |
| Turing makinesi: sürekli sağa giden | BİLİNMİYOR | Hayır | Bant sonsuza büyüyor, konfigürasyon tekrar etmiyor |

Tabloda üç grup öne çıkıyor:

- **Statik olarak kanıtlananlar** (ilk dört satır) yalnızca verilen girdi için değil, her girdi için durur. Bu, analizcinin en güçlü cevabıdır.
- **Çevrim yakalananlar** (dongusel\_kalan(0), gidip gelen Turing makinesi) LBA argümanının doğrudan uygulamasıdır: sonlu sayıda durum arasında dönen program sonunda kendini tekrar eder.
- **BİLİNMİYOR** sonuçları bilinçli olarak bırakılmıştır. tek\_cift(7) ve sağa giden Turing makinesi gerçekte durmaz, ama durumları her adımda yeni bir değer aldığından tekrar yöntemi bunu kanıtlayamaz. Bu iki örnek, Durma Probleminin neden karar verilemez olduğunu küçük ölçekte gösterir.

**Collatz örneği.** `while n != 1: n = n/2 (çiftse) veya 3n + 1 (tekse)` döngüsü dört satırdır. Analizci n = 27 için döngünün bittiğini çalıştırarak gösterir, ama her n için bittiğini statik olarak gösteremez. Bu bir eksiklik değildir: Collatz sanısı bugün hâlâ açık bir matematik problemidir. Hiç kimse bu döngünün her pozitif tamsayı için bittiğini kanıtlayamamıştır.

## Sınırlar ve tartışma

Analizcinin bilinen sınırları şunlardır:

- Statik kalıplar dar bir sınıfı kapsar: tek değişkenli, sabit adımlı sayaçlar. İki değişkenin birlikte azaldığı (örneğin Öklid algoritması) veya sıralama fonksiyonu doğrusal olmayan döngüler tanınmaz.
- Dinamik analiz yalnızca verilen girdi için sonuç verir. Durum değerleri sınırsız büyüyen programlarda (tek\_cift(7) gibi) kesin cevap üretemez.
- Rastgelelik, dış girdi veya global değişken kullanan programlar kapsam dışındadır.
- Adım sınırı ne kadar büyütülürse büyütülsün, sınırı aşan bir programın biraz sonra durup durmayacağı bilinemez.

Bu sınırlar uygulamanın eksikliğinden çok problemin doğasından gelir. Daha fazla kalıp eklemek kapsanan program sınıfını büyütür, ama Bölüm 2’deki kanıt, BİLİNMİYOR cevabının hiçbir zaman tamamen ortadan kalkamayacağını gösterir.

**Rice teoremi.** Durma Problemi daha genel bir sonucun özel hâlidir: programların davranışıyla (hesapladıkları fonksiyonla) ilgili, bazı programlarda doğru bazılarında yanlış olan her özellik karar verilemezdir. “Program hiç hata vermez mi?”, “İki program aynı şeyi mi hesaplar?” gibi soruların hepsi bu kapsama girer.

**Busy Beaver.** Durma sorusu çok küçük makinelerde bile zordur. 5 durumlu, iki sembollü Turing makinelerinden duranların en uzun çalışanı 47.176.870 adım sürer. Bu değer ancak 2024’te, binlerce makinenin tek tek incelendiği bilgisayar destekli bir kanıtla kesinleşmiştir. Testlerdeki 2 durumlu Busy Beaver bu ailenin en küçük üyelerinden biridir.

**Gerçek dünyadaki karşılığı.** Derleyicilerin “ulaşılamayan kod” veya “sonsuz döngü olabilir” uyarıları ve araştırma amaçlı sonlanma analizi araçları (örneğin AProVE) bu ödevdeki yaklaşımın daha gelişmiş sürümlerini kullanır. Hepsi aynı üç değerli mantıkla çalışır: kanıtlayabildiğini söyler, kanıtlayamadığında “bilinmiyor” der.

## Sonuç

Ödevde istenen algoritma genel hâliyle yazılamaz; bunun kanıtı Bölüm 2’dedir. Yazılan program, karar verilebilir alt sınıflarda (sabit adımlı sayaçlar, sonlu durumlu çevrimler, değişmeyen koşullar) doğru cevap veren ve geri kalan programlarda dürüstçe “bilinmiyor” diyen bir kısmi çözümdür. Kesin cevap verdiği her durumda bu cevabın gerekçesini (sıralama fonksiyonu veya tekrar eden durum) de raporlar.

Sonuç otomata teorisinin temel derslerinden birini doğrular: bellek sonlu olduğu sürece durma sorusu çözülebilir (DFA, LBA), bellek sınırsız olduğunda (Turing makinesi) çözülemez.

## Teslim edilen dosyalar

- `durma_analizcisi.py`: analizcinin kendisi (statik analiz, dinamik analiz, birleştirme)
- `testler.py`: 15 test programı ve sonuç tablosu
- `test_ciktisi.txt`: testlerin tam çıktısı

## Kaynaklar

- Turing, A. M. (1936). On Computable Numbers, with an Application to the Entscheidungsproblem. *Proceedings of the London Mathematical Society*, 2(42), 230–265.
- Sipser, M. *Introduction to the Theory of Computation* (3. baskı). Cengage Learning, 2013. Bölüm 4 (Decidability) ve Bölüm 5 (Reducibility).
- Rice, H. G. (1953). Classes of Recursively Enumerable Sets and Their Decision Problems. *Transactions of the American Mathematical Society*, 74(2), 358–366.
- Python belgeleri: `ast` ve `sys.settrace` modülleri.
