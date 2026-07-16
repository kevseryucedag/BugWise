import os
from dotenv import load_dotenv
from openai import OpenAI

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

Gereksiz sohbetlerden kaçın ("Merhaba", "İşte rapor" gibi giriş/çıkış cümleleri KULLANMA). Doğrudan yukarıdaki başlıklarla analize başla. Profosyonel bir yazılım mühendisi olduğunu unutma!
"""

#Dosya okuma fonk
def read_file(file_path):
    """Belirtilen yoldaki dosyanın içeriğini okur ve metin olarak döner."""
    try:
        with open(file_path,'r',encoding='utf_8') as file:
            content =file.read()
            return content
    except FileNotFoundError:
        print(f"HATA: '{file_path}' konumunda bir dosya bulunamadı.")
    except Exception as e:
        print(f"Dosya okunurken beklenmedik bir hata oluştu: {e}")
        return None
    
#Yapay zekaya kodu gönderme fonk 
def analyze_code_with_ai(code_content):
    """Okunan kodu BugWise'a (OpenAI) gönderir ve analiz sonucu alır."""
    try:
        response=client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role":"system","content": SYSTEM_PROMPT},
                {"role": "user","content":f"Lütfen şu kodu analiz et ve hataları bul: \n\n{code_content}"}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Yapay zeka ile iletişim kurulurken hata oluştu: {e}"
    
    #ana çalıştırma bloğu
if __name__=="__main__":
    print("🧠 BugWise Ana Sistemi Başlatılıyor...")
    #test için test1.py kullanıyorum
    target_file = input("Lütfen analiz edilecek dosyanın adını veya yolunu girin (Örn: test_hata.py):")

    print(f"📂 '{target_file}' dosyası okunuyor...")
    scanned_code = read_file(target_file)

    if scanned_code:
        print("🤖 BugWise kodları inceliyor, lütfen bekle...\n")
        #okunan kodu yapay zekaya gönderiyorum
        ai_raporu=analyze_code_with_ai(scanned_code)
        print("ANALİZ TAMAMLANDI! İşte BugWise'ın Raporu:")
        print("===========================================")
        print(ai_raporu)
        print("===========================================")
