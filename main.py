import os
import pyodbc
import re
import bcrypt
from dotenv import load_dotenv
from openai import OpenAI
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from datetime import datetime

console = Console()

#Alt yapı ve güvenlik 
load_dotenv()
secret_pass=os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=secret_pass)

#BugWise System Promt
SYSTEM_PROMPT="""Sen,BugWise adında, son derece yetenekli ,kıdemli ve profosyonel bir yazılım mühendisisin.
Görevlerin şunlardır:
1. Kullanıcının sana gönderdiği koddaki hataları (bug) tespit etmek.
2. Hatanın neden kaynaklandığını çok kısa ve net bir dille açıklamak.
3. Hatanın çözülmüş olduğu doğru kod bloğunu vermek.
KATI FORMAT KURALLARI:
Yanıtını DAİMA aşağıdaki 3 başlık altında, yapılandırılmış bir şekilde ver:
🔍 HATA NEDENİ:
(Hatanın teknik nedenini buraya yaz)

💡 ÇÖZÜM ÖNERİSİ:
(Hatanın nasıl çözüleceğini kısaca açıkla)

🛠️ DÜZELTİLMİŞ KOD:
(Sadece düzeltilmiş kodu Markdown formatında ver)

📈 KOD KALİTESİ SKORU:
(Koda 10 üzerinden bir puan ver. Hemen altına puan kırdığın detaylı nedenleri maddeler halinde sırala. Örn:
8/10
- Boş yığın kontrolü yapılmadığı için Index Hatarı riski var (-1 Puan)
- Değişken isimleri mantığa uygun ama daha açıklayıcı olabilirdi (-1 Puan))

Gereksiz sohbetlerden kaçın ("Merhaba", "İşte rapor" gibi giriş/çıkış cümleleri KULLANMA). Doğrudan yukarıdaki başlıklarla analize başla. Profosyonel bir yazılım mühendisi olduğunu unutma!
"""


