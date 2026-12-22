# Circuit Zip

[English](#english) · [Türkçe](#türkçe) &nbsp; | &nbsp; EE103 Introduction to Programming · İzmir Institute of Technology

## English

Draw one continuous copper trace from terminal **1** to the last number. Connect the terminals in order and cover every cell exactly once. When the circuit closes, a spark follows your route and lights up the chip.

Circuit Zip is a Python and Pygame desktop puzzle game developed for the EE103 bonus project. The game includes **10 puzzles, each with exactly one solution**, with two levels per grid size from 4×4 to 8×8. The second puzzle of each pair gives you fewer numbered clues.

The current game uses a single forest-green PCB palette with copper and gold details. [Earlier dark-theme preview](Dark.png).

### Run on Windows

Use **Python 3.12** and **Pygame 2.6.1**. Pygame is the only external dependency. Extract the ZIP or clone the repository, then open PowerShell in the folder containing `main.py`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

For later launches, run only the last command. If you already have a Python 3.12 environment active, run `python -m pip install -r requirements.txt` once, then `python main.py`.

**Switch to English** on a fresh installation by clicking the gear icon and selecting **Ayarlar → Dil / Language → English**. The game remembers your choice.

### Rules and controls

Select **Play** and click **1**. Move to a neighboring cell horizontally or vertically. Your path cannot branch, cross itself or revisit a cell. The green ring marks the next terminal. Enter the final terminal only after filling every other cell. On the first board, that means reaching **6** on your **16th** cell.

| Action | Control |
|---|---|
| Extend the trace | Click an adjacent cell or hold the left mouse button and drag. |
| Undo | Step back onto the previous cell or click the undo arrow. |
| Restart the board | Press **R** or click the circular arrow. |
| Resume a puzzle | Select **Continue** or click the unfinished path preview on the menu. |
| Replay an unlocked level | Click the four-square icon. If a path is in progress, confirm the reset or cancel to keep it. |
| Return to the menu | Click the logo or press **Esc** during play. In Settings, **Esc** returns to the previous screen. |
| Toggle fullscreen | Press **F11**. The game keeps its 16:9 layout and renders at the window’s pixel resolution. |

The forest-green theme is fixed. In **Settings**, you can change the language and toggle sound and animations independently. Enabling sound plays a test tone. If the audio device is unavailable, play can continue silently. Turn sound off and back on to retry.

### Circuit Activation and Circuit Performance

After **Solved!**, a spark travels along your trace, lights each terminal ring and powers the chip. With animations disabled, the completed circuit lights up immediately. The results panel stays visible for **6.5 seconds**. You can advance sooner with **Next level**. After level 10, the game returns to level selection.

| Result | What it measures |
|---|---|
| Completion Time | Time from the first valid move to the last, excluding menus and time outside the focused window. |
| Undo Count | The number of steps removed, including multiple steps undone in one drag. |
| Restart Count | The number of resets with **R** or the circular arrow. |
| Previous Best | Your fastest saved time for that level before this run. A dash means no previous time. |
| NEW RECORD | Appears on the first timed finish or when you beat the previous best. A tie keeps the existing record. |

Restarting clears the path but keeps the timer and counters for a timed run. To start a fresh attempt with zeroed counters, select the level again.

### Local saves

Windows installations under the same user account share `%LOCALAPPDATA%\CircuitZip\save.json`. The game saves preferences, unlocked levels, the current path, counters and records. If two windows are open, an older session can contribute progress and faster records without replacing the newer session’s active path.

<details>
<summary>Upgrading from an earlier version</summary>

If no shared save exists yet, leave the old `save.json` beside `main.py` for the first launch. The game backs up imported files in `%LOCALAPPDATA%\CircuitZip\backups`. If it finds different unfinished paths, choose the one to resume.

A puzzle started before timing was available can still unlock the next level. Its completion time is unknown, so it cannot earn a record. Press **R** to begin a timed attempt from scratch.

</details>

### How the puzzle logic works

Cells are `(row, column)` pairs. [levels.py](levels.py) defines each complete route first, then selects positions on it for the numbered terminals. Three pure Python functions in [logic.py](logic.py) enforce the rules independently of Pygame.

| Function | Responsibility |
|---|---|
| `is_adjacent(a, b)` | Checks that the cells share an edge. |
| `can_move(path, cell, level)` | Checks the starting point, bounds, adjacency, revisits, terminal order and final step. |
| `is_solved(path, level)` | Checks the path length and endpoint, then replays every move to verify the full route. |

[board.py](board.py) handles mouse input and undo. [main.py](main.py) runs the game loop. [performance.py](performance.py) tracks each attempt and [storage.py](storage.py) manages saves. The interface, palettes, translations and sound effects live in [renderer.py](renderer.py), [themes.py](themes.py), [language.py](language.py) and [sounds.py](sounds.py).

### Verification

All four checks passed with Python 3.12 and Pygame 2.6.1 on a headless Linux environment for the single-palette build. Run them from the project folder using the environment created above. Keep assertions enabled by omitting `-O`.

```powershell
.\.venv\Scripts\python.exe tests.py
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe test_ui.py
.\.venv\Scripts\python.exe test_audit.py
```

| Script | Coverage |
|---|---|
| [tests.py](tests.py) | 22 assertions for the three logic functions, including illegal moves and invalid solutions. |
| [verify.py](verify.py) | Validates the stored routes and independently counts solutions from the clues. All 10 boards have exactly one solution. |
| [test_ui.py](test_ui.py) | Simulated mouse input, fixed-palette settings, saves, level locks and progression through all 10 boards. |
| [test_audit.py](test_audit.py) | Nine regression groups covering concurrent saves, migration, timing, drag input, sound recovery and interface behavior. |

The interface tests use a virtual display and temporary saves. Messages containing `simulated offline`, `mock offline` or `simulated denied` are expected during error tests.

### AI assistance

**OpenAI Codex** assisted with implementation, puzzle design, testing, interface review and documentation. The Pygame interface follows a supplied HTML design study. These are English translations of excerpts from the original Turkish prompts reproduced below.

1. “Verify the game logic before moving on to the graphical interface.”
2. “First create valid solution paths that pass through every cell exactly once, then place numbered terminals along those paths.”
3. “Also provide separate English and Turkish language options.”

[Course checklist in Turkish](PLAN.md)

---

## Türkçe

**1** numaralı terminalden son numaraya kadar kesintisiz bir bakır yol çizin. Terminalleri sırayla bağlayın ve her kareden tam bir kez geçin. Devre tamamlandığında bir kıvılcım çizdiğiniz yolu izler ve mikroçipin ışığını yakar.

Circuit Zip, İzmir Yüksek Teknoloji Enstitüsü EE103 Introduction to Programming dersi bonus projesi için Python ve Pygame ile geliştirilen bir masaüstü bulmaca oyunudur. Projenin son sürümünde **her biri tek çözümlü 10 bölüm** bulunur. 4×4’ten 8×8’e kadar her tahta boyutunda iki bölüm vardır. Her çiftin ikinci bölümünde daha az numaralı ipucu verilir.

Güncel oyun, bakır ve altın ayrıntılarla tek bir orman yeşili PCB renk paleti kullanır. [Önceki koyu tasarımın önizlemesi](Dark.png).

### Windows kurulumu

**Python 3.12** ve **Pygame 2.6.1** kullanın. Oyunun tek harici bağımlılığı Pygame’dir. ZIP dosyasını çıkarın veya depoyu klonlayın. Ardından `main.py` dosyasının bulunduğu klasörde PowerShell açın.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Sonraki açılışlarda yalnızca son komutu çalıştırın. Etkin bir Python 3.12 ortamınız varsa bir kez `python -m pip install -r requirements.txt`, ardından `python main.py` çalıştırmanız yeterlidir.

Oyun ilk kurulumda Türkçe açılır. Dişli simgesine tıklayıp **Ayarlar → Dil / Language** bölümünden Türkçe veya İngilizceyi seçebilirsiniz. Oyun seçiminizi kaydeder.

### Kurallar ve kontroller

**Başla** düğmesine, ardından **1** numaralı kareye tıklayın. Yalnızca yatay veya dikey komşu karelere geçebilirsiniz. Yol dallanamaz, kendisiyle kesişemez ve aynı kareye tekrar giremez. Yeşil halka sıradaki terminali gösterir. Son terminale yalnızca diğer tüm kareleri doldurduktan sonra girin. İlk bölümde **6** numaralı terminal, ziyaret ettiğiniz **16. kare** olmalıdır.

| İşlem | Kontrol |
|---|---|
| Yolu uzatmak | Komşu kareye tıklayın veya sol fare tuşunu basılı tutarak sürükleyin. |
| Geri almak | Bir önceki kareye dönün veya geri alma okuna tıklayın. |
| Tahtayı sıfırlamak | **R** tuşuna basın veya dairesel oka tıklayın. |
| Yarım kalan bölümü sürdürmek | **Devam et** düğmesine veya menüdeki yarım yol önizlemesine tıklayın. |
| Açılmış bir bölümü tekrar oynamak | Dört kareli simgeye tıklayın. Yarım kalan yol varsa sıfırlamayı onaylayın veya yolunuzu korumak için vazgeçin. |
| Menüye dönmek | Oyun sırasında logoya tıklayın veya **Esc** tuşuna basın. Ayarlarda **Esc** önceki ekrana döner. |
| Tam ekranı açıp kapatmak | **F11** tuşuna basın. Oyun 16:9 düzenini korur ve pencerenin piksel çözünürlüğünde çizilir. |

Orman yeşili tema sabittir. **Ayarlar** ekranından dili değiştirebilir, sesi ve animasyonları ayrı ayrı açıp kapatabilirsiniz. Sesi açtığınızda bir deneme tonu çalar. Ses aygıtına erişilemiyorsa sessiz oynayabilirsiniz. Yeniden denemek için sesi kapatıp açın.

### Devre aktivasyonu ve performans

**Solved!** mesajıyla birlikte kıvılcım bakır yol boyunca ilerler, terminal halkalarını aydınlatır ve çipin ışığını yakar. Animasyonlar kapalıysa devre anında aydınlanır. Sonuçlar **6,5 saniye** görünür. Beklemeden ilerlemek için **Sonraki seviye** düğmesini kullanabilirsiniz. Onuncu bölümden sonra oyun seviye seçimine döner.

| Sonuç | Anlamı |
|---|---|
| Tamamlama süresi | İlk geçerli hamleden son hamleye kadar geçen süre. Menüdeyken veya oyun penceresi odağı kaybettiğinde durur. |
| Geri alma sayısı | Tek sürüklemede geri alınanlar dahil silinen adımların toplamı. |
| Yeniden başlatma | **R** veya dairesel okla yapılan sıfırlamaların sayısı. |
| Önceki en iyi | Bu denemeden önce o bölümde kaydedilmiş en kısa süre. Çizgi, önceki bir sürenin bulunmadığını gösterir. |
| YENİ REKOR | İlk süreli bitirişte veya daha kısa bir süre elde ettiğinizde görünür. Eşit süre rekoru değiştirmez. |

Süreli bir denemede tahtayı sıfırlamak yolu siler. Süre ve sayaçlar korunur. Denemeye sıfırdan başlamak için bölümü yeniden seçin.

### Yerel kayıtlar

Windows’ta aynı kullanıcı hesabındaki kurulumlar `%LOCALAPPDATA%\CircuitZip\save.json` dosyasını paylaşır. Tercihler, açılan bölümler, mevcut yol, sayaçlar ve rekorlar burada saklanır. İki pencere açıksa eski oturumun ilerlemesi ve daha iyi rekorları, yeni oturumun devam eden yolu korunarak birleştirilir.

<details>
<summary>Önceki sürümden geçiş</summary>

Henüz ortak kayıt yoksa ilk açılış için eski `save.json` dosyasını `main.py` ile aynı klasörde bırakın. Oyun aktardığı dosyaları `%LOCALAPPDATA%\CircuitZip\backups` altında yedekler. Birden fazla yarım yol bulunursa devam edeceğiniz yolu seçin.

Zamanlayıcı eklenmeden önce başladığınız bir bölümü tamamlayarak sonraki bölümü açabilirsiniz. Geçmiş süre bilinmediği için bu deneme rekor sayılmaz. **R** ile baştan süreli bir deneme başlatabilirsiniz.

</details>

### Bulmaca mantığı

Hücreler `(satır, sütun)` çiftleriyle gösterilir. [levels.py](levels.py) önce her bölümün tam yolunu tanımlar, ardından numaralı terminallerin yerlerini bu yol üzerinden seçer. [logic.py](logic.py) içindeki üç saf Python fonksiyonu Pygame’den bağımsız çalışır.

| Fonksiyon | Görevi |
|---|---|
| `is_adjacent(a, b)` | İki karenin ortak kenarı olup olmadığını kontrol eder. |
| `can_move(path, cell, level)` | Başlangıcı, sınırları, komşuluğu, tekrar ziyareti, numara sırasını ve son adımı denetler. |
| `is_solved(path, level)` | Yolun uzunluğunu ve bitişini kontrol eder, ardından tüm hamleleri baştan doğrular. |

[board.py](board.py) fare hareketlerini ve geri almayı, [main.py](main.py) oyun döngüsünü yönetir. [performance.py](performance.py) denemeleri, [storage.py](storage.py) kayıtları takip eder. Arayüz, renkler, çeviriler ve sesler sırasıyla [renderer.py](renderer.py), [themes.py](themes.py), [language.py](language.py) ve [sounds.py](sounds.py) dosyalarındadır.

### Doğrulama

Tek paletli sürümün dört kontrolü Python 3.12 ve Pygame 2.6.1 ile sanal ekran kullanan bir Linux ortamında geçti. Yukarıda kurduğunuz ortamı kullanarak proje klasöründe şu komutları çalıştırın. `assert` kontrollerinin etkin kalması için `-O` seçeneğini kullanmayın.

```powershell
.\.venv\Scripts\python.exe tests.py
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe test_ui.py
.\.venv\Scripts\python.exe test_audit.py
```

| Dosya | Kapsam |
|---|---|
| [tests.py](tests.py) | Üç mantık fonksiyonu için geçersiz hamleler ve hatalı çözümler dahil 22 doğrulama. |
| [verify.py](verify.py) | Kayıtlı yolları doğrular ve ipuçlarından hareketle çözümleri bağımsız olarak sayar. On bölümün her birinde tek çözüm vardır. |
| [test_ui.py](test_ui.py) | Simüle edilen fare hareketleri, sabit paletli ayarlar, kayıtlar, bölüm kilitleri ve 10 bölümün geçişleri. |
| [test_audit.py](test_audit.py) | Eşzamanlı kayıt, eski sürümden geçiş, süre, sürükleme, ses ve arayüz davranışlarını kapsayan dokuz test grubu. |

Arayüz testleri sanal ekran ve geçici kayıtlar kullanır. Hata senaryolarında `simulated offline`, `mock offline` veya `simulated denied` içeren mesajların görünmesi beklenir.

### Yapay zekâ kullanımı

Kodlama, bölüm tasarımı, test, arayüz denetimi ve belgelendirme aşamalarında **OpenAI Codex** kullanıldı. Pygame arayüzü, sağlanan HTML tasarım çalışması temel alınarak çizildi. Aşağıdaki alıntılar geliştirme sırasında kullanılan istemlerden alınmıştır.

1. “Görsel arayüze geçmeden önce oyun mantığını doğrula.”
2. “Öncelikle tüm karelerden tam olarak bir kez geçen geçerli çözüm yolları oluşturulmalı, ardından numaralı terminaller bu yollar üzerine yerleştirilmelidir.”
3. “Aynı zamanda ingilizce ve türkçe olarak ayrı dil seçeneği olsun”

[Ders kontrol listesi](PLAN.md) · [English](#english)
