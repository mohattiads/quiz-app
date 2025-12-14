# Basic Quiz Web App (Flask)

**Amaç:** Tek bilgisayarda, oyuncular sırayla oynar. Zaman/bonus yok. Sadece **doğru sayısı** kaydedilir ve **puan tablosu** oluşur.

## Kurulum

```bash
cd basic_quiz_app
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
# source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Sonra tarayıcıdan aç:
- http://127.0.0.1:5000

## Kullanım Akışı

1) Oyuncu adını yaz → Başlat  
2) “Hazır olun!” → Başla  
3) Soruları çöz  
4) Sonuç ekranında “Kaydet ve Bitir” → Puan tablosuna eklenir  
5) Sonraki kişi için “Yeni Oyuncu”

## Puan Tablosu Sıfırlama

`/leaderboard` sayfasında "Sıfırlama anahtarı" alanına **reset** yazıp sıfırlayabilirsin.  
İstersen token’ı değiştirmek için:

```bash
# Linux/Mac
export LEADERBOARD_RESET_TOKEN="benimtoken"
# Windows PowerShell
$env:LEADERBOARD_RESET_TOKEN="benimtoken"
```

## Soruları değiştirme

`questions.py` dosyasındaki listeyi düzenle.
