import os
from dotenv import load_dotenv
from openai import OpenAI

# 1. .env dosyasını okumaya çalışıyoruz
load_dotenv()

# 2. Şifreyi zorla değişkene çekiyoruz
GIZLI_SIFRE = os.getenv("OPENAI_API_KEY")

# 3. Dedektiflik Testi: Sistem şifreyi görebiliyor mu?
if GIZLI_SIFRE:
    print(f"🔎 SİSTEM KONTROLÜ: Şifre başarıyla okundu! (İlk karakterler: {GIZLI_SIFRE[:10]}...)")
else:
    print("❌ SİSTEM KONTROLÜ BAŞARISIZ: .env dosyasından şifre gelmiyor! (Değer: None)")

try:
    # 4. Şifreyi OpenAI'a 'api_key' parametresi ile açıkça ve zorla veriyoruz
    client = OpenAI(api_key=GIZLI_SIFRE)
    
    print("🤖 Yapay zekaya bağlanılıyor...\n")
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Sen Kevser'in geliştirdiği BugWise adında bir asistan botusun. Çok kısa ve heyecanlı bir şekilde kendini tanıt."},
            {"role": "user", "content": "Merhaba BugWise, uyanabildin mi? Bağlantımız nasıl?"}
        ]
    )
    
    print("✅ BAĞLANTI BAŞARILI! İşte yapay zekanın cevabı:\n")
    print(response.choices[0].message.content)
    print("\n------------------------------------------------")

except Exception as e:
    print(f"\n❌ Bir hata oluştu: {e}")