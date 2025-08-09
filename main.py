import pygame
import sys
import time
import logging

# --- 1. PENGATURAN LOGGING ---
# Mengatur format log agar lebih informatif
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
    )

# --- 2. KONFIGURASI VISUAL & LABIRIN ---
UKURAN_SEL = 40
DELAY_VISUAL = 0.05

# Palet Warna UI
WARNA_LATAR = (30, 30, 30)          # Abu-abu sangat gelap
WARNA_JALUR = (60, 60, 60)          # Abu-abu gelap
WARNA_DINDING = (139, 69, 19)       # Coklat Kayu
WARNA_MULAI = (220, 20, 60)         # Merah Crimson
WARNA_AKHIR = (50, 205, 50)         # Hijau Limau
WARNA_DIKUNJUNGI = (0, 100, 150)    # Biru Laut Dalam
WARNA_PATH_AKTIF = (135, 206, 250)  # Biru Langit (untuk path yang sedang dieksplorasi)
WARNA_SOLUSI = (255, 215, 0)        # Emas

# Konfigurasi Font
pygame.font.init()
FONT_UI = pygame.font.SysFont('Consolas', 22)
FONT_STATUS = pygame.font.SysFont('Consolas', 26, bold=True)

# Struktur Labirin
labirin = [
    ['#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#'],
    ['S', ' ', ' ', ' ', '#', ' ', ' ', ' ', ' ', ' ', ' ', '#', ' ', ' ', '#'],
    ['#', '#', '#', ' ', '#', ' ', '#', '#', '#', '#', ' ', '#', ' ', '#', '#'],
    ['#', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', '#', ' ', ' ', ' ', ' ', '#'],
    ['#', ' ', '#', '#', '#', ' ', '#', '#', ' ', '#', '#', '#', '#', ' ', '#'],
    ['#', ' ', ' ', ' ', '#', ' ', ' ', '#', ' ', ' ', ' ', '#', ' ', ' ', 'E'],
    ['#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#'],
]


# --- 3. FUNGSI-FUNGSI BANTUAN ---

def cari_titik(labirin_data, karakter):
    """Mencari koordinat (baris, kolom) dari sebuah karakter."""
    for i, baris in enumerate(labirin_data):
        if karakter in baris:
            return (i, baris.index(karakter))
    return None

def gambar_teks(layar, teks, posisi, font, warna):
    """Fungsi untuk merender dan menampilkan teks di layar."""
    objek_teks = font.render(teks, True, warna)
    layar.blit(objek_teks, posisi)

# --- 4. FUNGSI PENGGAMBARAN UTAMA (UI) ---

def gambar_semua(layar, status_program, path_aktif, dikunjungi, solusi_path):
    """Menggambar seluruh elemen visual ke layar."""
    layar.fill(WARNA_LATAR)

    # Gambar labirin
    for i, baris in enumerate(labirin):
        for j, sel in enumerate(baris):
            rect = pygame.Rect(j * UKURAN_SEL, i * UKURAN_SEL, UKURAN_SEL, UKURAN_SEL)
            warna_sel = WARNA_JALUR
            if (i, j) in dikunjungi:
                warna_sel = WARNA_DIKUNJUNGI
            if sel == '#':
                warna_sel = WARNA_DINDING
            elif sel == 'S':
                warna_sel = WARNA_MULAI
            elif sel == 'E':
                warna_sel = WARNA_AKHIR
            pygame.draw.rect(layar, warna_sel, rect)

    # Gambar path yang sedang dieksplorasi (lebih terang)
    for (i, j) in path_aktif:
        rect = pygame.Rect(j * UKURAN_SEL, i * UKURAN_SEL, UKURAN_SEL, UKURAN_SEL)
        pygame.draw.rect(layar, WARNA_PATH_AKTIF, rect, 3)

    # Gambar jalur solusi jika sudah ditemukan
    if solusi_path:
        pygame.draw.lines(layar, WARNA_SOLUSI, False, 
                          [(j * UKURAN_SEL + UKURAN_SEL//2, i * UKURAN_SEL + UKURAN_SEL//2) for i, j in solusi_path], 6)

    # Gambar UI Teks
    lebar_layar = layar.get_width()
    tinggi_layar = layar.get_height()
    
    # Status Teks
    if status_program == 'SIAP':
        gambar_teks(layar, "STATUS: SIAP", (10, tinggi_layar + 10), FONT_STATUS, (255, 255, 255))
    elif status_program == 'MENCARI...':
        gambar_teks(layar, "STATUS: MENCARI...", (10, tinggi_layar + 10), FONT_STATUS, (255, 165, 0))
    elif status_program == 'SOLUSI DITEMUKAN!':
        info_solusi = f"STATUS: SOLUSI DITEMUKAN! (Panjang: {len(solusi_path)})"
        gambar_teks(layar, info_solusi, (10, tinggi_layar + 10), FONT_STATUS, (0, 255, 0))
    else: # Tidak ada jalur
        gambar_teks(layar, "STATUS: TIDAK ADA JALUR", (10, tinggi_layar + 10), FONT_STATUS, (255, 0, 0))

    # Instruksi
    instruksi = "[S] Mulai  |  [R] Reset  |  [Q] Keluar"
    pos_instruksi = (lebar_layar - FONT_UI.size(instruksi)[0] - 10, tinggi_layar + 10)
    gambar_teks(layar, instruksi, pos_instruksi, FONT_UI, (200, 200, 200))
    
    pygame.display.flip()


# --- 5. FUNGSI UTAMA PROGRAM ---

def main():
    """Fungsi utama untuk menjalankan program."""
    setup_logging()
    pygame.init()

    logging.info("Program dimulai.")
    
    baris_max = len(labirin)
    kolom_max = len(labirin[0])
    lebar_layar = kolom_max * UKURAN_SEL
    tinggi_layar_labirin = baris_max * UKURAN_SEL
    tinggi_total = tinggi_layar_labirin + 60 # Tambahan ruang untuk UI bawah

    layar = pygame.display.set_mode((lebar_layar, tinggi_total))
    pygame.display.set_caption("Visualisasi Pathfinding DFS (v2.0)")

    titik_mulai = cari_titik(labirin, 'S')
    titik_akhir = cari_titik(labirin, 'E')

    if not titik_mulai or not titik_akhir:
        logging.error("Titik 'S' atau 'E' tidak ditemukan. Program berhenti.")
        pygame.quit()
        sys.exit()

    logging.info(f"Labirin dimuat ({baris_max}x{kolom_max}). Mulai: {titik_mulai}, Akhir: {titik_akhir}")
    
    # Variabel untuk mengatur state
    status_program = 'SIAP' # 'SIAP', 'MENCARI...', 'SOLUSI DITEMUKAN!', 'TIDAK ADA JALUR'
    
    # Variabel untuk algoritma DFS
    tumpukan = []
    dikunjungi = set()
    solusi_path = []
    path_aktif = []

    running = True
    while running:
        # --- Event Handler ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                if event.key == pygame.K_s and status_program == 'SIAP':
                    status_program = 'MENCARI...'
                    tumpukan = [(titik_mulai, [titik_mulai])]
                    dikunjungi = {titik_mulai}
                    solusi_path = []
                    logging.info("Pencarian dimulai oleh pengguna.")
                if event.key == pygame.K_r and status_program in ['SOLUSI DITEMUKAN!', 'TIDAK ADA JALUR']:
                    status_program = 'SIAP'
                    tumpukan, dikunjungi, solusi_path, path_aktif = [], set(), [], []
                    logging.info("Program di-reset oleh pengguna.")

        # --- Logika DFS (hanya berjalan saat status 'MENCARI...') ---
        if status_program == 'MENCARI...':
            if tumpukan:
                (pos, path_aktif) = tumpukan.pop()
                
                if pos == titik_akhir:
                    status_program = 'SOLUSI DITEMUKAN!'
                    solusi_path = path_aktif
                    logging.info(f"Solusi ditemukan dengan panjang {len(solusi_path)} langkah.")
                    logging.debug(f"Koordinat jalur: {solusi_path}")
                
                # Cek 4 arah pergerakan
                for dr, dk in [(0, 1), (1, 0), (0, -1), (-1, 0)]: # Kanan, Bawah, Kiri, Atas
                    pos_baru = (pos[0] + dr, pos[1] + dk)
                    if (0 <= pos_baru[0] < baris_max and
                        0 <= pos_baru[1] < kolom_max and
                        labirin[pos_baru[0]][pos_baru[1]] != '#' and
                        pos_baru not in dikunjungi):
                        
                        dikunjungi.add(pos_baru)
                        tumpukan.append((pos_baru, path_aktif + [pos_baru]))
            else: # Tumpukan kosong tapi tujuan belum tercapai
                status_program = 'TIDAK ADA JALUR'
                logging.warning("Pencarian selesai. Tidak ada jalur yang ditemukan.")
        
        # --- Gambar semua elemen ---
        gambar_semua(layar, status_program, path_aktif, dikunjungi, solusi_path)

        # Delay agar tidak terlalu cepat
        if status_program == 'MENCARI...':
            time.sleep(DELAY_VISUAL)

    logging.info("Program ditutup.")
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()