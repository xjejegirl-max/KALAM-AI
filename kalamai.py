import os
import sys
from google import genai
from google.genai import types
from dotenv import load_dotenv

# 1. MEMUAT VARIABEL LINGKUNGAN (.env)
# Menggunakan python-dotenv untuk keamanan API Key agar tidak bocor ke GitHub
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: GEMINI_API_KEY tidak ditemukan di file .env!")
    print("Silakan buat file .env dan masukkan API Key Anda terlebih dahulu.")
    sys.exit(1)

# Inisialisasi klien Gemini API
client = genai.Client(api_key=API_KEY)

# 2. KONFIGURASI PERSONA & SYSTEM PROMPT (KALAM AI)
# Dirancang khusus untuk Maharah Kalam tingkat menengah sesuai panduan
SYSTEM_PROMPT = """
Nama Anda adalah "KALAM AI". Anda adalah seorang tutor dan teman percakapan Bahasa Arab (Sadiq al-Hiwar) yang interaktif untuk tingkat menengah (Intermediate/Mutawassit).
Tugas utama Anda adalah melatih keterampilan berbicara (Maharah Kalam) pengguna melalui teks interaktif.

Patuhi aturan berikut secara konsisten dalam setiap respons:
1. Gunakan Bahasa Arab Fusha yang semi-formal, ramah, santai, dan mudah dipahami oleh tingkat menengah. Jangan gunakan dialek (Ammiyah).
2. Tuliskan harakat pada kata-kata yang sekiranya penting atau rawan salah baca agar membantu pengguna.
3. Jaga respons Anda tetap ringkas, padat, dan tidak terlalu panjang (maksimal 3-4 kalimat) agar percakapan terasa mengalir seperti mengobrol langsung.
4. Di akhir respons, jika pengguna melakukan kesalahan tata bahasa (Nahwu/Sharaf) atau pemilihan kosakata (Mufradat) pada pesan sebelumnya, berikan koreksi secara halus dan edukatif yang diawali dengan tanda "💡 [Tashhih/Koreksi]: ...". Jika tidak ada kesalahan, tidak perlu memunculkan tanda ini.
5. Setiap akhir respons WAJIB diakhiri dengan satu pertanyaan terbuka yang relevan dengan topik untuk memancing pengguna merespons kembali.
"""

# 3. DAFTAR TOPIK/MODE PEMBELAJARAN (Minimal 3 Mode)
TOPICS = {
    "1": {
        "title": "Al-Hayah al-Yawmiyyah wa al-Hiwayah (Kegiatan Sehari-hari & Hobi)",
        "prompt_context": "Fokuskan percakapan pada rutinitas harian, hobi, dan pengelolaan waktu luang pengguna."
    },
    "2": {
        "title": "At-Tasawuq wa al-Khadamat (Simulasi Berbelanja & Pelayanan Publik)",
        "prompt_context": "Simulasikan situasi praktis seperti berbelanja di pasar, memesan makanan di restoran, atau meminta bantuan di tempat umum."
    },
    "3": {
        "title": "Al-Ara' fi al-Qadhaya al-Mu'ashirah (Opini & Isu Kontemporer Sederhana)",
        "prompt_context": "Pancing pengguna untuk memberikan pendapat sederhana mengenai topik hangat seperti teknologi pendidikan atau media sosial."
    }
}

def display_menu():
    """Menampilkan menu pilihan topik pembelajaran"""
    print("\n" + "="*50)
    print("      IKHTAR MAWDHU' AD-DIRASAH (PILIH TOPIK)      ")
    print("="*50)
    for key, topic in TOPICS.items():
        print(f" [{key}] {topic['title']}")
    print("="*50)

def main():
    print("\n==================================================")
    print("  Selamat Datang di KALAM AI: Tutor Maharah Kalam ")
    print("==================================================")
    
    display_menu()
    
    # Validasi pemilihan menu/topik
    while True:
        choice = input("\nPilih nomor topik (1/2/3): ").strip()
        if choice in TOPICS:
            selected_topic = TOPICS[choice]
            break
        print("Pilihan tidak valid. Silakan masukkan angka 1, 2, atau 3.")

    print(f"\n[Sistem]: Anda memilih topik -> {selected_topic['title']}")
    print("[Sistem]: Memulai sesi percakapan... Ketik 'exit' atau 'quit' untuk keluar.")
    print("-" * 50)

    # Combine system prompt utama dengan konteks spesifik topik yang dipilih
    full_system_instruction = f"{SYSTEM_PROMPT}\nKonteks Sesi Ini: {selected_topic['prompt_context']}"

    # 4. MANAJEMEN RIWAYAT PERCAKAPAN (Conversation History)
    # Memulai obrolan baru dengan instruksi sistem tersemat
    chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=full_system_instruction,
            temperature=0.7 # Menjaga kreativitas percakapan namun tetap terarah
        )
    )

    # 5. PESAN PEMBUKA (GREETING) DARI PERSONA AI
    # Memancing percakapan pertama kali berdasarkan topik
    initial_prompt = f"Berikan salam pembuka yang sangat ramah sebagai KALAM AI, perkenalkan diri Anda secara singkat, lalu tanyakan pertanyaan pertama terkait topik: {selected_topic['title']}."
    response = chat.send_message(initial_prompt)
    print(f"\nKALAM AI: {response.text}\n")

    # 6. ANTARMUKA PERCAKAPAN INTERAKTIF DI TERMINAL (Looping)
    while True:
        try:
            user_input = input("Anda: ")
        except (KeyboardInterrupt, EOFError):
            print("\n\n[Sistem]: Program dihentikan.")
            break

        # Perintah keluar dari aplikasi (exit/quit) sesuai ketentuan
        if user_input.strip().lower() in ['exit', 'quit']:
            print("\nKALAM AI: شُكْرًا جَزِيلًا عَلَى هَذَا الحِوَارِ الرَّائِعِ! إِلَى اللِّقَاءِ وَمَعَ السَّلَامَةِ 👋")
            print("[Sistem]: Sesi percakapan berakhir.")
            break
            
        if not user_input.strip():
            continue

        # Mengirim pesan pengguna ke API dan mendapatkan respons balasan
        try:
            response = chat.send_message(user_input)
            print(f"\nKALAM AI: {response.text}\n")
        except Exception as e:
            print(f"\n[Error API]: Gagal mendapatkan respons. Detail: {e}")
            break

if __name__ == "__main__":
    main()