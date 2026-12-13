import pygame
import os
import sys
import math
import random
import naskah as N

# ==========================================
# 1. PENGATURAN DASAR, WARNA & ASET
# ==========================================
pygame.init()
W, H = 640, 480
layar_penuh = False
layar = pygame.display.set_mode((W, H), pygame.RESIZABLE)
kanvas = pygame.Surface((W, H))
pygame.display.set_caption("WIRA NUSA — 10 NOVEMBER")
jam = pygame.time.Clock()

FOLDER_GAME = os.path.dirname(os.path.abspath(__file__))
FOLDER_ASET = os.path.join(FOLDER_GAME, "assets")

HITAM = (0, 0, 0)
PUTIH = (245, 245, 245)
ABU = (145, 145, 145)
MERAH = (230, 55, 65)
EMAS = (255, 210, 80)
HIJAU = (70, 180, 95)
JINGGA = (255, 185, 75)
BIRU = (40, 155, 255)
BIRU_BENDERA = (33, 70, 139)
MERAH_BENDERA = (174, 28, 40)

SHEET_BUDI = "Budi’s Independence Fighter Sprite Sheet.png"
SHEET_SARI = "Indonesian Freedom Fighter Sprite Sheet.png"
SHEET_BELANDA = "Dutch Officer Pixel Sprite Sheet.png"
SHEET_HARIYONO = "Hariyono Sprite Sheet.png"

POTRET_KARAKTER = {
    "Budi": (SHEET_BUDI, 2),
    "Sari": (SHEET_SARI, 2),
    "Perwira Belanda": (SHEET_BELANDA, 2),
    "Ploegman": (SHEET_BELANDA, 2),
    "Hariyono": (SHEET_HARIYONO, 3),
}

LABEL_PANAH = {
    pygame.K_UP: "↑",
    pygame.K_DOWN: "↓",
    pygame.K_LEFT: "←",
    pygame.K_RIGHT: "→",
}
TOMBOL_LANJUT = (pygame.K_RETURN, pygame.K_SPACE)

cache_gambar = {}
cache_sprite = {}


def cari_file_font():
    kata_kunci = ("pixel", "start2p", "8bit", "arcade")
    for folder in (FOLDER_ASET, FOLDER_GAME):
        if os.path.isdir(folder):
            for nama in sorted(os.listdir(folder)):
                nama_kecil = nama.lower()
                if nama_kecil.endswith(".ttf") and any(k in nama_kecil for k in kata_kunci):
                    return os.path.join(folder, nama)
    return None


LOKASI_FONT = cari_file_font()


def buat_font(ukuran):
    if LOKASI_FONT:
        try:
            return pygame.font.Font(LOKASI_FONT, max(8, int(round(ukuran * 0.78))))
        except Exception:
            pass
    return pygame.font.SysFont("Courier New", ukuran, bold=True)


HURUF = buat_font(16)
KECIL = buat_font(12)
JUDUL = buat_font(30)
BESAR = buat_font(21)


def muat_gambar(nama_file):
    if nama_file in cache_gambar:
        return cache_gambar[nama_file]

    path = os.path.join(FOLDER_ASET, nama_file)
    if not os.path.isfile(path) and os.path.isdir(FOLDER_ASET):
        rapikan = lambda s: s.replace("#U2019", "’").replace("#u2019", "’").replace("'", "’").casefold()
        for f in os.listdir(FOLDER_ASET):
            if rapikan(f) == rapikan(nama_file):
                path = os.path.join(FOLDER_ASET, f)
                break

    try:
        cache_gambar[nama_file] = pygame.image.load(path).convert_alpha() if os.path.isfile(path) else None
    except Exception:
        cache_gambar[nama_file] = None
    return cache_gambar[nama_file]


def muat_sprite(nama_sheet, indeks, ukuran=(74, 98), pad=2):
    if nama_sheet not in cache_sprite:
        sheet = muat_gambar(nama_sheet)
        potongan = []
        if sheet:
            sw, sh = sheet.get_size()
            for baris in range(4):
                y0 = round(baris * sh / 4)
                y1 = round((baris + 1) * sh / 4)
                for kolom in range(4):
                    x0 = round(kolom * sw / 4)
                    x1 = round((kolom + 1) * sw / 4)
                    sel = sheet.subsurface((x0, y0, max(1, x1 - x0), max(1, y1 - y0))).copy().convert_alpha()
                    batas = sel.get_bounding_rect()
                    if batas.w > 0 and batas.h > 0:
                        sel = sel.subsurface(batas.inflate(pad * 2, pad * 2).clip(sel.get_rect())).copy()
                    potongan.append(sel)
        cache_sprite[nama_sheet] = potongan or [None]

    frame = cache_sprite[nama_sheet][indeks % len(cache_sprite[nama_sheet])]
    if not frame:
        kotak = pygame.Surface(ukuran, pygame.SRCALPHA)
        pygame.draw.rect(kotak, (120, 70, 35), kotak.get_rect())
        return kotak

    skala = min(ukuran[1] / max(1, frame.get_height()), ukuran[0] / max(1, frame.get_width()))
    lebar_baru = max(1, int(round(frame.get_width() * skala)))
    tinggi_baru = max(1, int(round(frame.get_height() * skala)))
    return pygame.transform.scale(frame, (lebar_baru, tinggi_baru))


