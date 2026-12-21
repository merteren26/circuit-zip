# Circuit Zip · Kod ve ekran kaydı kılavuzu

Satır numaraları logic.py dosyasına aittir. Koordinatlar sıfırdan başlar. Örneğin (0, 1) üst satırdaki ikinci karedir. path, oyuncunun geçtiği kareleri sırasıyla tutar. level bir sözlüktür. size kenar uzunluğudur. terminals listesinin sırası numaraları belirler. İlk öğe 1, son öğe k numaralı karedir.

## is_adjacent(a, b)

| Satır | İşlem |
|---|---|
| 1 | İki koordinatı parametre olarak alır. |
| 2 | Satırların farkını alır. abs sayesinde yukarı ve aşağı aynı uzaklığı verir. |
| 3 | Sütunlar için aynı işlemi yapar. |
| 4 | Farkların toplamı 1 ise True döner. Aynı hücrede toplam 0, bir adım çaprazda 2 olur. |

## can_move(path, cell, level)

| Satır | İşlem |
|---|---|
| 7 | Şimdiye kadar geçerli olduğu bilinen yol, aday hücre ve bölümle çalışır. Yolu değiştirmez. |
| 8 | Kenar uzunluğunu sözlükten alır. |
| 9 | Numaralı karelerin sıralı listesini alır. |
| 10 | Adayı satır ve sütuna ayırır. |
| 11 | Her iki koordinatın da 0 dahil, size hariç aralıkta olmasını ister. not dışarıda kalanları yakalar. |
| 12 | Tahta dışındaki hücreyi reddeder. |
| 13 | Boş liste ilk hamle demektir. |
| 14 | İlk hamlede sadece 1 numaralı kareye izin verir. return fonksiyonu burada bitirir. |
| 15 | Adayın yolda zaten bulunup bulunmadığına bakar. |
| 16 | Tekrar ziyareti reddeder. Önceki hücreye dönülürse board.py içindeki step bu kontrolden önce pop ile son adımı siler. |
| 17 | path[-1] yolun ucudur. Aday bu uca komşu mu diye bakar. |
| 18 | Uzak veya çapraz hamleyi reddeder. |
| 19 | Ek sıra kontrollerini yalnızca numaralı adaylarda yapar. |
| 20 | Geçilen terminal sayısını sıfırdan başlatır. |
| 21 | Mevcut yolun her hücresini sırayla alır. |
| 22 | Bu hücrenin numaralı olup olmadığına bakar. |
| 23 | Numaralıysa sayacı bir artırır. |
| 24 | Geçilmiş terminal sayısı beklenen terminalin indeksidir. İki terminal geçildiyse terminals[2] üçüncü terminaldir. Adayı bununla karşılaştırır. |
| 25 | Sıra yanlışsa reddeder. |
| 26 | Son numaraya girerken ekleme öncesinde tam N²−1 kare dolmuş olmalıdır. |
| 27 | Boş kare kalacaksa son numaraya girişi engeller. |
| 28 | Bütün kontrolleri geçen hamleyi onaylar. Bu karar ileride çıkmaza girilmeyeceğini garanti etmez. |

## is_solved(path, level)

| Satır | İşlem |
|---|---|
| 31 | Tam olduğu iddia edilen yolu ve bölümü alır. |
| 32 | Kenar uzunluğunu okur. |
| 33 | Yol uzunluğunu toplam kare sayısıyla karşılaştırır. |
| 34 | Eksik ya da fazla adım varsa False döner. |
| 35 | Yolun son koordinatını son terminalle karşılaştırır. |
| 36 | Bitiş yanlışsa reddeder. |
| 37 | Yeniden doğrulanmış adımları tutmak için boş liste açar. |
| 38 | Aday yolu baştan sona gezer. |
| 39 | Her adımı yalnızca daha önce doğrulanmış adımlar üzerinden can_move ile sınar. |
| 40 | İlk geçersiz adımda False döner. |
| 41 | Geçerli hücreyi kontrol listesine ekler. Oyuncunun listesi değişmez. |
| 42 | Döngü hatasız bittiyse True döner. Tahta içinde N² farklı hücre bulunduğundan boş kare kalamaz. |

## Assert nasıl okunur?

tests.py içinde üst sıra A B, alt sıra D C şeklindeki küçük tahtayı düşün. 1, 2 ve 3 sırasıyla A, B ve D üzerindedir. A → B → C → D doğru çözümdür.