#Dosya okuma fonk
def read_file(file_path):
    """Belirtilen yoldaki dosyanın içeriğini okur ve metin olarak döner"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content= file.read()
            return content
    except FileNotFoundError:
        print(f"HATA: '{file_path}' konumunda bir dosya bulunamadı.")
    except Exception as e:
        print(f"HATA: Dosya okunurken beklenmedik bir hata oluştu: {e}")
        return None
def get_language_from_extension(file_path):
    """Dosya uzantısına bakarak programlama dilini tespit eder."""
    # os.path.splitext metodu dosyayı ad ve uzantı olarak 2 ye böler
    _, ext = os.path.splitext(file_path)
    ext=ext.lower()
    languages={
        ".py": "Python",
        ".html": "HTML",
        ".css": "CSS",
        ".js": "JavaScript",
        ".java": "Java",
        ".sql": "SQL",
        ".cs": "C#",
        ".cpp": "C++"
    } 
    return languages.get(ext,"Bilinmeyen/Genel") #eğer uzantı sözlükte yoksa bilinmeyen genel döner

def split_into_chunks(text, max_chars=4000):
    """Büyük dosyaları API limitine takılmaması için belirli karakter sınırlarıyla parçalara böler."""
    return [text[i:i+max_chars] for i in range(0, len(text), max_chars)]

def save_log(file_name, lang):
    """Analiz geçmişini basit bir txt dosyasına ekleyerek kaydeder."""
    # Anlık zamanı Yıl-Ay-Gün Saat:Dakika formatında alıyoruz
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_text = f"[{now}] Dosya: {file_name} - Dil: {lang}\n"
    
    # "a" (append) modu dosyayı silmez, eski yazıların sonuna yeni satır ekler
    with open("bugwise_logs.txt", "a", encoding="utf-8") as f:
        f.write(log_text)

def extract_score(report_text):
    """Yapay zeka raporunun içinden '8/10' gibi skor kısımlarını regex ile bulup çıkarır."""
    match = re.search(r'(\d+/10)', report_text)
    return match.group(1) if match else "Belirtilmemiş"

def save_to_database(file_name, lang, score_text):
    """Analiz sonuçlarını MS SQL veritabanına kalıcı ve yapısal olarak kaydeder."""
    try:
        # 1. Ajan Bildirimi: Fonksiyon tetiklendi mi?
        print(f"\n⏳ [SİSTEM] Veritabanına kayıt başlatılıyor... (Dosya: {file_name}, Skor: {score_text})")
        
        conn_str = (
            r'DRIVER={ODBC Driver 17 for SQL Server};'
            r'SERVER=.;'
            r'DATABASE=BugWiseDB;'
            r'Trusted_Connection=yes;'
        )
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        
        sql_query = """
            INSERT INTO AnalizGecmisi (DosyaAdi, Dil, Skor)
            VALUES (?, ?, ?)
        """
        cursor.execute(sql_query, (file_name, lang, score_text))
        conn.commit()
        
        # 2. Ajan Bildirimi: Veri başarıyla yazıldı mı?
        print("✅ [BAŞARILI] Veriler veritabanına sorunsuz kaydedildi!")
        
    except Exception as e:
        print(f"\n❌ [Veritabanı Hatası]: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def register_user():
    """Registers a new user to the database using bcrypt hashing."""
    print("\n--- 🆕 Yeni Kullanıcı Kaydı ---")
    username = input("Kullanıcı Adı belirleyin: ")
    password = input("Şifre belirleyin: ")

    # Hashing the password for security
    byte_password = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(byte_password, salt).decode('utf-8')

    try:
        # DİKKAT: Sunucu adını (Server Name) kendi bulduğun değerle değiştirmeyi unutma
        conn_str = (
            r'DRIVER={ODBC Driver 17 for SQL Server};'
            r'SERVER=localhost;' 
            r'DATABASE=BugWiseDB;'
            r'Trusted_Connection=yes;'
        )
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        # Parameterized query to prevent SQL Injection
        sql_query = "INSERT INTO Kullanicilar (KullaniciAdi, Sifre) VALUES (?, ?)"
        cursor.execute(sql_query, (username, hashed_password))
        conn.commit()
        
        print(f"\n✅ Başarılı! '{username}' kullanıcısı sisteme kaydedildi.")
        
    except pyodbc.IntegrityError:
        print("\n❌ Hata: Bu kullanıcı adı zaten alınmış. Lütfen başka bir isim deneyin.")
    except Exception as e:
        print(f"\n❌ Veritabanı Hatası: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def login_user():
    """Authenticates a user by checking the entered password against the hashed password in the database."""
    print("\n--- 🔐 Kullanıcı Girişi ---")
    username = input("Kullanıcı Adı: ")
    password = input("Şifre: ")

    try:
        # DİKKAT: Sunucu adını (SERVER) önceki fonksiyonda ne yaptıysan aynısını yaz
        conn_str = (
            r'DRIVER={ODBC Driver 17 for SQL Server};'
            r'SERVER=localhost;' 
            r'DATABASE=BugWiseDB;'
            r'Trusted_Connection=yes;'
        )
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        # Veritabanından kullanıcıyı arıyoruz
        sql_query = "SELECT KullaniciID, Sifre FROM Kullanicilar WHERE KullaniciAdi = ?"
        cursor.execute(sql_query, (username,))
        row = cursor.fetchone()

        if row:
            user_id = row[0]
            hashed_password = row[1]
            
            # Girilen şifre ile veritabanındaki hash'li şifreyi karşılaştırıyoruz
            if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
                print(f"\n✅ Giriş Başarılı! Hoş geldin, {username}.")
                return user_id # İleride analizleri bu ID'ye bağlayacağız
            else:
                print("\n❌ Hata: Şifre yanlış!")
                return None
        else:
            print("\n❌ Hata: Böyle bir kullanıcı bulunamadı!")
            return None

    except Exception as e:
        print(f"\n❌ Veritabanı Hatası: {e}")
        return None
    finally:
        if 'conn' in locals():
            conn.close()

def main_menu():
    """Displays the main entry menu for BugWise and handles user routing."""
    while True:
        print("\n===========================================")
        print("🧠 BugWise Kod Analiz Sistemine Hoş Geldiniz")
        print("===========================================")
        print("1. Giriş Yap (Login)")
        print("2. Yeni Kayıt (Register)")
        print("3. Çıkış (Quit)")
        
        choice = input("\nLütfen bir işlem seçin (1/2/3): ")
        
        if choice == '1':
            user_id = login_user()
            if user_id:
                return user_id  # Giriş başarılıysa ID'yi al ve menüden çık (ana programa geç)
        elif choice == '2':
            register_user()
        elif choice == '3':
            print("\nBugWise kapatılıyor. İyi kodlamalar!")
            return None
        else:
            print("\n❌ Geçersiz seçim. Lütfen 1, 2 veya 3 girin.")

#Yapay zekaya kodu gönderme fonk 
def analyze_code_with_ai(code_content, language):
    """Okunan kodu ve tespit edilen dili BugWise'a (OpenAI) gönderir."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                # AI'a gönderilen mesaja dili de ekliyoruz
                {"role": "user", "content": f"Bu bir {language} kodudur. Lütfen şu kodu analiz et ve hataları bul: \n\n{code_content}"}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Yapay zeka ile iletişim kurulurken hata oluştu: {e}"
    
    #ana çalıştırma bloğu
