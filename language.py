"""Turkish is the default interface. Numbers and proper names stay unchanged."""
EN = {
    "Kayıt seç": "Choose a save",
    "Yedekler korunacak.": "Backups will be kept.",
    "Daha eski": "Older",
    "Daha yeni": "Newer",
    "Seç": "Select",
    "Seviye değiştirilsin mi?": "Start a fresh level?",
    "Mevcut yol ve sayaçlar sıfırlanacak.": "This will reset your current path and counters.",
    "Vazgeç": "Cancel",
    "Baştan başlat": "Start over",
    "Süre bilinmiyor": "Time unknown",
    "Kayıt açılamadı. İlerleme kaydedilmeyecek.": "Save unavailable. Progress will not be saved.",
    "Başka pencere etkin. Yalnızca rekorlar ve ilerleme birleşir.": "Another session has saved. Only records and progress merge.",
    "Devre performansı": "Circuit Performance",
    "Tamamlama süresi": "Completion Time",
    "Geri alma sayısı": "Undo Count",
    "Yeniden başlatma": "Restart Count",
    "Önceki en iyi": "Previous Best",
    "YENİ REKOR": "NEW RECORD",
    "Ana menü": "Main menu",
    "Seviye seç": "Level select",
    "Ayarlar": "Settings",
    "Geri al": "Undo",
    "Baştan başla  ·  R": "Restart  ·  R",
    "Nasıl oynanır?": "How to play",
    "Çıkış": "Exit",
    "Başla": "Play",
    "Devam et": "Continue",
    "GÖRÜNÜM": "APPEARANCE",
    "Aydınlık": "Light",
    "Karanlık": "Dark",
    "Ses efektleri": "Sound effects",
    "Ses aygıtı açılamadı": "Audio unavailable",
    "Geçiş animasyonları": "Animations",
    "Tamam": "Done",
    "Devre tamamlandı": "Circuit complete",
    "Sonraki seviye": "Next level",
    "1’den başla. Karelere tıkla veya fareyi sürükle.": "Start at 1. Click cells or drag the mouse.",
    "Yalnızca yatay ve dikey komşulara ilerle.": "Move one cell horizontally or vertically.",
    "Numaraları sırayla bağla. Her kareyi bir kez kullan.": "Connect the numbers in order. Use each cell once.",
    "Son numaraya yalnızca tüm kareler dolunca gir.": "Enter the last number after filling all other cells.",
    "Geri almak için bir önceki kareye dön.": "Return to the previous cell to undo.",
    "R ile yeniden başla. Logoya tıklayarak menüye dön.": "Press R to restart. Click the logo for the main menu.",
    "F11  ·  Tam ekran": "F11  ·  Fullscreen",
}


def translate(text, language):
    if language == "tr":
        return text
    if text in EN:
        return EN[text]
    return (text.replace("SEVİYE", "LEVEL")
                .replace("HÜCRE", "CELLS")
                .replace("TAMAMLANDI", "COMPLETED"))