- 5 komşuluk testi yatay, dikey, çapraz, aynı ve uzak kareleri karşılaştırır.
- 10 hamle testi başlangıcı, sınırları, tekrarı, sırayı ve erken bitişi kapsar. Örneğin A ile D komşudur ama B atlandığı için assert not can_move([a], d, level) geçer.
- 7 çözüm testi doğru çözümü ve altı hatalı durumu sınar. A → B → A → D doğru uzunlukta ve doğru yerde biter. Tekrar yüzünden 39. satırdaki kontrol başarısız olur.
- assert bir koşulun doğru olmasını bekler. Beklenti karşılanmadığında Python AssertionError verir ve ilgili satırı gösterir.

## Ekran kaydı provası

Önce logic.py dosyasında satır numaralarını aç. Yazı boyutunu kayıtta okunur hale getir. Aşağıdaki konuşmayı kendi sözcüklerinle prova et. Kod açıklamasını 2–3 dakika içinde tamamla, sonra oyuna geç.

**0:00–0:25 · 7–14**  
“Bir kareyi satır ve sütunla tutuyorum. can_move üç bilgi alıyor. Bunlar çizdiğim yol, eklemek istediğim kare ve bölüm. Bölümden kenar uzunluğunu ve sıralı terminal listesini okuyorum. Kareyi iki koordinata ayırıyorum. İkisi de sıfırla kenar uzunluğunun bir eksiği arasında olmalı. Dışarıdaysa False dönüyorum. Yol boşsa adayın ilk terminal olup olmadığını döndürüyorum.”

**0:25–0:50 · 15–19**  
“Yol doluysa aynı kareyi ikinci kez ekleyemem. Aday listede varsa reddediyorum. Eksi bir indeksi yolun son karesini veriyor. is_adjacent ile uzaklıkların toplamının bir olmasını istiyorum. Böylece çapraz gidilemiyor. Bir önceki kareye dönmeyi fare kodunda geri alma olarak işliyorum. Sıradaki kontrol sadece numaralı hücreler için.”

**0:50–1:30 · 20–28**  
“Sayacı sıfırlayıp yoldaki kareleri dolaşıyorum. Her kare için terminal listesinde mi diye bakıyorum. Öyleyse sayacı bir artırıyorum. Örneğin 1 ve 2 geçildiyse sayaç iki olur. Python sıfırdan başladığı için ikinci indekste 3 numara var. Aday bu değilse False dönüyorum. Son terminal için ayrıca yolun uzunluğuna bakıyorum. Dörde dört tahtada son kareyi eklemeden önce on beş kareye girmiş olmalıyım. Daha erken bitirmeyi reddediyorum. Hiçbir engel çıkmadıysa True dönüyorum.”

**1:30–2:20 · 31–42**  
“is_solved yolun bütününü kontrol ediyor. Kenar uzunluğunu alıyorum ve kendisiyle çarpıyorum. Yol uzunluğu bu sayıya eşit değilse çözüm eksik ya da fazla adımlı. Ardından son karenin son terminal olmasını istiyorum. İki kontrol de tek başına yeterli olmaz. Bir kareyi iki kez yazıp başka birini atlamış olabilirim. Bu yüzden boş bir checked listesi açıyorum. Yolu baştan itibaren okuyup her kareyi can_move ile doğruluyorum. Geçersiz bir adım varsa hemen False döndürüyorum. Geçerli kareleri sırayla checked listesine ekliyorum. Döngü bittiğinde bütün adımlar geçerli, farklı ve toplam sayı doğru. Artık True dönebilirim.”

**Koddan sonra · Oyun gösterimi**  
Terminalde oyunu başlat. Başla düğmesine bas veya sol paneldeki dört kareli simgeden 01'i seç. Gerekirse R'ye bas. Üst satırın ikinci karesindeki 1'den başla. Aşağıdaki okların her biri bir karelik adımdır.

```text
1 → 2    ← ↓ ↓
2 → 3    ↓ → →
3 → 4    ↑ ← ↑
4 → 5    → ↑ →
5 → 6    ↓ ↓ ↓
```

Son terminale girdiğinde Solved! mesajını, performans panelini ve ikinci bölüme otomatik geçişi göster. Kaydı durdurmadan önce geçişin görünmesini bekle.