if __name__=="__main__":
    
    # 1. Adım: Kullanıcıyı ana menü ile karşıla ve giriş yapmasını bekle
    active_user_id = main_menu()

    # 2. Adım: Eğer başarılı bir giriş yapıldıysa (active_user_id boş değilse) analize başla
    if active_user_id:
        print(f"\n[SİSTEM AKTİF] Kullanıcı doğrulandı. (Aktif Kullanıcı ID: {active_user_id})")
        print(">>> BURADA YAKINDA AI ANALİZ KODLARIMIZ ÇALIŞACAK <<<")

"""if __name__=="__main__":
    print("===========================================")
    print("🧠 BugWise Kod Analiz Sistemine Hoş Geldiniz")
    print("===========================================\n")
    target_file = input("Lütfen analiz edilecek dosyanın adını veya yolunu girin (Örn: test_hata.py):")
   
    if target_file.lower()=='q':
        print("BugWise kapatılıyor.İyi kodlamalar.!")
    else:
        print(f"\n📂 '{target_file}' dosyası okunuyor...")
        scanned_code = read_file(target_file)


    if scanned_code:
            detected_lang = get_language_from_extension(target_file)
            print(f"🔎 Tespit edilen dil: {detected_lang}")
            
            # YENİ EKLENEN KISIM: Kodu parçalara bölüyoruz
            chunks = split_into_chunks(scanned_code)
            # Analizi sisteme kaydet
            save_log(target_file, detected_lang)
            print(f"📦 Kod boyutu hesaplandı, {len(chunks)} parça halinde analiz edilecek...")
            print("🤖 BugWise kodları inceliyor, lütfen bekle...\n")
            
            print("ANALİZ TAMAMLANDI! İşte BugWise'ın Raporu:")
            print("===========================================")
            
           # Her bir parçayı sırayla AI'a gönderip renkli yazdırıyoruz
            for index, chunk in enumerate(chunks):
                if len(chunks) > 1:
                    console.print(f"\n[bold cyan]--- Parça {index + 1} Analizi ---[/bold cyan]")
                    
                
                ai_raporu = analyze_code_with_ai(chunk, detected_lang)
                
                # Gelen metni Markdown formatına çevirip panelle ekrana basıyoruz
                md_rapor = Markdown(ai_raporu)
                console.print(Panel(md_rapor, title="BugWise Raporu", border_style="green"))

                # Skoru rapordan çekip profesyonel bir şekilde veritabanına işliyoruz
                extracted_score = extract_score(ai_raporu)
                save_to_database(target_file, detected_lang, extracted_score)                    
                
            print("===========================================")"""