def sesuaikan_gambar(gambar, ukuran, mode_penuh=False):
    if not gambar:
        return pygame.Surface(ukuran, pygame.SRCALPHA)
    pilih = max if mode_penuh else min
    skala = pilih(ukuran[0] / max(1, gambar.get_width()), ukuran[1] / max(1, gambar.get_height()))
    nw = max(1, int(round(gambar.get_width() * skala)))
    nh = max(1, int(round(gambar.get_height() * skala)))
    hasil = pygame.transform.scale(gambar, (nw, nh))

    if mode_penuh:
        return hasil.subsurface(((nw - ukuran[0]) // 2, (nh - ukuran[1]) // 2, ukuran[0], ukuran[1])).copy()

    wadah = pygame.Surface(ukuran, pygame.SRCALPHA)
    wadah.blit(hasil, ((ukuran[0] - nw) // 2, (ukuran[1] - nh) // 2))
    return wadah


def buat_sprite_peluru(biru=False):
    surf = pygame.Surface((10, 22), pygame.SRCALPHA)
    if biru:
        warna = ((150, 225, 255), (45, 165, 255), (30, 140, 245), (185, 235, 255), (25, 115, 220), (95, 195, 255), (15, 80, 175))
    else:
        warna = ((255, 225, 110), (235, 195, 70), (215, 220, 228), (250, 250, 255), (195, 145, 45), (240, 195, 80), (140, 100, 25))
    bagian = [(4, 0, 2, 3), (3, 3, 4, 3), (3, 6, 4, 8), (4, 6, 2, 8), (2, 14, 6, 7), (3, 14, 2, 7), (2, 21, 6, 1)]
    for w, rect in zip(warna, bagian):
        pygame.draw.rect(surf, w, rect)
    return pygame.transform.rotate(surf, 180)


SPRITE_PELURU = buat_sprite_peluru(False)
SPRITE_PELURU_BIRU = buat_sprite_peluru(True)


# ==========================================
# 2. FUNGSI BANTU GAMBAR & TEKS
# ==========================================
def buat_teks(teks, font=HURUF, warna=PUTIH):
    return font.render(str(teks), True, warna)


def gambar_kotak(rect, isi=HITAM, garis=PUTIH, tebal=3):
    pygame.draw.rect(kanvas, isi, rect)
    pygame.draw.rect(kanvas, garis, rect, tebal)


def tempel_tengah(gambar, x, y):
    kanvas.blit(gambar, (int(x - gambar.get_width() / 2), int(y - gambar.get_height() / 2)))


def gambar_header(judul, subjudul=""):
    kanvas.blit(buat_teks(judul, JUDUL), (20, 12))
    if subjudul:
        kanvas.blit(buat_teks(subjudul, KECIL), (22, 50))


def bungkus_teks(teks, font, lebar_maks):
    hasil = []
    baris = ""
    for kata in str(teks).split():
        uji = (baris + " " + kata).strip()
        if font.size(uji)[0] <= lebar_maks:
            baris = uji
        else:
            if baris:
                hasil.append(baris)
            baris = kata
    if baris:
        hasil.append(baris)
    return hasil


def gambar_teks_bungkus(teks, x, y, lebar_maks, font=HURUF, warna=PUTIH, spasi=4):
    baris_teks = bungkus_teks(teks, font, lebar_maks)
    for i, baris in enumerate(baris_teks):
        kanvas.blit(buat_teks(baris, font, warna), (x, y + i * (font.get_height() + spasi)))


def gambar_teks_tengah(teks, y, font=HURUF, warna=PUTIH, alpha=None):
    surf = buat_teks(teks, font, warna)
    if alpha is not None:
        surf = surf.convert_alpha()
        surf.set_alpha(alpha)
    kanvas.blit(surf, (W // 2 - surf.get_width() // 2, y))


def baca_gerak_wasd():
    tombol = pygame.key.get_pressed()
    dx = (tombol[pygame.K_d] or tombol[pygame.K_RIGHT]) - (tombol[pygame.K_a] or tombol[pygame.K_LEFT])
    dy = (tombol[pygame.K_s] or tombol[pygame.K_DOWN]) - (tombol[pygame.K_w] or tombol[pygame.K_UP])
    if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071
    return dx, dy


# ==========================================
# 3. VARIABEL STATE PERMAINAN
# ==========================================
keadaan = "TITLE"
bonus_selesai = False

# Dialog & Pilihan
daftar_dialog = []
indeks_dialog = 0
halaman_dialog = 0
indeks_huruf = 0
waktu_huruf = 0
state_setelah_dialog = ""

daftar_pilihan = []
indeks_pilihan = 0
konteks_pilihan = ""
pilihan3_terakhir = "Gema"
skor = {"Nyali": 0, "Harapan": 0, "Gema": 0}

# Intro Bab
intro_judul = ""
intro_subjudul = ""
intro_lanjut = ""
waktu_intro = 0

# Battle
nomor_battle = 0
mode_battle = "dodge"
waktu_battle = 0
state_setelah_battle = ""
nyawa = 3
mode_bonus_aktif = False
pemain_sedang_gerak = False
pemain_battle = pygame.Rect(W // 2 - 10, 385, 20, 22)
pengejar_battle = pygame.Rect(0, 0, 28, 36)
daftar_peluru = []
barang_battle = []
jumlah_barang_battle = 0

# Battle Sinyal & Pola
nilai_sinyal = 100.0
jawaban_sinyal = ""
indeks_soal = 0
jeda_sinyal = 0
soal_sinyal = []
pesan_sinyal = ""

ronde_pola = 0
urutan_pola = []
input_pola = []
pesan_pola = ""

# Peta Desa & Labirin Bonus
PETA_DESA = muat_gambar("map_panorama.png")
LEBAR_DESA, TINGGI_DESA = PETA_DESA.get_size() if PETA_DESA else (1536, 858)
_mask_desa_asli = muat_gambar("walkable_mask.png")
MASK_DESA = pygame.transform.scale(_mask_desa_asli, (LEBAR_DESA, TINGGI_DESA)) if _mask_desa_asli else None

PETA_BONUS = muat_gambar("Hotel Yamato Bonus Chapter Map.png")
LEBAR_BONUS, TINGGI_BONUS = PETA_BONUS.get_size() if PETA_BONUS else (1678, 937)
_mask_bonus_asli = muat_gambar("Hotel Yamato Walkable Mask.png")
MASK_BONUS = pygame.transform.scale(_mask_bonus_asli, (LEBAR_BONUS, TINGGI_BONUS)) if _mask_bonus_asli else None

pemain_peta = pygame.Rect(0, 0, 18, 14)
mode_peta = "kentongan"
arah_peta = 0
animasi_peta = 0
kentongan_ketemu = False
pesan_peta = ""
objek_kentongan = None
daftar_obat = []
jumlah_obat = 0
waktu_reset_peta = 0
patroli_desa = []

pemain_labirin = pygame.Rect(0, 0, 16, 12)
arah_labirin = 0
animasi_labirin = 0
penjaga_labirin = []
pesan_labirin = ""
awal_labirin = (int(LEBAR_BONUS * 0.055), int(TINGGI_BONUS * 0.90))
tujuan_labirin = (int(LEBAR_BONUS * 0.93), int(TINGGI_BONUS * 0.15))


# ==========================================
# 4. LOGIKA DIALOG, PILIHAN & INTRO
# ==========================================
def mulai_dialog(baris, state_berikutnya):
    global daftar_dialog, indeks_dialog, halaman_dialog, indeks_huruf, waktu_huruf, state_setelah_dialog
    daftar_dialog = baris
    indeks_dialog = 0
    halaman_dialog = 0
    indeks_huruf = 0
    waktu_huruf = 0
    state_setelah_dialog = state_berikutnya
    return "DIALOG"


def ambil_dialog_sekarang():
    if not daftar_dialog or indeks_dialog >= len(daftar_dialog):
        return None
    item = daftar_dialog[indeks_dialog]
    pembicara = item[0]
    pesan = str(item[1])
    latar = muat_gambar(item[2] if len(item) > 2 else "Background chapter 1.jpg")
    potret = muat_sprite(*POTRET_KARAKTER[pembicara], ukuran=(118, 118)) if pembicara in POTRET_KARAKTER else None
    return pembicara, pesan, potret, latar


def ambil_halaman_dialog():
    data = ambil_dialog_sekarang()
    if not data:
        return "", 0, 1
    pembicara, pesan, potret, _ = data
    if pembicara.lower() != "narator" and not (pesan.startswith('"') and pesan.endswith('"')):
        pesan = f'"{pesan}"'
    lebar_teks = 444 if potret else 560
    baris = bungkus_teks(pesan, HURUF, lebar_teks)
    total_halaman = max(1, math.ceil(len(baris) / 4))
    hal = halaman_dialog % total_halaman
    return " ".join(baris[hal * 4:hal * 4 + 4]), hal, total_halaman


def lanjutkan_dialog():
    global indeks_dialog, halaman_dialog, indeks_huruf, waktu_huruf
    if not ambil_dialog_sekarang():
        return state_setelah_dialog
    teks_hal, _, total_hal = ambil_halaman_dialog()
    if indeks_huruf < len(teks_hal):
        indeks_huruf = len(teks_hal)
        return "DIALOG"
    if halaman_dialog + 1 < total_hal:
        halaman_dialog += 1
    else:
        halaman_dialog = 0
        indeks_dialog += 1
    indeks_huruf = 0
    waktu_huruf = 0
    return state_setelah_dialog if indeks_dialog >= len(daftar_dialog) else "DIALOG"


def mulai_pilihan(bab):
    global konteks_pilihan, daftar_pilihan, indeks_pilihan
    konteks_pilihan = f"CHAPTER {bab}"
    daftar_pilihan = N.PILIHAN[bab][:]
    indeks_pilihan = 0
    return "CHOICE"


def pilih_opsi(indeks=None):
    global indeks_pilihan, pilihan3_terakhir
    if indeks is not None:
        indeks_pilihan = indeks
    kategori = ("Nyali", "Harapan", "Gema")[indeks_pilihan]
    skor[kategori] += 1

    if konteks_pilihan == "CHAPTER 1":
        batas, tujuan = [(2, "B1_BATTLE2"), (3, "B1_BATTLE3"), (5, "B1_MAP")][indeks_pilihan]
        return mulai_dialog(N.CABANG1[indeks_pilihan][:batas], tujuan)
    if konteks_pilihan == "CHAPTER 2":
        batas, tujuan = [(6, "B2_MAP5"), (6, "B2_BATTLE6"), (4, "B2_BATTLE7")][indeks_pilihan]
        return mulai_dialog(N.CABANG2[indeks_pilihan][:batas], tujuan)

    pilihan3_terakhir = kategori
    return mulai_dialog(N.CABANG3[indeks_pilihan], f"C3_BATTLE{8 + indeks_pilihan}")


def mulai_intro(judul, subjudul, state_berikutnya):
    global intro_judul, intro_subjudul, intro_lanjut, waktu_intro
    intro_judul = judul
    intro_subjudul = subjudul
    intro_lanjut = state_berikutnya
    waktu_intro = 0
    return "CHAPTER_INTRO"


def tentukan_ending():
    nilai_tertinggi = max(skor.values())
    seri = [k for k, v in skor.items() if v == nilai_tertinggi]
    if "Gema" in seri:
        hasil = "Gema"
    elif len(seri) == 1:
        hasil = seri[0]
    elif pilihan3_terakhir in seri:
        hasil = pilihan3_terakhir
    else:
        hasil = "Harapan"
    return mulai_dialog(N.ENDING[hasil], "END")


# ==========================================
# 5. LOGIKA BATTLE
# ==========================================
def buat_soal_matematika():
    daftar = []
    for i in range(10):
        if i < 2:
            a, b = random.randint(10, 45), random.randint(5, 25)
            op = random.choice(["+", "-"])
            daftar.append((f"{a} {op} {b}", a + b if op == "+" else a - b))
        elif i < 4:
            a, b = random.randint(3, 12), random.randint(3, 12)
            daftar.append((f"{a} × {b}", a * b))
        elif i < 6:
            b = random.randint(2, 9)
            a = b * random.randint(3, 12)
            daftar.append((f"{a} ÷ {b}", a // b))
        elif i < 8:
            b, c = random.randint(3, 8), random.randint(2, 5)
            op = random.choice(["+", "-"])
            a = random.randint(8, 25) if op == "+" else b * c + random.randint(8, 25)
            daftar.append((f"{a} {op} {b} × {c}", a + b * c if op == "+" else a - b * c))
        else:
            b = random.randint(5, 25)
            op = random.choice(["+", "-"])
            a = random.randint(20, 60) if op == "+" else b + random.randint(20, 60)
            daftar.append((f"{a} {op} {b}", a + b if op == "+" else a - b))
    return daftar


def mulai_battle(nomor, mode="dodge", state_berikutnya="BATTLE_WIN", bonus=False):
    global nomor_battle, mode_battle, waktu_battle, state_setelah_battle, nyawa
    global mode_bonus_aktif, pemain_sedang_gerak, daftar_peluru, barang_battle, jumlah_barang_battle
    global nilai_sinyal, jawaban_sinyal, indeks_soal, jeda_sinyal, soal_sinyal, pesan_sinyal
    global ronde_pola, urutan_pola, input_pola, pesan_pola

    nomor_battle = nomor
    mode_battle = mode
    waktu_battle = 0
    state_setelah_battle = state_berikutnya
    mode_bonus_aktif = bonus
    nyawa = 3
    pemain_sedang_gerak = False
    daftar_peluru = []
    barang_battle = []
    jumlah_barang_battle = 0
    pemain_battle.center = (W // 2, 370)
    pengejar_battle.center = (W // 2, 125)

    if mode == "signal":
        nilai_sinyal = 100.0
        jawaban_sinyal = ""
        indeks_soal = 0
        jeda_sinyal = 0
        pesan_sinyal = ""
        soal_sinyal = buat_soal_matematika()
    elif mode == "pattern":
        ronde_pola = 0
        input_pola = []
        pesan_pola = ""
        urutan_pola = [random.choice(list(LABEL_PANAH)) for _ in range(3)]
    return "BATTLE"


def perbarui_battle():
    global waktu_battle, jeda_sinyal, nilai_sinyal, pemain_sedang_gerak, nyawa, jumlah_barang_battle
    waktu_battle += 1

    if mode_battle == "signal":
        if jeda_sinyal > 0:
            jeda_sinyal -= 1
        else:
            pengurang = 0.045 if pesan_sinyal.startswith("SALAH") else 0.025
            nilai_sinyal = max(0.0, nilai_sinyal - pengurang)
        return "BATTLE_LOSE" if nilai_sinyal <= 0 else "BATTLE"

    if mode_battle == "pattern":
        return "BATTLE"

    dx, dy = baca_gerak_wasd()
    pemain_sedang_gerak = (dx != 0 or dy != 0)
    pemain_battle.move_ip(int(round(dx * 4.2)), int(round(dy * 4.2)))

    if mode_bonus_aktif:
        pemain_battle.clamp_ip(pygame.Rect(145, 180, 350, 215))
        if waktu_battle % 18 == 0:
            mx = W // 2 + int(math.sin(waktu_battle * 0.04) * 95)
            daftar_peluru.append(pygame.Rect(mx - 3, 155, 7, 17))
            daftar_peluru.append(pygame.Rect(random.randint(155, 485), 170, 7, 17))
            daftar_peluru.append(pygame.Rect(random.randint(155, 485), 170, 7, 17))
        for peluru in daftar_peluru[:]:
            peluru.y += 4
            if peluru.colliderect(pemain_battle) and pemain_sedang_gerak:
                daftar_peluru.remove(peluru)
                nyawa = max(0, nyawa - 1)
            elif peluru.y > 400:
                daftar_peluru.remove(peluru)
        if nyawa <= 0:
            return "BATTLE_LOSE"
        return "BATTLE_WIN" if waktu_battle >= 1200 else "BATTLE"

    pemain_battle.clamp_ip(pygame.Rect(95, 105, 450, 290))
    if waktu_battle % 20 == 0:
        jumlah_tembak = 4 if mode_battle == "dodge" else 2
        for _ in range(jumlah_tembak):
            daftar_peluru.append(pygame.Rect(random.randint(105, 530), 95, 7, 17))

    if mode_battle in ("medicine", "rescue") and waktu_battle % 95 == 0 and jumlah_barang_battle < 3:
        barang_battle.append(pygame.Rect(random.randint(115, 515), random.randint(125, 365), 16, 16))

    if mode_battle == "medicine":
        if pengejar_battle.x < pemain_battle.x:
            pengejar_battle.x += 2
        elif pengejar_battle.x > pemain_battle.x:
            pengejar_battle.x -= 2
        if pengejar_battle.y < pemain_battle.y:
            pengejar_battle.y += 1
        elif pengejar_battle.y > pemain_battle.y:
            pengejar_battle.y -= 1
        if pengejar_battle.colliderect(pemain_battle):
            nyawa = max(0, nyawa - 1)
            pengejar_battle.center = (random.randint(110, 530), random.randint(110, 180))

    for barang in barang_battle[:]:
        if barang.colliderect(pemain_battle):
            barang_battle.remove(barang)
            jumlah_barang_battle += 1

    for peluru in daftar_peluru[:]:
        peluru.y += 5
        if peluru.colliderect(pemain_battle):
            daftar_peluru.remove(peluru)
            nyawa = max(0, nyawa - 1)
        elif peluru.y > 405:
            daftar_peluru.remove(peluru)

    if mode_battle in ("medicine", "rescue") and jumlah_barang_battle >= 3:
        return "BATTLE_WIN"
    if nyawa <= 0:
        return "BATTLE_LOSE"
    if waktu_battle >= 1200:
        return "BATTLE_WIN" if mode_battle == "dodge" else "BATTLE_LOSE"
    return "BATTLE"


# ==========================================
# 6. LOGIKA PETA DESA & LABIRIN BONUS
# ==========================================
def cek_jalur_aman(mask, kotak, margin, fungsi_cadangan):
    y = kotak.bottom - 2
    for x in (kotak.left + margin, kotak.centerx, kotak.right - margin):
        if mask is None:
            if not fungsi_cadangan(x, y):
                return False
        else:
            ix, iy = int(round(x)), int(round(y))
            if not (0 <= ix < mask.get_width() and 0 <= iy < mask.get_height()):
                return False
            warna = mask.get_at((ix, iy))
            if not (warna[0] > 180 and warna[1] > 180 and warna[2] > 180):
                return False
    return True


def jalur_desa_aman(kotak):
    return cek_jalur_aman(MASK_DESA, kotak, 5, lambda x, y: 40 <= x <= LEBAR_DESA - 40 and 515 <= y <= 585)


def jalur_bonus_aman(kotak):
    return cek_jalur_aman(MASK_BONUS, kotak, 3, lambda x, y: 0 <= x < LEBAR_BONUS and 0 <= y < TINGGI_BONUS)


def cari_titik_acak(lebar_map, tinggi_map, fungsi_cek, ukuran, jauh_dari=None, jarak_min=0, percobaan=1500):
    for _ in range(percobaan):
        x = random.randint(8, lebar_map - 8)
        y = random.randint(8, tinggi_map - 8)
        kotak = pygame.Rect(0, 0, ukuran[0], ukuran[1])
        kotak.center = (x, y)
        if fungsi_cek(kotak):
            if not jauh_dari or math.hypot(x - jauh_dari[0], y - jauh_dari[1]) >= jarak_min:
                return (float(x), float(y))
    return (180.0, 800.0) if fungsi_cek is jalur_desa_aman else (float(LEBAR_BONUS // 2), float(TINGGI_BONUS // 2))


def cari_titik_aman_terdekat(titik):
    for jarak in range(0, 261, 4):
        for dx in range(-jarak, jarak + 1, 4):
            for dy in (-jarak, jarak):
                kotak = pygame.Rect(0, 0, 16, 12)
                kotak.center = (titik[0] + dx, titik[1] + dy)
                if jalur_bonus_aman(kotak):
                    return kotak.center
        for dy in range(-jarak + 4, jarak, 4):
            for dx in (-jarak, jarak):
                kotak = pygame.Rect(0, 0, 16, 12)
                kotak.center = (titik[0] + dx, titik[1] + dy)
                if jalur_bonus_aman(kotak):
                    return kotak.center
    return titik


def geser_karakter(kotak, dx, dy, kecepatan, fungsi_cek):
    uji_x = kotak.move(int(round(dx * kecepatan)), 0)
    if fungsi_cek(uji_x):
        kotak.x = uji_x.x
    uji_y = kotak.move(0, int(round(dy * kecepatan)))
    if fungsi_cek(uji_y):
        kotak.y = uji_y.y


def gerakkan_patroli(daftar_musuh, pemain, fungsi_cek, lebar_map, tinggi_map, ukuran, radius_kejar=0):
    for musuh in daftar_musuh:
        musuh["waktu"] -= 1
        sedang_mengejar = radius_kejar > 0 and math.hypot(pemain.centerx - musuh["x"], pemain.centery - musuh["y"]) <= radius_kejar

        if sedang_mengejar:
            target_x, target_y = pemain.center
            kecepatan = 1.25
        else:
            target_x, target_y = musuh["target"]
            kecepatan = musuh["kecepatan"]
            if math.hypot(target_x - musuh["x"], target_y - musuh["y"]) < 12 or musuh["waktu"] <= 0:
                jauh = (musuh["x"], musuh["y"]) if radius_kejar else None
                jarak_min = 75 if radius_kejar else 0
                batas = 5000 if radius_kejar else 1500
                musuh["target"] = cari_titik_acak(lebar_map, tinggi_map, fungsi_cek, ukuran, jauh, jarak_min, batas)
                musuh["waktu"] = random.randint(90, 220)
                target_x, target_y = musuh["target"]

        jarak = math.hypot(target_x - musuh["x"], target_y - musuh["y"])
        if jarak > 0.1:
            vx = (target_x - musuh["x"]) / jarak * kecepatan
            vy = (target_y - musuh["y"]) / jarak * kecepatan

            uji_x = musuh["kotak"].copy()
            uji_x.centerx = int(round(musuh["x"] + vx))
            if fungsi_cek(uji_x):
                musuh["x"] += vx
                musuh["kotak"].centerx = uji_x.centerx
            elif sedang_mengejar:
                musuh["target"] = cari_titik_acak(lebar_map, tinggi_map, fungsi_cek, ukuran, (musuh["x"], musuh["y"]), 20, 5000)
                musuh["waktu"] = 30

            uji_y = musuh["kotak"].copy()
            uji_y.centery = int(round(musuh["y"] + vy))
            if fungsi_cek(uji_y):
                musuh["y"] += vy
                musuh["kotak"].centery = uji_y.centery
            elif sedang_mengejar:
                musuh["target"] = cari_titik_acak(lebar_map, tinggi_map, fungsi_cek, ukuran, (musuh["x"], musuh["y"]), 20, 5000)
                musuh["waktu"] = 30

            if abs(vx) > abs(vy):
                musuh["arah"] = 1 if vx > 0 else 3
            else:
                musuh["arah"] = 0 if vy > 0 else 2

        if musuh["kotak"].colliderect(pemain):
            return True
    return False


def mulai_peta(mode="kentongan"):
    global mode_peta, kentongan_ketemu, pesan_peta, objek_kentongan
    global daftar_obat, jumlah_obat, waktu_reset_peta, patroli_desa, arah_peta, animasi_peta

    mode_peta = mode
    kentongan_ketemu = False
    daftar_obat = []
    jumlah_obat = 0
    waktu_reset_peta = 0
    arah_peta = 0
    animasi_peta = 0

    if mode == "kentongan":
        pesan_peta = "Cari kentongan di jalan desa. Dekati objek lalu tekan E."
        objek_kentongan = pygame.Rect(0, 0, 20, 24)
        objek_kentongan.center = cari_titik_acak(LEBAR_DESA, TINGGI_DESA, jalur_desa_aman, (20, 24))
    else:
        pesan_peta = "Cari 3 paket obat. Lima perwira berpatroli—hindari sentuhan!"
        objek_kentongan = None
        for _ in range(3):
            titik = cari_titik_acak(LEBAR_DESA, TINGGI_DESA, jalur_desa_aman, (18, 18), daftar_obat[-1].center if daftar_obat else None, 120)
            kotak = pygame.Rect(0, 0, 18, 18)
            kotak.center = (int(titik[0]), int(titik[1]))
            daftar_obat.append(kotak)
        patroli_desa = []
        for _ in range(5):
            pos = cari_titik_acak(LEBAR_DESA, TINGGI_DESA, jalur_desa_aman, (18, 14))
            kotak = pygame.Rect(0, 0, 18, 14)
            kotak.center = (int(pos[0]), int(pos[1]))
            patroli_desa.append({
                "kotak": kotak,
                "x": pos[0],
                "y": pos[1],
                "target": cari_titik_acak(LEBAR_DESA, TINGGI_DESA, jalur_desa_aman, (18, 14)),
                "arah": random.randrange(4),
                "waktu": random.randint(70, 180),
                "kecepatan": random.uniform(0.75, 1.15),
            })

    pemain_peta.center = (180, 800)
    return "MAP"


def mulai_labirin_bonus():
    global awal_labirin, tujuan_labirin, penjaga_labirin, pesan_labirin, arah_labirin, animasi_labirin
    awal_labirin = cari_titik_aman_terdekat((int(LEBAR_BONUS * 0.055), int(TINGGI_BONUS * 0.90)))
    tujuan_labirin = cari_titik_aman_terdekat((int(LEBAR_BONUS * 0.93), int(TINGGI_BONUS * 0.15)))
    pemain_labirin.center = awal_labirin
    penjaga_labirin = []
    arah_labirin = 0
    animasi_labirin = 0
    pesan_labirin = "Cari tangga di ujung kanan atas. Hindari lima penjaga!"

    for i in range(5):
        pos = cari_titik_acak(LEBAR_BONUS, TINGGI_BONUS, jalur_bonus_aman, (16, 12), awal_labirin, 170 + i * 15, 5000)
        kotak = pygame.Rect(0, 0, 16, 12)
        kotak.center = (int(pos[0]), int(pos[1]))
        penjaga_labirin.append({
            "kotak": kotak,
            "x": pos[0],
            "y": pos[1],
            "target": cari_titik_acak(LEBAR_BONUS, TINGGI_BONUS, jalur_bonus_aman, (16, 12), pos, 90, 5000),
            "waktu": random.randint(100, 220),
            "arah": random.randrange(4),
            "kecepatan": random.uniform(0.45, 0.70),
        })
    return "BONUS_MAZE"


# ==========================================
# 7. FUNGSI TAMPILAN LAYAR (RENDER)
# ==========================================
def gambar_judul():
    for x in (68, 544):
        pygame.draw.rect(kanvas, (160, 20, 25), (x, 56, 28, 15))
        pygame.draw.rect(kanvas, PUTIH, (x, 71, 28, 15))
    gambar_teks_tengah("WIRA NUSA", 54, JUDUL, EMAS)
    gambar_teks_tengah("PERISTIWA 10 NOVEMBER 1945", 106, BESAR)
    gambar_kotak(pygame.Rect(92, 168, 456, 130))
    gambar_teks_bungkus("Sebuah kisah perjuangan rakyat Surabaya.", 114, 188, 412, spasi=6)
    gambar_teks_bungkus("ENTER / SPACE — MULAI", 114, 248, 412, KECIL, EMAS)
    gambar_teks_tengah("Oleh: Muhammad Kholil Anggoro Putro & Lintang Kirana", 322, KECIL)
    gambar_teks_tengah("PIXEL STORY RPG • UAS", 365, KECIL, ABU)


def gambar_intro():
    if waktu_intro < 35:
        alpha = int(255 * (waktu_intro / 35))
    elif waktu_intro > 205:
        alpha = max(0, int(255 * ((240 - waktu_intro) / 35)))
    else:
        alpha = 255

    geser_y = max(0, int((1 - min(1, waktu_intro / 30)) * 12))
    panjang_teks = min(len(intro_judul), max(1, waktu_intro // 4))
    gambar_teks_tengah(intro_judul[:panjang_teks], H // 2 - 28 + geser_y, JUDUL, EMAS, alpha)

    lebar_garis = int(140 * min(1, max(0, (waktu_intro - 12) / 32)))
    if lebar_garis > 0:
        garis = pygame.Surface((lebar_garis * 2, 3), pygame.SRCALPHA)
        garis.fill((*EMAS, alpha))
        kanvas.blit(garis, (W // 2 - lebar_garis, H // 2 + 12 + geser_y))

    if intro_subjudul and waktu_intro >= 24:
        alpha_sub = min(alpha, int(255 * min(1, (waktu_intro - 24) / 28)))
        gambar_teks_tengah(intro_subjudul, H // 2 + 26 + geser_y, KECIL, PUTIH, alpha_sub)


def gambar_dialog():
    kanvas.fill((22, 16, 12))
    data = ambil_dialog_sekarang()
    if not data:
        return
    pembicara, _, potret, latar = data

    kotak_adegan = pygame.Rect(64, 42, 512, 226)
    gambar_kotak(kotak_adegan, (18, 14, 12))
    if latar:
        kanvas.blit(sesuaikan_gambar(latar, (kotak_adegan.w - 8, kotak_adegan.h - 8), True), (kotak_adegan.x + 4, kotak_adegan.y + 4))
    bayangan = pygame.Surface((kotak_adegan.w - 8, kotak_adegan.h - 8), pygame.SRCALPHA)
    bayangan.fill((0, 0, 0, 28))
    kanvas.blit(bayangan, (kotak_adegan.x + 4, kotak_adegan.y + 4))

    gambar_kotak(pygame.Rect(18, 292, 604, 170))
    papan_nama = pygame.Rect(38, 278, max(92, HURUF.size(pembicara)[0] + 24), 28)
    gambar_kotak(papan_nama, tebal=2)
    kanvas.blit(buat_teks(pembicara, KECIL), (papan_nama.x + 10, papan_nama.y + 6))

    if potret:
        kanvas.blit(sesuaikan_gambar(potret, (112, 112)), (30, 326))
        posisi_x, lebar_maks = 158, 444
    else:
        posisi_x, lebar_maks = 42, 560

    teks_hal, hal, total_hal = ambil_halaman_dialog()
    tampil = min(len(teks_hal), indeks_huruf)
    baris_tampil = bungkus_teks(teks_hal[:tampil], HURUF, lebar_maks) if tampil > 0 else []
    for i, baris in enumerate(baris_tampil[:4]):
        kanvas.blit(buat_teks(baris), (posisi_x, 326 + i * 27))

    if total_hal > 1:
        kanvas.blit(buat_teks(f"{hal + 1}/{total_hal}", KECIL, ABU), (555, 305))
    if indeks_huruf >= len(teks_hal):
        pygame.draw.polygon(kanvas, PUTIH, [(592, 443), (602, 443), (597, 450)])


def gambar_pilihan():
    gambar_header("PILIHAN", konteks_pilihan)
    kotak_info = pygame.Rect(40, 74, 560, 32)
    gambar_kotak(kotak_info, (24, 18, 10), JINGGA, 2)
    info = buat_teks("setiap pilihan akan menentukan ending!", KECIL, JINGGA)
    kanvas.blit(info, (W // 2 - info.get_width() // 2, kotak_info.y + (kotak_info.h - info.get_height()) // 2))

    for i, opsi in enumerate(daftar_pilihan):
        kotak = pygame.Rect(40, 122 + i * 96, 560, 76)
        warna = EMAS if i == indeks_pilihan else PUTIH
        gambar_kotak(kotak, HITAM, warna)
        awalan = "▶ " if i == indeks_pilihan else "  "
        gambar_teks_bungkus(awalan + opsi, kotak.x + 22, kotak.y + 22, kotak.w - 44, HURUF, warna)
    kanvas.blit(buat_teks("UP/DOWN  •  ENTER", KECIL, ABU), (20, 444))


def gambar_peta():
    area = pygame.Rect(0, 44, W, H - 88)
    kamera_x = int(max(0, min(LEBAR_DESA - W, pemain_peta.centerx - W // 2)))
    kamera_y = int(max(0, min(TINGGI_DESA - area.h, pemain_peta.centery - area.h // 2)))

    if PETA_DESA:
        kanvas.blit(PETA_DESA, (-kamera_x, area.y - kamera_y))
    else:
        kanvas.fill((75, 60, 40), area)

    if mode_peta == "kentongan" and not kentongan_ketemu:
        kr = pygame.Rect(objek_kentongan.x - kamera_x, objek_kentongan.y - kamera_y + area.y, objek_kentongan.w, objek_kentongan.h)
        gbr_kentongan = muat_gambar("kentongan_object.png")
        if gbr_kentongan:
            kanvas.blit(pygame.transform.scale(gbr_kentongan, (28, 46)), (kr.x - 4, kr.y - 12))
        else:
            pygame.draw.rect(kanvas, (145, 85, 25), kr)
        kanvas.blit(buat_teks("KENTONGAN", KECIL, EMAS), (kr.x - 18, kr.y - 22))

    elif mode_peta == "medicine":
        for obat in daftar_obat:
            ox = obat.centerx - kamera_x
            oy = obat.centery - kamera_y + area.y
            pygame.draw.rect(kanvas, (190, 55, 45), (ox - 9, oy - 7, 18, 15))
            pygame.draw.rect(kanvas, (235, 210, 185), (ox - 5, oy - 5, 10, 11))
            pygame.draw.rect(kanvas, (200, 45, 45), (ox - 2, oy - 4, 4, 9))
            pygame.draw.rect(kanvas, (200, 45, 45), (ox - 4, oy - 1, 8, 3))
            pygame.draw.rect(kanvas, (90, 40, 25), (ox - 9, oy - 7, 18, 15), 1)
        for musuh in patroli_desa:
            sp = muat_sprite(SHEET_BELANDA, musuh["arah"] * 4 + ((animasi_peta // 8) % 4), (38, 50))
            kanvas.blit(sp, (musuh["kotak"].centerx - kamera_x - sp.get_width() // 2, musuh["kotak"].bottom - kamera_y + area.y - sp.get_height()))

    sheet_pemain = SHEET_BUDI if mode_peta == "kentongan" else SHEET_SARI
    sp_pemain = muat_sprite(sheet_pemain, arah_peta * 4 + ((animasi_peta // 7) % 4), (42, 55))
    kanvas.blit(sp_pemain, (pemain_peta.centerx - kamera_x - sp_pemain.get_width() // 2, pemain_peta.bottom - kamera_y + area.y - sp_pemain.get_height()))

    gambar_kotak(pygame.Rect(8, 8, 624, 34), tebal=2)
    judul_misi = "MISI: TEMUKAN KENTONGAN" if mode_peta == "kentongan" else "BATTLE 5: CARI OBAT"
    kanvas.blit(buat_teks(judul_misi, KECIL, EMAS), (18, 18))
    if mode_peta == "medicine":
        kanvas.blit(buat_teks(f"OBAT {jumlah_obat}/3  •  HINDARI 5 PERWIRA", KECIL), (345, 18))

    gambar_kotak(pygame.Rect(8, 405, 624, 67), tebal=2)
    kanvas.blit(buat_teks(pesan_peta, KECIL), (18, 418))
    petunjuk = "WASD / ARROWS • E INTERACT" if mode_peta == "kentongan" else "WASD / ARROWS • AMBIL OBAT • SENTUH PERWIRA = RESET"
    kanvas.blit(buat_teks(petunjuk, KECIL, ABU), (18, 446))


def gambar_labirin():
    area = pygame.Rect(0, 42, W, H - 84)
    kamera_x = max(0, min(LEBAR_BONUS - W, pemain_labirin.centerx - W // 2))
    kamera_y = max(0, min(TINGGI_BONUS - area.h, pemain_labirin.centery - area.h // 2))

    if PETA_BONUS:
        kanvas.blit(PETA_BONUS, (-kamera_x, area.y - kamera_y))
    else:
        kanvas.fill((25, 12, 10), area)

    pygame.draw.circle(kanvas, (245, 190, 90), (tujuan_labirin[0] - kamera_x, tujuan_labirin[1] - kamera_y + area.y), 8, 2)
    for musuh in penjaga_labirin:
        sp = muat_sprite(SHEET_BELANDA, musuh["arah"] * 4 + ((animasi_labirin // 9) % 4), (36, 48))
        kanvas.blit(sp, (musuh["kotak"].centerx - kamera_x - sp.get_width() // 2, musuh["kotak"].bottom - kamera_y + area.y - sp.get_height()))

    sp_hari = muat_sprite(SHEET_HARIYONO, arah_labirin * 4 + ((animasi_labirin // 8) % 4), (36, 48), 3)
    kanvas.blit(sp_hari, (pemain_labirin.centerx - kamera_x - sp_hari.get_width() // 2, pemain_labirin.bottom - kamera_y + area.y - sp_hari.get_height()))

    gelap = pygame.Surface((W, area.h), pygame.SRCALPHA)
    gelap.fill((0, 0, 0, 248))
    pusat = (int(pemain_labirin.centerx - kamera_x), int(pemain_labirin.centery - kamera_y))
    for r in range(185, -1, -4):
        pygame.draw.circle(gelap, (0, 0, 0, int(248 * ((r / 185) ** 2.2))), pusat, r)
    kanvas.blit(gelap, (0, area.y))

    gambar_kotak(pygame.Rect(8, 7, 624, 31), (12, 8, 8), (190, 105, 65), 2)
    kanvas.blit(buat_teks("BONUS CHAPTER: HOTEL YAMATO", KECIL, EMAS), (18, 16))
    gambar_kotak(pygame.Rect(8, 405, 624, 67), (12, 8, 8), (190, 105, 65), 2)
    kanvas.blit(buat_teks(pesan_labirin, KECIL), (18, 418))
    kanvas.blit(buat_teks("WASD / PANAH: BERGERAK  •  CARI TANGGA ATAP", KECIL, ABU), (18, 446))


def gambar_battle():
    if mode_battle == "signal":
        gambar_header(f"BATTLE {nomor_battle}: JAGA SIARAN", "PERTAHANKAN SIARAN RADIO • HITUNG JAWABAN")
        gambar_kotak(pygame.Rect(40, 100, 560, 300))
        kanvas.blit(buat_teks(f"SOAL {min(indeks_soal + 1, 10)}/10", BESAR, EMAS), (65, 125))
        if indeks_soal < len(soal_sinyal):
            kanvas.blit(buat_teks(soal_sinyal[indeks_soal][0], BESAR), (80, 185))
        kanvas.blit(buat_teks("JAWABAN: " + (jawaban_sinyal or "_"), HURUF, HIJAU), (80, 245))
        kanvas.blit(buat_teks(pesan_sinyal, KECIL, EMAS), (80, 285))
        kanvas.blit(buat_teks("Ketik angka • ENTER untuk mengirim", KECIL, ABU), (80, 325))
        bar = pygame.Rect(80, 365, 470, 22)
        gambar_kotak(bar, (35, 35, 35), PUTIH, 2)
        pygame.draw.rect(kanvas, (50, 210, 120), (bar.x + 2, bar.y + 2, int((bar.w - 4) * nilai_sinyal / 100), bar.h - 4))
        kanvas.blit(buat_teks(f"SIGNAL {int(nilai_sinyal)}%", KECIL, EMAS), (80, 392))
        return

    if mode_battle == "pattern":
        gambar_header("BATTLE 7: GELOMBANG HARAPAN", "IKUTI POLA ARAH • 4 RONDE")
        gambar_kotak(pygame.Rect(70, 110, 500, 285))
        kanvas.blit(buat_teks(f"RONDE {ronde_pola + 1}/4", BESAR, EMAS), (100, 140))
        kanvas.blit(buat_teks("POLA: " + " ".join(LABEL_PANAH[k] for k in urutan_pola), BESAR), (100, 210))
        kanvas.blit(buat_teks("INPUT: " + " ".join(LABEL_PANAH[k] for k in input_pola), HURUF, HIJAU), (100, 265))
        kanvas.blit(buat_teks(pesan_pola, KECIL, EMAS), (100, 315))
        kanvas.blit(buat_teks("TEKAN TOMBOL PANAH SESUAI URUTAN", KECIL, ABU), (100, 355))
        return

    if mode_bonus_aktif:
        gambar_header(f"BATTLE {nomor_battle}: HOTEL YAMATO", "HINDARI PELURU • BERTAHAN")
        gambar_kotak(pygame.Rect(140, 175, 360, 225), tebal=4)
        mx = W // 2 + int(math.sin(waktu_battle * 0.04) * 95)
        tempel_tengah(muat_sprite(SHEET_BELANDA, (waktu_battle // 18) % 2, (54, 68)), mx, 122)
        kanvas.blit(buat_teks("PLOEGMAN", KECIL, MERAH), (mx - 36, 76))

        # Animasi bendera Belanda yang dirobek bagian birunya
        progres = min(1.0, waktu_battle / 1200.0)
        bx, by, bw, bh = 524, 185, 86, 54
        pygame.draw.line(kanvas, (185, 165, 125), (bx - 3, by - 6), (bx - 3, by + bh + 14), 3)
        pygame.draw.rect(kanvas, MERAH_BENDERA, (bx, by, bw, 18))
        pygame.draw.rect(kanvas, PUTIH, (bx, by + 18, bw, 18))
        if progres < 1.0 and bw * (1 - progres) > 2:
            sisa = bw * (1 - progres)
            pygame.draw.polygon(kanvas, BIRU_BENDERA, [(bx, by + 36), (bx + sisa, by + 36), (bx + max(0, sisa - 6 * progres), by + 45), (bx + sisa, by + 54), (bx, by + 54)])
        pygame.draw.rect(kanvas, PUTIH, (bx, by, bw, bh), 1)
        kanvas.blit(buat_teks(f"ROBEK {int(progres * 100)}%", KECIL, BIRU), (bx - 4, by + bh + 16))

        for peluru in daftar_peluru:
            tempel_tengah(pygame.transform.scale(SPRITE_PELURU_BIRU, (max(8, peluru.w + 3), max(16, peluru.h + 5))), peluru.centerx, peluru.centery)
        tempel_tengah(muat_sprite(SHEET_HARIYONO, 0, (26, 30), 3), pemain_battle.centerx, pemain_battle.centery)

    else:
        gambar_header(f"BATTLE {nomor_battle}", "HINDARI PELURU • BERTAHAN")
        gambar_kotak(pygame.Rect(90, 100, 460, 300), tebal=4)
        for peluru in daftar_peluru:
            tempel_tengah(pygame.transform.scale(SPRITE_PELURU, (max(8, peluru.w + 3), max(16, peluru.h + 5))), peluru.centerx, peluru.centery)
        for barang in barang_battle:
            pygame.draw.rect(kanvas, EMAS if mode_battle == "medicine" else HIJAU, barang)
            pygame.draw.rect(kanvas, PUTIH, barang, 1)
        if mode_battle == "medicine":
            tempel_tengah(muat_sprite(SHEET_BELANDA, 4, (34, 42)), pengejar_battle.centerx, pengejar_battle.centery)
        sheet_mc = SHEET_SARI if mode_battle == "medicine" else SHEET_BUDI
        tempel_tengah(muat_sprite(sheet_mc, 0, (26, 30)), pemain_battle.centerx, pemain_battle.centery)

    kanvas.blit(buat_teks(f"HP: {nyawa}/3", KECIL), (62, 415))
    gambar_kotak(pygame.Rect(130, 414, 160, 12), (40, 40, 40), PUTIH, 1)
    pygame.draw.rect(kanvas, (220, 70, 70), (131, 415, max(0, int(nyawa / 3 * 1.58)), 10))
    petunjuk = "WASD / ARROW KEYS"
    kanvas.blit(buat_teks(petunjuk, KECIL), (305 if mode_bonus_aktif else 320, 415))
    kanvas.blit(buat_teks(f"TIME {max(0, (1200 - waktu_battle + 59) // 60)}s", KECIL, EMAS), (490, 78))


def gambar_hasil_battle(menang):
    gambar_kotak(pygame.Rect(50, 120, 540, 220))
    judul = "BATTLE SELESAI" if menang else "TANTANGAN GAGAL"
    warna = EMAS if menang else MERAH
    pesan = "Tantangan berhasil dilewati." if menang else "ENTER untuk mencoba lagi."
    bawah = "ENTER untuk lanjut." if menang else "ESC tidak digunakan — restart dengan ENTER."
    kanvas.blit(buat_teks(judul, BESAR, warna), (80, 155))
    kanvas.blit(buat_teks(pesan), (80, 205))
    kanvas.blit(buat_teks(bawah, KECIL), (80, 270))


def gambar_tamat():
    gambar_teks_bungkus("TERIMA KASIH TELAH BERMAIN WIRA NUSA", 90, 170, 460, BESAR, EMAS)
    pesan = "ENTER — KEMBALI KE JUDUL" if bonus_selesai else "ENTER — MAINKAN BONUS CHAPTER HOTEL YAMATO"
    gambar_teks_bungkus(pesan, 90, 260, 460, KECIL)


# ==========================================
# 8. ALUR TRANSISI CERITA & LOOP UTAMA
# ==========================================
def selesai_bonus():
    global bonus_selesai, mode_bonus_aktif
    bonus_selesai = True
    mode_bonus_aktif = False
    return "END"


TRANSISI = {
    "BONUS_DIALOG": lambda: mulai_dialog(N.BONUS_PEMBUKA, "BONUS_MAZE_START"),
    "BONUS_MAZE_START": mulai_labirin_bonus,
    "BONUS_ATAP_DIALOG": lambda: mulai_dialog(N.BONUS_ATAP, "BONUS_PLOEGMAN"),
    "BONUS_PLOEGMAN": lambda: mulai_dialog(N.BONUS_PLOEGMAN, "BONUS_BATTLE11"),
    "BONUS_BATTLE11": lambda: mulai_battle(11, "dodge", "BONUS_BATTLE_POST", True),
    "BONUS_BATTLE_POST": lambda: mulai_dialog(N.BONUS_SELESAI, "BONUS_DONE"),
    "BONUS_DONE": selesai_bonus,

    "CH1_START": lambda: mulai_intro("CHAPTER 1", "BARA DI JEMBATAN MERAH", "CH1_DIALOG"),
    "CH1_DIALOG": lambda: mulai_dialog(N.BAB1, "B1_PRE"),
    "B1_PRE": lambda: mulai_dialog(N.CABANG1_AWAL, "B1_START"),
    "B1_START": lambda: mulai_battle(1, "dodge", "B1_POST"),
    "B1_POST": lambda: mulai_dialog(N.CABANG1_AKHIR, "CHOICE1"),
    "CHOICE1": lambda: mulai_pilihan(1),
    "B1_BATTLE2": lambda: mulai_battle(2, "dodge", "B1_B2_POST"),
    "B1_BATTLE3": lambda: mulai_battle(3, "dodge", "B1_B3_POST"),
    "B1_KENTONGAN_DIALOG": lambda: mulai_dialog([N.CABANG1[2][5]], "B1_BATTLE4"),
    "B1_BATTLE4": lambda: mulai_battle(4, "dodge", "B1_B4_POST"),
    "B1_B2_POST": lambda: mulai_dialog(N.CABANG1[0][2:], "B1_DONE"),
    "B1_B3_POST": lambda: mulai_dialog(N.CABANG1[1][3:], "B1_DONE"),
    "B1_B4_POST": lambda: mulai_dialog(N.CABANG1[2][6:], "B1_DONE"),
    "B1_MAP": mulai_peta,
    "B1_DONE": lambda: mulai_intro("CHAPTER 2", "PENJAGA HARAPAN DI TENGAH API", "CH2_DIALOG"),

    "CH2_DIALOG": lambda: mulai_dialog(N.BAB2, "CHOICE2"),
    "CHOICE2": lambda: mulai_pilihan(2),
    "B2_MAP5": lambda: mulai_peta("medicine"),
    "B2_BATTLE5": lambda: mulai_battle(5, "medicine", "B2_B5_POST"),
    "B2_BATTLE6": lambda: mulai_battle(6, "rescue", "B2_B6_POST"),
    "B2_B5_POST": lambda: mulai_dialog(N.CABANG2[0][6:], "CH2_DONE"),
    "B2_B6_POST": lambda: mulai_dialog(N.CABANG2[1][6:], "CH2_DONE"),
    "B2_BATTLE7": lambda: mulai_battle(7, "pattern", "B2_B7_POST"),
    "B2_B7_POST": lambda: mulai_dialog(N.CABANG2[2][4:], "CH2_DONE"),
    "CH2_DONE": lambda: mulai_intro("CHAPTER 3", "SUARA YANG MENYATUKAN", "CH3_DIALOG"),

    "CH3_DIALOG": lambda: mulai_dialog(N.BAB3, "CHOICE3"),
    "CHOICE3": lambda: mulai_pilihan(3),
    "C3_BATTLE8": lambda: mulai_battle(8, "signal", "C3_B8_POST"),
    "C3_BATTLE9": lambda: mulai_battle(9, "signal", "C3_B9_POST"),
    "C3_BATTLE10": lambda: mulai_battle(10, "signal", "C3_B10_POST"),
    "C3_B8_POST": lambda: mulai_dialog(N.CABANG3[0][4:], "C3_FINISH"),
    "C3_B9_POST": lambda: mulai_dialog(N.CABANG3[1][4:], "C3_FINISH"),
    "C3_B10_POST": lambda: mulai_dialog(N.CABANG3[2][5:], "C3_FINISH"),
    "C3_FINISH": tentukan_ending,
}

berjalan = True
while berjalan:
    jam.tick(60)

    # Animasi ketik dialog
    if keadaan == "DIALOG" and ambil_dialog_sekarang():
        total_karakter = len(ambil_halaman_dialog()[0])
        if indeks_huruf < total_karakter:
            waktu_huruf += 1
            if waktu_huruf >= 2:
                waktu_huruf = 0
                indeks_huruf = min(total_karakter, indeks_huruf + 1)

    # Baca input pemain
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            berjalan = False

        elif event.type == pygame.VIDEORESIZE and not layar_penuh:
            layar = pygame.display.set_mode((max(320, event.w), max(240, event.h)), pygame.RESIZABLE)

        elif event.type == pygame.KEYDOWN:
            tombol_fullscreen = (
                event.key == pygame.K_F11
                or getattr(event, "scancode", None) == 68
                or (event.key == pygame.K_f and keadaan not in ("MAP", "BATTLE"))
                or (event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT))
            )
            if tombol_fullscreen:
                layar_penuh = not layar_penuh
                if layar_penuh:
                    layar = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                else:
                    layar = pygame.display.set_mode((W, H), pygame.RESIZABLE)
                continue

            if keadaan == "TITLE" and event.key in TOMBOL_LANJUT:
                skor = {"Nyali": 0, "Harapan": 0, "Gema": 0}
                pilihan3_terakhir = "Gema"
                bonus_selesai = False
                keadaan = mulai_dialog(N.PEMBUKA, "CH1_START")

            elif keadaan == "CHAPTER_INTRO" and event.key in (pygame.K_z, *TOMBOL_LANJUT) and waktu_intro >= 20:
                keadaan = intro_lanjut

            elif keadaan == "DIALOG" and event.key in (pygame.K_z, *TOMBOL_LANJUT):
                keadaan = lanjutkan_dialog()

            elif keadaan == "CHOICE":
                if event.key in (pygame.K_UP, pygame.K_w):
                    indeks_pilihan = (indeks_pilihan - 1) % len(daftar_pilihan)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    indeks_pilihan = (indeks_pilihan + 1) % len(daftar_pilihan)
                elif event.key in TOMBOL_LANJUT:
                    keadaan = pilih_opsi()

            elif keadaan == "MAP":
                if event.key == pygame.K_e and mode_peta == "kentongan":
                    jarak = math.hypot(pemain_peta.centerx - objek_kentongan.centerx, pemain_peta.centery - objek_kentongan.centery)
                    if jarak <= 78:
                        kentongan_ketemu = True
                        pesan_peta = "Kentongan ditemukan! Tekan ENTER untuk melanjutkan."
                    else:
                        pesan_peta = "Kentongan belum terlihat. Jelajahi jalan desa."
                elif event.key == pygame.K_RETURN:
                    if mode_peta == "kentongan" and kentongan_ketemu:
                        keadaan = "B1_KENTONGAN_DIALOG"
                    elif mode_peta == "medicine" and jumlah_obat >= 3:
                        keadaan = "B2_B5_POST"
                elif event.key == pygame.K_ESCAPE:
                    pesan_peta = "Misi harus diselesaikan untuk melanjutkan cerita."

            elif keadaan == "BONUS_MAZE" and event.key == pygame.K_ESCAPE:
                pesan_labirin = "Selesaikan labirin untuk melanjutkan bonus chapter."

            elif keadaan == "BATTLE":
                if mode_battle == "signal":
                    if event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                        jawaban_sinyal = jawaban_sinyal[:-1]
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and jawaban_sinyal.strip():
                        if int(jawaban_sinyal) == soal_sinyal[indeks_soal][1]:
                            jeda_sinyal = 95
                            pesan_sinyal = "BENAR! Signal stabil sementara."
                        else:
                            nilai_sinyal = max(0, nilai_sinyal - 12)
                            pesan_sinyal = "SALAH! Signal melemah lebih cepat."
                        indeks_soal += 1
                        jawaban_sinyal = ""
                        if indeks_soal >= len(soal_sinyal):
                            keadaan = "BATTLE_WIN" if nilai_sinyal > 0 else "BATTLE_LOSE"
                    elif event.unicode.isdigit() and len(jawaban_sinyal) < 5:
                        jawaban_sinyal += event.unicode

                elif mode_battle == "pattern" and event.key in LABEL_PANAH:
                    input_pola.append(event.key)
                    if input_pola == urutan_pola[:len(input_pola)]:
                        pesan_pola = "Bagus! Pola benar."
                        if len(input_pola) >= len(urutan_pola):
                            ronde_pola += 1
                            if ronde_pola >= 4:
                                keadaan = "BATTLE_WIN"
                            else:
                                input_pola = []
                                urutan_pola = [random.choice(list(LABEL_PANAH)) for _ in range(3 + ronde_pola)]
                    else:
                        pesan_pola = "Pola salah, coba ulangi ronde ini!"
                        input_pola = []

            elif keadaan == "BATTLE_WIN" and event.key in TOMBOL_LANJUT:
                keadaan = state_setelah_battle

            elif keadaan == "BATTLE_LOSE" and event.key in (*TOMBOL_LANJUT, pygame.K_KP_ENTER):
                keadaan = mulai_battle(nomor_battle, mode_battle, state_setelah_battle, mode_bonus_aktif)

            elif keadaan == "END" and event.key in TOMBOL_LANJUT:
                if not bonus_selesai:
                    keadaan = mulai_intro("BONUS CHAPTER", "HOTEL YAMATO • SURABAYA, 1945", "BONUS_DIALOG")
                else:
                    keadaan = "TITLE"

        elif event.type == pygame.MOUSEBUTTONDOWN:
            sw, sh = layar.get_size()
            skala = min(sw / W, sh / H)
            vw, vh = int(round(W * skala)), int(round(H * skala))
            klik_x = int((event.pos[0] - (sw - vw) // 2) * W / max(1, vw))
            klik_y = int((event.pos[1] - (sh - vh) // 2) * H / max(1, vh))

            if keadaan == "DIALOG":
                keadaan = lanjutkan_dialog()
            elif keadaan == "CHAPTER_INTRO" and waktu_intro >= 20:
                keadaan = intro_lanjut
            elif keadaan == "CHOICE":
                for i in range(len(daftar_pilihan)):
                    if pygame.Rect(40, 122 + i * 96, 560, 76).collidepoint((klik_x, klik_y)):
                        keadaan = pilih_opsi(i)
                        break

    # Update pergerakan & status
    if keadaan == "MAP":
        dx, dy = baca_gerak_wasd()
        if dx != 0 or dy != 0:
            animasi_peta += 1
            arah_peta = 1 if dx > 0 else 3 if dx < 0 else 0 if dy > 0 else 2
            geser_karakter(pemain_peta, dx, dy, 2.85, jalur_desa_aman)
        else:
            animasi_peta = 0

        if mode_peta == "medicine":
            for obat in daftar_obat[:]:
                if pemain_peta.colliderect(obat.inflate(18, 18)):
                    daftar_obat.remove(obat)
                    jumlah_obat += 1
                    pesan_peta = f"Paket obat ditemukan {jumlah_obat}/3."

            tertangkap = gerakkan_patroli(patroli_desa, pemain_peta, jalur_desa_aman, LEBAR_DESA, TINGGI_DESA, (18, 14))
            if tertangkap:
                pesan_peta = "Tertangkap perwira! Misi diulang dari awal."
                waktu_reset_peta = 90
                jumlah_obat = 0
                animasi_peta = 0
                pemain_peta.center = (180, 800)
                daftar_obat = [pygame.Rect(375, 697, 18, 18), pygame.Rect(787, 689, 18, 18), pygame.Rect(1305, 743, 18, 18)]
            elif waktu_reset_peta > 0:
                waktu_reset_peta -= 1
                if waktu_reset_peta == 1:
                    pesan_peta = "Cari 3 paket obat. Lima perwira berpatroli—hindari sentuhan!"

            if jumlah_obat >= 3:
                pesan_peta = "Semua obat ditemukan! Tekan ENTER untuk kembali."

    elif keadaan == "BONUS_MAZE":
        dx, dy = baca_gerak_wasd()
        if dx != 0 or dy != 0:
            animasi_labirin += 1
            arah_labirin = 1 if dx > 0 else 3 if dx < 0 else 0 if dy > 0 else 2
            geser_karakter(pemain_labirin, dx, dy, 2.5, jalur_bonus_aman)
        else:
            animasi_labirin = 0

        tertangkap = gerakkan_patroli(penjaga_labirin, pemain_labirin, jalur_bonus_aman, LEBAR_BONUS, TINGGI_BONUS, (16, 12), 155)
        if tertangkap:
            pemain_labirin.center = awal_labirin
            pesan_labirin = "Hariyono tertangkap perwira! Kembali ke titik awal labirin."
        elif math.hypot(pemain_labirin.centerx - tujuan_labirin[0], pemain_labirin.centery - tujuan_labirin[1]) < 24:
            keadaan = "BONUS_ATAP_DIALOG"

    elif keadaan == "BATTLE":
        keadaan = perbarui_battle()

    elif keadaan == "CHAPTER_INTRO":
        waktu_intro += 1
        if waktu_intro >= 240:
            keadaan = intro_lanjut

    # Gambar layar sesuai state aktif
    kanvas.fill(HITAM)
    if keadaan == "TITLE":
        gambar_judul()
    elif keadaan == "CHAPTER_INTRO":
        gambar_intro()
    elif keadaan == "DIALOG":
        gambar_dialog()
    elif keadaan == "CHOICE":
        gambar_pilihan()
    elif keadaan == "MAP":
        gambar_peta()
    elif keadaan == "BONUS_MAZE":
        gambar_labirin()
    elif keadaan == "BATTLE":
        gambar_battle()
    elif keadaan == "BATTLE_WIN":
        gambar_hasil_battle(True)
    elif keadaan == "BATTLE_LOSE":
        gambar_hasil_battle(False)
    elif keadaan == "END":
        gambar_tamat()

    # Tampilkan ke jendela utama
    layar.fill(HITAM)
    sw, sh = layar.get_size()
    skala = min(sw / W, sh / H)
    vw, vh = max(1, int(round(W * skala))), max(1, int(round(H * skala)))
    tampilan_akhir = pygame.transform.scale(kanvas, (vw, vh)) if (vw, vh) != (W, H) else kanvas
    layar.blit(tampilan_akhir, ((sw - vw) // 2, (sh - vh) // 2))
    pygame.display.flip()

    if keadaan in TRANSISI:
        keadaan = TRANSISI[keadaan]()

pygame.quit()
sys.exit()