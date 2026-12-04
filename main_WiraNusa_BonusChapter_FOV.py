import pygame, os, sys, random, math

pygame.init()
W, H = 640, 480
layar_penuh = False
layar = pygame.display.set_mode((W, H), pygame.RESIZABLE)
kanvas = pygame.Surface((W, H))
pygame.display.set_caption("WIRA NUSA — 10 NOVEMBER")
jam = pygame.time.Clock()
DASAR = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(DASAR, "assets")

HITAM = (0, 0, 0)
PUTIH = (245, 245, 245)
MERAH = (230, 55, 65)
EMAS = (255, 210, 80)
HIJAU = (70, 180, 95)
SIAN = (100, 220, 230)
ABU = (145, 145, 145)
JINGGA = (255, 185, 75)


def cari_font_pixel():
    daftar_calon = [
        "PressStart2P-Regular.ttf",
        "PressStart2P.ttf",
        "PixelFont.ttf",
        "pixel.ttf",
    ]
    for folder in (ASSET, DASAR):
        if not os.path.isdir(folder):
            continue
        for fname in daftar_calon:
            p = os.path.join(folder, fname)
            if os.path.isfile(p):
                return p
        for fname in sorted(os.listdir(folder)):
            low = fname.lower()
            if low.endswith(".ttf") and ("pixel" in low or "start2p" in low or "8bit" in low or "arcade" in low):
                return os.path.join(folder, fname)
    return None


LOKASI_FONT_PIXEL = cari_font_pixel()


def buat_font_pixel(size, bold=True):
    if LOKASI_FONT_PIXEL:
        try:
            ukuran_skala = max(8, int(round(size * 0.78)))
            return pygame.font.Font(LOKASI_FONT_PIXEL, ukuran_skala)
        except Exception:
            pass
    for keluarga_font in ("Courier New", "Lucida Console", "DejaVu Sans Mono", "monospace"):
        f = pygame.font.SysFont(keluarga_font, size, bold=bold)
        if f:
            return f
    return pygame.font.Font(None, size)


HURUF = buat_font_pixel(16, bold=True)
KECIL = buat_font_pixel(12, bold=True)
JUDUL = buat_font_pixel(30, bold=True)
BESAR = buat_font_pixel(21, bold=True)


def ambil_area_tampilan():
    sw, sh = layar.get_size()
    skala = min(sw / W, sh / H)
    vw = max(1, int(round(W * skala)))
    vh = max(1, int(round(H * skala)))
    vx = (sw - vw) // 2
    vy = (sh - vh) // 2
    return vx, vy, vw, vh


def ubah_ke_koordinat_virtual(pos):
    vx, vy, vw, vh = ambil_area_tampilan()
    mx, my = pos
    if vw <= 0 or vh <= 0:
        return 0, 0
    x = int((mx - vx) * W / vw)
    y = int((my - vy) * H / vh)
    return max(0, min(W - 1, x)), max(0, min(H - 1, y))


def ubah_layar_penuh():
    global layar, layar_penuh
    layar_penuh = not layar_penuh
    if layar_penuh:
        try:
            layar = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        except Exception:
            try:
                daftar_ukuran = pygame.display.get_desktop_sizes()
                dw, dh = daftar_ukuran[0] if daftar_ukuran else (pygame.display.Info().current_w, pygame.display.Info().current_h)
                layar = pygame.display.set_mode((dw, dh), pygame.FULLSCREEN)
            except Exception:
                layar = pygame.display.set_mode((W, H), pygame.FULLSCREEN)
    else:
        layar = pygame.display.set_mode((W, H), pygame.RESIZABLE)


def ambil_aset(name):
    """Load an asset with tolerant filename matching for Unicode apostrophes.

    Some ZIP/download environments rewrite curly apostrophes as #U2019.
    Match normalized filenames so character sprites don't silently fall back
    to colored placeholder rectangles.
    """
    p = os.path.join(ASSET, name)
    if not os.path.isfile(p) and os.path.isdir(ASSET):
        def rapikan_nama_file(nilai):
            nilai = nilai.replace("#U2019", "’").replace("#u2019", "’")
            nilai = nilai.replace("'", "’")
            return nilai.casefold()
        yang_dicari = rapikan_nama_file(name)
        for calon in os.listdir(ASSET):
            if rapikan_nama_file(calon) == yang_dicari:
                p = os.path.join(ASSET, calon)
                break
    try:
        if not os.path.isfile(p):
            return None
        return pygame.image.load(p).convert_alpha()
    except Exception:
        return None


def sesuaikan(img, size, smooth=False):
    if img is None:
        return pygame.Surface(size, pygame.SRCALPHA)
    return pygame.transform.smoothscale(img, size) if smooth else pygame.transform.scale(img, size)


def sesuaikan_dalam(img, box_size):
    """Scale image proportionally so nothing is clipped/stretched inside box_size."""
    bw, bh = int(box_size[0]), int(box_size[1])
    out = pygame.Surface((bw, bh), pygame.SRCALPHA)
    if img is None:
        return out
    iw, ih = img.get_size()
    if iw <= 0 or ih <= 0:
        return out
    skala = min(bw / iw, bh / ih)
    nw = max(1, int(round(iw * skala)))
    nh = max(1, int(round(ih * skala)))
    sudah_diskalakan = pygame.transform.scale(img, (nw, nh))
    out.blit(sudah_diskalakan, ((bw - nw) // 2, (bh - nh) // 2))
    return out


def tempel_tengah(img, x, y):
    kanvas.blit(img, (int(x - img.get_width() / 2), int(y - img.get_height() / 2)))


def buat_teks(txt, font=HURUF, color=PUTIH):
    return font.render(str(txt), True, color)


def bungkus_teks(txt, font, maxw):
    out = []
    cur = ""
    for word in str(txt).split():
        uji = (cur + " " + word).strip()
        if font.size(uji)[0] <= maxw:
            cur = uji
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def gambar_teks_terbungkus(txt, x, y, maxw, font=HURUF, color=PUTIH, leading=4):
    daftar_baris = bungkus_teks(txt, font, maxw)
    for i, line in enumerate(daftar_baris):
        kanvas.blit(buat_teks(line, font, color), (x, y + i * (font.get_height() + leading)))
    return len(daftar_baris)


def panel(rect, fill=HITAM, border=PUTIH, width=3):
    pygame.draw.rect(kanvas, fill, rect)
    pygame.draw.rect(kanvas, border, rect, width)


def gambar_latar(img, tint=None):
    if img:
        kanvas.blit(sesuaikan(img, (W, H)), (0, 0))
    else:
        kanvas.fill((22, 18, 16))
    if tint:
        lapisan = pygame.Surface((W, H), pygame.SRCALPHA)
        lapisan.fill(tint)
        kanvas.blit(lapisan, (0, 0))


# Load backgrounds and source composites
gambar_peta_latar = ambil_aset("village_map.jpg")
gambar_peta_latar_1 = ambil_aset("Background chapter 1.jpg")
gambar_peta_latar_2 = ambil_aset("Background chapter 2.jpg")
dunia_peta = ambil_aset("map_panorama.png")
latar_intro_damai = ambil_aset("intro_peace.jpg")
latar_intro_konflik = ambil_aset("intro_conflict.jpg")
latar_garis_depan = ambil_aset("frontline.jpg")
latar_bab3_senja = ambil_aset("chapter3_scene1.jpg")
latar_bab3_radio = ambil_aset("chapter3_scene2.jpg")
latar_bab3_harapan = ambil_aset("chapter3_scene3.jpg")
latar_bab3_battle = ambil_aset("chapter3_scene4.jpg")
# Ending backgrounds: updated per user selection (A=img3, B=img1, C=img2)
latar_akhir_gema = ambil_aset("ending_gema.jpg")
latar_akhir_harapan = ambil_aset("ending_harapan.jpg")
latar_akhir_nyali = ambil_aset("ending_nyali.jpg")
kentongan_scene = ambil_aset("kentongan_scene.jpg")
lembar_kentongan = ambil_aset("Pixel Art Kentongan Village Asset Sheet.png")
aset_dialog_budi = ambil_aset("Pixel Soldier Budi Character Sheet (1).png")
aset_dialog_sari = ambil_aset("Sari’s Defiant Pixel Dialogue.png")
aset_dialog_belanda = ambil_aset("Dutch Officer’s Defiant Ultimatum.png")
aset_dialog_jepang = ambil_aset("Japanese Soldier Pixel Art Sprite Sheet.png")
lembar_budi = ambil_aset("Budi’s Independence Fighter Sprite Sheet.png")
ind_fighter_sheet = ambil_aset("Indonesian Freedom Fighter Sprite Sheet.png")
lembar_belanda = ambil_aset("Dutch Officer Pixel Sprite Sheet.png")
lembar_belanda2 = ambil_aset("Dutch Colonial Officer Sprite Sheet (1).png")
lembar_jepang = ambil_aset("Japanese Soldier Pixel Art Sprite Sheet.png")
lembar_budi2 = ambil_aset("Pixel Soldier Budi Character Sheet (1).png")
aset_yanto_custom = ambil_aset("yanto_sprite.png") or ambil_aset("yanto.png")

# Aset Bonus Chapter Hotel Yamato
latar_hotel_yamato = ambil_aset("Hotel Yamato Bonus Chapter Map.png")
mask_hotel_yamato_asli = ambil_aset("Hotel Yamato Walkable Mask.png")
lembar_hariyono = ambil_aset("Hariyono Sprite Sheet.png")


def potong_transparan(surf, pad=2):
    """Trim transparent borders around a sprite without clipping any visible pixels."""
    if surf is None:
        return None
    cell = surf.copy().convert_alpha()
    w, h = cell.get_size()
    min_x, min_y = w, h
    max_x, max_y = -1, -1
    for yy in range(h):
        for xx in range(w):
            if cell.get_at((xx, yy)).a > 0:
                if xx < min_x:
                    min_x = xx
                if yy < min_y:
                    min_y = yy
                if xx > max_x:
                    max_x = xx
                if yy > max_y:
                    max_y = yy
    if max_x >= min_x and max_y >= min_y:
        left = max(0, min_x - pad)
        top = max(0, min_y - pad)
        right = min(w, max_x + 1 + pad)
        bottom = min(h, max_y + 1 + pad)
        return cell.subsurface((left, top, max(1, right - left), max(1, bottom - top))).copy()
    return cell


def potong_sprite(sheet, col, row, cols=4, rows=4, pad=2):
    """Crop a directional frame and trim only transparent padding."""
    if sheet is None:
        return None
    sw, sh = sheet.get_width(), sheet.get_height()
    x0 = round(col * sw / cols)
    x1 = round((col + 1) * sw / cols)
    y0 = round(row * sh / rows)
    y1 = round((row + 1) * sh / rows)
    cell = sheet.subsurface((x0, y0, max(1, x1 - x0), max(1, y1 - y0))).copy().convert_alpha()
    return potong_transparan(cell, pad=pad)


def ambil_portrait_yanto():
    """Extract Yanto's full portrait cleanly without cutting off head/shoulders."""
    if aset_yanto_custom is not None:
        trimmed = potong_transparan(aset_yanto_custom, pad=2)
        # If the user supplied a multi-cell sprite sheet as yanto_sprite.png, take the first cell cleanly
        if trimmed.get_width() > trimmed.get_height() * 1.6:
            return potong_sprite(trimmed, 0, 0, 4, 4, pad=2)
        return trimmed
    if lembar_budi2 is not None:
        sw, sh = lembar_budi2.get_size()
        # Check if center vertical/horizontal lines are empty (2x2 layout) vs 4x4 layout
        mid_x_empty = all(lembar_budi2.get_at((sw // 2, y)).a == 0 for y in range(0, sh, max(1, sh // 40)))
        mid_y_empty = all(lembar_budi2.get_at((x, sh // 2)).a == 0 for x in range(0, sw, max(1, sw // 40)))
        q1_x_empty = all(lembar_budi2.get_at((sw // 4, y)).a == 0 for y in range(0, sh, max(1, sh // 40)))
        if mid_x_empty and mid_y_empty and not q1_x_empty:
            return potong_sprite(lembar_budi2, 0, 0, 2, 2, pad=3)
        return potong_sprite(lembar_budi2, 0, 0, 4, 4, pad=3)
    return None


gambar_budi = [potong_sprite(lembar_budi, c, r, 4, 4) for r in range(4) for c in range(4)]
gambar_sari = [potong_sprite(ind_fighter_sheet, c, r, 4, 4) for r in range(4) for c in range(4)]
gambar_belanda = [potong_sprite(lembar_belanda, c, r, 4, 4) for r in range(4) for c in range(4)]
gambar_jepang = [potong_sprite(lembar_jepang, c, r, 4, 4) for r in range(4) for c in range(4)]
gambar_hariyono = [potong_sprite(lembar_hariyono, c, r, 4, 4, pad=3) for r in range(4) for c in range(4)]


def ambil_sprite(frames, index, size=(74, 98)):
    fr = frames[index % len(frames)] if frames else None
    if fr is None:
        fallback = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(fallback, (120, 70, 35), fallback.get_rect())
        return fallback
    target_w, target_h = int(size[0]), int(size[1])
    fw, fh = fr.get_size()
    skala = min(target_h / max(1, fh), target_w / max(1, fw))
    out_w = max(1, int(round(fw * skala)))
    out_h = max(1, int(round(fh * skala)))
    return pygame.transform.scale(fr, (out_w, out_h))


portrait_budi = ambil_sprite(gambar_budi, 0, (118, 118))
portrait_sari = ambil_sprite(gambar_sari, 0, (118, 118))
portrait_belanda = ambil_sprite(gambar_belanda, 0, (118, 118))
portrait_jepang = ambil_sprite(gambar_jepang, 0, (118, 118))
portrait_hariyono = ambil_sprite(gambar_hariyono, 0, (118, 118)) if any(gambar_hariyono) else None
portrait_yanto = None


def buat_sprite_peluru(w=10, h=22):
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(surf, (255, 225, 110), (w // 2 - 1, 0, 2, 3))
    pygame.draw.rect(surf, (235, 195, 70), (w // 2 - 2, 3, 4, 3))
    pygame.draw.rect(surf, (215, 220, 228), (w // 2 - 2, 6, 4, 8))
    pygame.draw.rect(surf, (250, 250, 255), (w // 2 - 1, 6, 2, 8))
    pygame.draw.rect(surf, (195, 145, 45), (w // 2 - 3, 14, 6, 7))
    pygame.draw.rect(surf, (240, 195, 80), (w // 2 - 2, 14, 2, 7))
    pygame.draw.rect(surf, (140, 100, 25), (w // 2 - 3, 21, 6, 1))
    return surf


SPRITE_PELURU = pygame.transform.rotate(buat_sprite_peluru(10, 22), 180)


def format_dialog_pembicara(speaker, message):
    msg = str(message)
    if speaker and speaker.strip().lower() != "narator":
        if not (msg.startswith('"') and msg.endswith('"')):
            return f'"{msg}"'
    return msg


def sesuaikan_latar(img, size):
    if img is None:
        return pygame.Surface(size)
    iw, ih = img.get_size()
    skala = max(size[0] / iw, size[1] / ih)
    nw, nh = max(size[0], int(round(iw * skala))), max(size[1], int(round(ih * skala)))
    sudah_diskalakan = pygame.transform.scale(img, (nw, nh))
    x = max(0, (nw - size[0]) // 2)
    y = max(0, (nh - size[1]) // 2)
    return sudah_diskalakan.subsurface((x, y, size[0], size[1])).copy()


def gambar_dialog(speaker, message, portrait=None, prompt=True):
    global halaman_dialog, indeks_huruf_dialog
    box = pygame.Rect(18, 292, 604, 170)
    panel(box, HITAM, PUTIH, 3)
    namew = max(92, HURUF.size(speaker)[0] + 24)
    plakat = pygame.Rect(38, 278, namew, 28)
    panel(plakat, HITAM, PUTIH, 2)
    kanvas.blit(buat_teks(speaker, KECIL), (plakat.x + 10, plakat.y + 6))
    if portrait:
        portrait_img = sesuaikan_dalam(portrait, (112, 112))
        kanvas.blit(portrait_img, (30, 326))
        tx = 158
        maxw = 444
    else:
        tx = 42
        maxw = 560
    teks_halaman, page, daftar_halaman = potongan_halaman_dialog()
    jumlah_huruf_tampil = min(len(teks_halaman), indeks_huruf_dialog)
    terlihat = bungkus_teks(teks_halaman[:jumlah_huruf_tampil], HURUF, maxw) if jumlah_huruf_tampil > 0 else []
    for i, line in enumerate(terlihat[:4]):
        kanvas.blit(buat_teks(line, HURUF), (tx, 326 + i * 27))
    if daftar_halaman > 1:
        kanvas.blit(buat_teks(f"{page + 1}/{daftar_halaman}", KECIL, ABU), (555, 305))
    sudah_selesai = indeks_huruf_dialog >= len(teks_halaman)
    if prompt and sudah_selesai:
        pygame.draw.polygon(kanvas, PUTIH, [(592, 443), (602, 443), (597, 450)])


def gambar_header(title, subjudul=""):
    kanvas.blit(buat_teks(title, JUDUL), (20, 12))
    if subjudul:
        kanvas.blit(buat_teks(subjudul, KECIL), (22, 50))


def gambar_judul():
    kanvas.fill(HITAM)
    pygame.draw.rect(kanvas, (160, 20, 25), (68, 56, 28, 15))
    pygame.draw.rect(kanvas, PUTIH, (68, 71, 28, 15))
    pygame.draw.rect(kanvas, (160, 20, 25), (544, 56, 28, 15))
    pygame.draw.rect(kanvas, PUTIH, (544, 71, 28, 15))

    waktu_judul = buat_teks("WIRA NUSA", JUDUL, EMAS)
    kanvas.blit(waktu_judul, (W // 2 - waktu_judul.get_width() // 2, 54))

    waktu_subjudul = buat_teks("PERISTIWA 10 NOVEMBER 1945", BESAR, PUTIH)
    kanvas.blit(waktu_subjudul, (W // 2 - waktu_subjudul.get_width() // 2, 106))

    panel(pygame.Rect(92, 168, 456, 130), HITAM, PUTIH, 3)
    gambar_teks_terbungkus("Sebuah kisah perjuangan rakyat Surabaya.", 114, 188, 412, HURUF, PUTIH, leading=6)
    gambar_teks_terbungkus("ENTER / SPACE — MULAI", 114, 248, 412, KECIL, EMAS, leading=4)

    bagian_bawah = buat_teks("PIXEL STORY RPG • UAS", KECIL, ABU)
    kanvas.blit(bagian_bawah, (W // 2 - bagian_bawah.get_width() // 2, 365))


PEMBUKA = [
    ("Narator", "Setelah Proklamasi Kemerdekaan Indonesia pada 17 Agustus 1945, rakyat di berbagai daerah menyambutnya dengan sukacita.", None, latar_intro_damai),
    ("Narator", "Namun, situasi politik dan keamanan belum stabil. Jepang yang telah kalah dalam Perang Dunia II masih berada di Indonesia sambil menunggu kedatangan Sekutu untuk melucuti senjata mereka.", None, latar_intro_konflik),
    ("Narator", "Dalam perjanjian internasional, Sekutu mendapat tugas untuk mengurus wilayah bekas jajahan Jepang, termasuk Indonesia, dengan mengirim AFNEI yang dipimpin Letnan Jenderal Sir Philip Christison.", None, latar_intro_konflik),
    ("Narator", "Kedatangan pasukan Sekutu ke Indonesia sebenarnya bertujuan melucuti senjata tentara Jepang dan membebaskan tawanan perang.", None, latar_garis_depan),
    ("Narator", "Namun, di balik misi tersebut, terselip ambisi Belanda yang tergabung dalam NICA untuk kembali menjajah Indonesia.", None, latar_garis_depan),
    ("Narator", "Hal inilah yang kemudian memicu ketegangan di berbagai daerah, terutama di Surabaya, yang dikenal sebagai kota dengan semangat perlawanan tinggi.", None, latar_garis_depan),
]
BAB1 = [
    ("Budi", "Teman-teman, kalian sudah lihat beritanya belum? Sekutu datang ke Indonesia hari ini.", portrait_budi),
    ("Budi", "Mereka bilangnya ingin membebaskan tawanan perang, tapi…", portrait_budi),
    ("Budi", "Aku rasa niat mereka tidak hanya itu saja.", portrait_budi),
    ("Yanto", "Kamu benar, Budi.", None),
    ("Yanto", "Lebih baik kita mempersiapkan diri.", None),
    ("Budi", "Baik, Yanto.", portrait_budi),
    ("Narator", "Budi dan Yanto mempersiapkan perlengkapan mereka sebelum menuju barisan depan.", None),
    ("Narator", "Mereka membawa bambu runcing beserta senjata yang mereka buat sendiri.", None),
    ("Narator", "Membawa semangat membara dan harapan untuk menjaga kemerdekaan Indonesia.", None),
    ("Narator", "Sesuai dengan dugaan mereka, Belanda sebenarnya memiliki niat jahat untuk menguasai Indonesia.", None),
    ("Narator", "Setelah Brigadir Jenderal Mallaby tewas di sekitar Jembatan Merah Surabaya.", None),
    ("Narator", "Sekutu mengancam untuk melancarkan serangan besar-besaran.", None),
    ("Budi", "Kami tidak takut!", portrait_budi),
    ("Perwira Belanda", "Kalau begitu kalian rasakan akibatnya!", portrait_belanda),
]
CABANG1_AWAL = [
    ("Perwira Belanda", "Berani-beraninya kalian tidak mematuhi kami!", portrait_belanda),
    ("Perwira Belanda", "Inilah balasannya!", portrait_belanda),
]
CABANG1_AKHIR = [
    ("Budi", "Kami tidak akan mundur!", portrait_budi),
    ("Yanto", "Budi! Ada kawan kita yang terjebak di rumah warga!", None),
    ("Yanto", "Apa yang akan kita lakukan sekarang?", None),
]
PILIHAN1 = ["Tetap di Garis Depan (+Nyali)", "Membuka Jalur Evakuasi (+Harapan)", "Membuat Taktik Menyerang (+Gema)"]
CABANG1 = [
    [
        ("Perwira Belanda", "Kamu masih mau bertahan?", portrait_belanda),
        ("Perwira Belanda", "Hahaha! Coba saja kalau bisa!", portrait_belanda),
        ("Budi", "Akhirnya kita bisa mengalahkan Belanda!", portrait_budi),
        ("Yanto", "Jangan senang dulu, Budi! Masih ada lawan yang harus kita hadapi lagi!", None),
        ("Budi", "Kamu benar, Yanto!", portrait_budi),
        ("Budi", "Ayo kita jaga tanah air tercinta ini!", portrait_budi),
        ("Narator", "Budi beserta temannya pun berjuang untuk melawan Belanda. Bertumpah darah pun tak bisa terelakkan. Bersama, mereka bertarung dan saling menjaga satu sama lain.", None),
    ],
    [
        ("Budi", "Lebih baik kita utamakan teman kita yang masih terjebak, Yanto!", portrait_budi),
        ("Yanto", "Kamu benar!", None),
        ("Perwira Belanda", "Apakah kalian pikir bisa lari dariku?!", portrait_belanda),
        ("Perwira Belanda", "Jangan berani untuk kabur!", portrait_belanda),
        ("Budi", "Teman-teman! Segera pergi lewat sini!", portrait_budi),
        ("Budi", "Saling jaga satu lain!", portrait_budi),
        ("Narator", "Budi dan lainnya pun membuka jalur evakuasi, membantu teman-temannya yang terjebak. Dengan tindakan ini, banyak warga sipil yang terselamatkan.", None),
    ],
    [
        ("Budi", "Kawan-kawanku! Dengarkan aku!", portrait_budi),
        ("Budi", "Aku punya rencana bagus. Tapi aku butuh bantuan dari kalian semua!", portrait_budi),
        ("Yanto", "Apa itu Budi?", None),
        ("Budi", "Kita buat isyarat kentongan ke kawan kita di daerah sebelah, agar kita bisa menyerang secara serentak!", portrait_budi),
        ("Yanto", "Oke!", None),
        ("Perwira Belanda", "Hahaha! Apa kalian pikir bisa melawan kami?!", portrait_belanda),
        ("Budi", "Kawan-kawan! Ini saatnya!", portrait_budi),
        ("Yanto", "Kita menang Budi!", None),
        ("Budi", "Belum saatnya Yanto! Belanda masih belum mundur! Ayo kita bantu kawan lainnya!", portrait_budi),
        ("Narator", "Dengan persatuan rakyat Indonesia, Budi dan kawan-kawan berhasil menyerang balik Belanda. Tetapi ini masih belum berakhir. Masih ada tantangan yang menunggu mereka di masa depan.", None),
    ],
]
CABANG1[2] = [
    (speaker, message, portrait, gambar_peta_latar_2) if i < 5 else (speaker, message, portrait)
    for i, (speaker, message, portrait) in enumerate(CABANG1[2])
]
BAB2 = [
    ("Narator", "Ketika pertarungan masih memanas dan pertumpah darah terjadi di mana-mana, ada tenaga medis yang ikut berjuang membantu rakyat Indonesia.", None, gambar_peta_latar_2),
    ("Putri", "Sari! Pasokan obat sudah menipis! Tapi masih banyak pejuang yang terluka.", None, gambar_peta_latar_2),
    ("Putri", "Selain itu, rakyat yang terluka mulai kehilangan semangatnya.", None, gambar_peta_latar_2),
    ("Putri", "Apa yang akan kita lakukan sekarang?", None, gambar_peta_latar_2),
    ("Sari", "Tenanglah Putri! Aku pikirkan dulu langkah kita selanjutnya.", portrait_sari, gambar_peta_latar_2),
]
PILIHAN2 = ["Menembus Jalur Berbahaya Demi Obat (+Nyali)", "Merawat Semua yang Luka Tanpa Membeda-bedakan (+Harapan)", "Menguatkan Semangat Pengungsi (+Gema)"]
CABANG2 = [
    [
        ("Sari", "Aku akan mencari obat Putri.", portrait_sari, gambar_peta_latar_2),
        ("Putri", "Apa maksudmu? Di luar sana sangatlah berbahaya!", None, gambar_peta_latar_2),
        ("Sari", "Tidak apa-apa! Aku pasti akan membawakan kalian semua obat.", portrait_sari, gambar_peta_latar_2),
        ("Narator", "Perjalanan Sari dalam mencari obat sangatlah berbahaya. Banyak sekali rintangan yang menghalanginya.", None, gambar_peta_latar_2),
        ("Perwira Belanda", "Hey kamu! Mau ke mana?", portrait_belanda, gambar_peta_latar_2),
        ("Sari", "Jangan halangi aku!", portrait_sari, gambar_peta_latar_2),
        ("Narator", "Sari berhasil membawa obat dan kembali dengan selamat. Kini mereka tidak khawatir kekurangan obat dan menolong banyak pejuang Indonesia.", None, gambar_peta_latar_2),
        ("Putri", "Terima kasih Sari! Berkatmu, banyak nyawa yang terselamatkan.", None, gambar_peta_latar_2),
        ("Sari", "Sama-sama, Putri. Aku senang hati bisa membantu Indonesia untuk ikut berjuang.", portrait_sari, gambar_peta_latar_2),
    ],
    [
        ("Sari", "Kita rawat semua orang yang terluka, Putri.", portrait_sari, gambar_peta_latar_2),
        ("Putri", "Baiklah Sari.", None, gambar_peta_latar_2),
        ("Putri", "Sari! Ada orang yang terluka di luar sana! Bagaimana ini?", None, gambar_peta_latar_2),
        ("Sari", "Aku akan selamatkan mereka, Putri.", portrait_sari, gambar_peta_latar_2),
        ("Narator", "Sari segera pergi ke tempat korban terluka. Walaupun begitu, banyak sekali rintangan yang menghadangnya.", None, gambar_peta_latar_2),
        ("Perwira Belanda", "Hey kamu! Mau ke mana?", portrait_belanda, gambar_peta_latar_2),
        ("Sari", "Jangan halangi aku!", portrait_sari, gambar_peta_latar_2),
        ("Narator", "Sari pun membawa korban yang terluka ke tempat aman. Dengan begitu, Sari bisa menyelamatkan banyak nyawa rakyat Indonesia.", None, gambar_peta_latar_2),
        ("Korban terluka", "Terima kasih telah menyelamatkan nyawa saya.", None, gambar_peta_latar_2),
        ("Sari", "Sama-sama.", portrait_sari, gambar_peta_latar_2),
    ],
    [
        ("Sari", "Kita harus mengembalikan semangat rakyat Indonesia, Putri!", portrait_sari, gambar_peta_latar_2),
        ("Sari", "Ayo kita beri dukungan kepada mereka yang berjuang dan yang terluka!", portrait_sari, gambar_peta_latar_2),
        ("Pikiran Jahat", "Kamu pikir bisa menguatkan semangat rakyat Indonesia?", None, gambar_peta_latar_2),
        ("Pikiran Jahat", "Jangan mimpi!", None, gambar_peta_latar_2),
        ("Narator", "Sari berhasil meningkatkan semangat rakyat Indonesia. Walaupun bukan pejuang di barisan depan, semangatnya untuk melindungi tanah air tetap membara. Banyak korban tergugah oleh dukungannya.", None, gambar_peta_latar_2),
    ],
]

# Chapter 3: Ratna menjaga siaran dan menyatukan suara perjuangan
BAB3 = [
    ("Narator", "Sore menjelang senja di Surabaya. Langit memerah oleh cahaya matahari terbenam dan asap tipis di kejauhan, sementara tekanan di sekitar pusat kota semakin rapat.", None, latar_bab3_senja),
    ("Narator", "Banyak pejuang kelelahan dan korban berjatuhan. Rakyat dilanda kesedihan dan mulai kebingungan dengan nasib tanah air.", None, latar_bab3_battle),
    ("Narator", "Di sisi lain, Ratna masih memegang catatan kabar perjuangan serta mikrofon yang menghubungkan barisan pemuda dan pos relawan.", None, latar_bab3_radio),
    ("Hendra", "Ratna, jalur luar mulai terganggu dan sebagian kawan di sektor timur dengar kabar simpang siur. Kalau suara kita putus sekarang, banyak yang bisa kehilangan arah.", None, latar_bab3_radio),
    ("Ratna", "Suara kita nggak boleh mati, Hendra. Selama masih ada yang mau mendengar, kebenaran dan semangat kota ini harus terus disiarkan.", None, latar_bab3_radio),
    ("Ratna", "Satu kalimat yang tepat bisa membuat yang ragu berdiri tegak lagi dan bikin semua barisan sadar mereka nggak jalan sendirian.", None, latar_bab3_radio),
    ("Hendra", "Lalu apa yang harus kita lakukan sekarang, Ratna?", None, latar_bab3_radio),
]
PILIHAN3 = [
    "Menyiarkan Seruan Bertahan Hingga Titik Terakhir (+Nyali)",
    "Menyerukan Perlindungan Warga & Keselamatan Bersama (+Harapan)",
    "Menyatukan Seluruh Suara Arek & Rakyat Kota (+Gema)",
]
CABANG3 = [
    [
        ("Ratna", "Buka jalur siarannya! Kita harus tetap menyiarkan seruan agar para pejuang di garis depan tidak goyah!", None, latar_bab3_battle),
        ("Hendra", "Baik Ratna! Tapi kamu harus hati-hati. Banyak sekali musuh yang akan mencoba memutus siaran kita!", None, latar_bab3_battle),
        ("Ratna", "Aku tidak takut!", None, latar_bab3_battle),
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!", portrait_belanda, latar_bab3_battle),
        ("Narator", "Walaupun pasukan Belanda mencoba memutus siaran, Ratna dan teman-temannya tidak pantang menyerah dan tetap menyiarkannya ke seluruh rakyat Indonesia. Para pejuang yang sebelumnya pesimis kembali mendapatkan semangat.", None, latar_bab3_battle),
    ],
    [
        ("Ratna", "Masih banyak orang yang terluka, Hendra! Kita harus sisipkan info titik aman dan jalur medis di sela siaran!", None, latar_bab3_radio),
        ("Ratna", "Warga dan yang terluka harus tahu ke mana harus berlindung.", None, latar_bab3_radio),
        ("Hendra", "Kamu benar, Ratna. Kita harus utamakan para korban dulu.", None, latar_bab3_radio),
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!", portrait_belanda, latar_bab3_battle),
        ("Narator", "Para pejuang yang terluka pun bisa dievakuasi berkat siaran Ratna dan teman-temannya. Rakyat tidak kehilangan semangat, dan Ratna terus menyuarakan kobaran semangat kepada mereka yang masih berjuang.", None, latar_bab3_harapan),
    ],
    [
        ("Ratna", "Kita harus menyatukan seluruh rakyat Indonesia, Hendra! Kalau mereka terpecah belah, Indonesia bisa kalah!", None, latar_bab3_radio),
        ("Hendra", "Tapi itu tidak akan mudah. Belanda terus mencoba membelah kita!", None, latar_bab3_radio),
        ("Ratna", "Kita tidak boleh menyerah, Hendra! Kita panggil semua suara pemuda di kali, relawan di pos medis, sampai warga di gang-gang! Hari ini kita satu nama: Wira Nusa!", None, latar_bab3_radio),
        ("Hendra", "Kamu keren Ratna! Bukan cuma satu sudut kota yang bersuara, tapi seluruh nadi perjuangan!", None, latar_bab3_radio),
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!", portrait_belanda, latar_bab3_battle),
        ("Narator", "Suara Ratna bergemuruh ke penghujung Nusantara, membangkitkan semangat rakyat yang berjuang dan membuat semua orang bersatu untuk mempertahankan kemerdekaan.", None, latar_bab3_harapan),
        ("Ratna", "Kita berhasil, Hendra! Semua orang mulai bersatu!", None, latar_bab3_harapan),
        ("Hendra", "Dengan begini Indonesia bisa bangkit lagi!", None, latar_bab3_harapan),
    ],
]
BONUS_DIALOG_PEMBUKA = [
    ("Narator", "Tanggal 19 November 1945. Ketika matahari mulai menyingsing dan pagi berubah menjadi siang, rakyat Indonesia dikejutkan oleh pengibaran bendera Belanda di atap Hotel Yamato.", None, None),
    ("Narator", "Rakyat Indonesia mencoba berunding dengan Ploegman, pemimpin IEV. Akan tetapi, perundingan itu gagal dan ketegangan semakin memuncak.", None, None),
    ("Hariyono", "Kusno! Ayo cepat! Kita harus segera menuju atap Hotel Yamato!", portrait_hariyono),
    ("Kusno Wibowo", "Oke, Yono! Tapi banyak sekali penjaga Belanda di dalam hotel ini!", None),
    ("Hariyono", "Jangan takut, Kusno! Kita cari jalan menuju tangga atap. Tetap waspada!", portrait_hariyono),
    ("Hariyono", "MERDEKA!", portrait_hariyono),
    ("Kusno Wibowo", "MERDEKA!", None),
    ("Narator", "Hariyono dan Kusno memasuki lorong-lorong Hotel Yamato. Lima penjaga Belanda berpatroli di antara ruangan dan persimpangan.", None, None),
]
BONUS_DIALOG_ATAP = [
    ("Narator", "Setelah melewati lorong-lorong hotel, Hariyono dan Kusno akhirnya tiba di dekat tangga menuju atap.", None, None),
    ("Kusno Wibowo", "Yono! Tangga ke atap ada di depan kita!", None),
    ("Hariyono", "Ayo! Kita hentikan pengibaran bendera itu!", portrait_hariyono),
    ("Narator", "Di hadapan mereka, Ploegman menghadang langkah kedua pemuda tersebut.", None, None),
]
BONUS_DIALOG_PLOEGMAN = [
    ("Ploegman", "Kami tidak akan pernah mengakui kedaulatan Indonesia!", portrait_belanda),
    ("Hariyono", "Kami tidak akan membiarkan hal itu! Kemerdekaan Indonesia bukan untuk ditawar!", portrait_hariyono),
    ("Ploegman", "Kalau begitu, hadapi aku!", portrait_belanda),
]
BONUS_DIALOG_SELESAI = [
    ("Narator", "Pertarungan berakhir. Perlawanan di Hotel Yamato menjadi salah satu lambang keberanian rakyat Surabaya dalam mempertahankan kemerdekaan.", None, None),
    ("Kusno Wibowo", "Yono, bendera itu harus segera kita turunkan!", None),
    ("Hariyono", "Benar, Kusno. Kita tidak boleh membiarkan merah putih terus diinjak-injak.", portrait_hariyono),
    ("Narator", "Dengan tekad yang kuat, mereka bergerak menuju atap. Peristiwa Hotel Yamato akan terus dikenang sebagai simbol keberanian dan harga diri bangsa.", None, None),
]

DIALOG_AKHIR = {
    "Gema": [
        ("Narator", "GEMA MERDEKA WIRA NUSA", None, latar_akhir_gema),
        ("Narator", "Pertempuran 10 November tidak hanya dikenang karena dentuman senjata, melainkan karena persatuan luar biasa antara pejuang di garis depan, relawan yang merawat, dan suara yang menyatukan semua orang.", None, latar_akhir_gema),
        ("Narator", "Kota berdiri tegak dengan martabat dan semangat bersama.", None, latar_akhir_gema),
    ],
    "Harapan": [
        ("Narator", "FAJAR HARAPAN DI KOTA PAHLAWAN", None, latar_akhir_harapan),
        ("Narator", "Di tengah reruntuhan dan asap pertempuran, nyawa-nyawa berhasil diselamatkan, luka terobati, dan keluarga saling menguatkan.", None, latar_akhir_harapan),
        ("Narator", "Ketika senja berganti fajar, harapan tumbuh paling kuat, menjadi fondasi kehidupan baru yang damai dan saling menjaga.", None, latar_akhir_harapan),
    ],
    "Nyali": [
        ("Narator", "BARA SATRIA SEPULUH NOVEMBER", None, latar_akhir_nyali),
        ("Narator", "Dengan keberanian yang tak gentar, garis pertahanan dipertahankan hingga akhir.", None, latar_akhir_nyali),
        ("Narator", "Kisah keteguhan hati di medan berat menjadi legenda abadi tentang pantang menyerah mempertahankan tanah air dan kehormatan.", None, latar_akhir_nyali),
    ],
}

keadaan = "TITLE"
daftar_dialog = []
indeks_dialog = 0
halaman_dialog = 0
indeks_huruf_dialog = 0
waktu_animasi_dialog = 0
JEDA_ANIMASI_TEKS = 2  # frames per character (~30 chars/sec at 60 FPS)
daftar_pilihan = []
indeks_pilihan = 0
konteks_pilihan = ""
daftar_nilai = {"Nyali": 0, "Harapan": 0, "Gema": 0}
nomor_battle = 0
mode_battle = "dodge"
waktu_battle = 0
BATAS_FRAME_BATTLE = 1200  # 20 seconds at 60 FPS
pemain = pygame.Rect(W // 2 - 10, 385, 20, 22)
rintangan = []
barang_tujuan = []
jumlah_tujuan = 0
pengejar = pygame.Rect(0, 0, 28, 36)
pemain_peta = pygame.Rect(318, 286, 18, 20)
objek_peta = None
gambar_kentongan = None
if lembar_kentongan:
    try:
        gambar_kentongan = lembar_kentongan.subsurface((390, 20, 260, 980)).copy()
        gambar_kentongan.set_colorkey((62, 44, 41))
        gambar_kentongan = sesuaikan(gambar_kentongan, (24, 40))
    except Exception:
        gambar_kentongan = None
peta_aktif = False
pesan_peta = ""
sudah_ditemukan = False
indeks_latar_cerita = 0
after_branch = 0
dialog_lanjutan = ""
setelah_battle = ""
nyawa_battle = 100
nilai_sinyal = 100.0
jawaban_sinyal = ""
indeks_soal_sinyal = 0
jeda_sinyal = 0
daftar_soal_sinyal = []
umpan_balik_sinyal = ""
ronde_pola = 0
urutan_pola = []
masukan_pola = []
umpan_balik_pola = ""
nomor_pilihan = 1
judul_intro_bab = ""
subjudul_intro_bab = ""
intro_bab_lanjutan = ""
waktu_intro_bab = 0
DURASI_INTRO_BAB = 240  # ~4 detik pada 60 FPS


def ulang_animasi_teks():
    global indeks_huruf_dialog, waktu_animasi_dialog
    indeks_huruf_dialog = 0
    waktu_animasi_dialog = 0


def pesan_dialog_lengkap():
    if not daftar_dialog or indeks_dialog >= len(daftar_dialog):
        return ""
    item = daftar_dialog[indeks_dialog]
    speaker = item[0]
    return format_dialog_pembicara(speaker, item[1])


def portrait_dialog_sekarang():
    if not daftar_dialog or indeks_dialog >= len(daftar_dialog):
        return None
    item = daftar_dialog[indeks_dialog]
    return item[2] if len(item) > 2 else None


def potongan_halaman_dialog():
    pesan_lengkap = pesan_dialog_lengkap()
    portrait = portrait_dialog_sekarang()
    daftar_baris = bungkus_teks(pesan_lengkap, HURUF, 444 if portrait else 560)
    batas_baris = 4
    daftar_halaman = max(1, math.ceil(len(daftar_baris) / batas_baris))
    page = halaman_dialog % daftar_halaman
    start_line = page * batas_baris
    akhir_baris = start_line + batas_baris
    teks_halaman = " ".join(daftar_baris[start_line:akhir_baris])
    return teks_halaman, page, daftar_halaman


def perbarui_animasi_teks():
    global indeks_huruf_dialog, waktu_animasi_dialog
    if keadaan != "DIALOG" or not daftar_dialog or indeks_dialog >= len(daftar_dialog):
        return
    teks_halaman, _, _ = potongan_halaman_dialog()
    total_chars = len(teks_halaman)
    if indeks_huruf_dialog < total_chars:
        waktu_animasi_dialog += 1
        if waktu_animasi_dialog >= JEDA_ANIMASI_TEKS:
            waktu_animasi_dialog = 0
            indeks_huruf_dialog = min(total_chars, indeks_huruf_dialog + 1)


def mulai_intro_bab(title, subjudul, next_state):
    global keadaan, judul_intro_bab, subjudul_intro_bab, intro_bab_lanjutan, waktu_intro_bab
    judul_intro_bab = str(title)
    subjudul_intro_bab = str(subjudul)
    intro_bab_lanjutan = next_state
    waktu_intro_bab = 0
    keadaan = "CHAPTER_INTRO"


def gambar_intro_bab():
    kanvas.fill(HITAM)
    t = waktu_intro_bab
    jumlah_total = DURASI_INTRO_BAB

    if t < 35:
        alpha = int(255 * (t / 35.0))
    elif t > jumlah_total - 35:
        alpha = max(0, int(255 * ((jumlah_total - t) / 35.0)))
    else:
        alpha = 255

    huruf_sudah_tampil = min(len(judul_intro_bab), max(1, t // 4))
    shown_title = judul_intro_bab[:huruf_sudah_tampil]

    y_offset = max(0, int((1.0 - min(1.0, t / 30.0)) * 12))

    permukaan_judul = buat_teks(shown_title, JUDUL, EMAS).convert_alpha()
    permukaan_judul.set_alpha(alpha)
    tx = W // 2 - permukaan_judul.get_width() // 2
    ty = H // 2 - 28 + y_offset
    kanvas.blit(permukaan_judul, (tx, ty))

    # Garis pemisah emas yang melebar dari tengah ke samping
    kemajuan_baris = min(1.0, max(0.0, (t - 12) / 32.0))
    setengah_baris = int(140 * kemajuan_baris)
    if setengah_baris > 0:
        permukaan_baris = pygame.Surface((setengah_baris * 2, 3), pygame.SRCALPHA)
        permukaan_baris.fill((EMAS[0], EMAS[1], EMAS[2], alpha))
        kanvas.blit(permukaan_baris, (W // 2 - setengah_baris, H // 2 + 12 + y_offset))

    # Subjudul muncul memudar setelah judul selesai diketik
    if subjudul_intro_bab and t >= 24:
        transparansi_subjudul = min(alpha, int(255 * min(1.0, (t - 24) / 28.0)))
        permukaan_subjudul = buat_teks(subjudul_intro_bab, KECIL, PUTIH).convert_alpha()
        permukaan_subjudul.set_alpha(transparansi_subjudul)
        sx = W // 2 - permukaan_subjudul.get_width() // 2
        sy = H // 2 + 26 + y_offset
        kanvas.blit(permukaan_subjudul, (sx, sy))


def atur_dialog(daftar_baris, next_state):
    global daftar_dialog, indeks_dialog, halaman_dialog, keadaan, dialog_lanjutan
    daftar_dialog = daftar_baris
    indeks_dialog = 0
    halaman_dialog = 0
    ulang_animasi_teks()
    dialog_lanjutan = next_state
    keadaan = "DIALOG"


def mulai_battle(number, mode="dodge", after="BATTLE_WIN"):
    global keadaan, nomor_battle, mode_battle, waktu_battle, rintangan, pemain, setelah_battle, barang_tujuan, jumlah_tujuan, pengejar, nyawa_battle
    nyawa_battle = 100
    nomor_battle = number
    mode_battle = mode
    waktu_battle = 0
    rintangan = []
    barang_tujuan = []
    jumlah_tujuan = 0
    pemain.center = (W // 2, 370)
    pengejar.center = (W // 2, 125)
    setelah_battle = after
    keadaan = "BATTLE"


def gambar_keadaan_dialog():
    kanvas.fill((22, 16, 12))
    if indeks_dialog < len(daftar_dialog):
        item = daftar_dialog[indeks_dialog]
        speaker, msg, portrait = item[:3]
        bg = item[3] if len(item) > 3 and item[3] is not None else gambar_peta_latar_1
        adegan = pygame.Rect(64, 42, 512, 226)
        panel(adegan, (18, 14, 12), PUTIH, 3)
        if bg:
            kanvas.blit(sesuaikan_latar(bg, (adegan.w - 8, adegan.h - 8)), (adegan.x + 4, adegan.y + 4))
        bayangan = pygame.Surface((adegan.w - 8, adegan.h - 8), pygame.SRCALPHA)
        bayangan.fill((0, 0, 0, 28))
        kanvas.blit(bayangan, (adegan.x + 4, adegan.y + 4))
        gambar_dialog(speaker, msg, portrait)


def tampilan_pilihan():
    kanvas.fill(HITAM)
    gambar_header("PILIHAN", konteks_pilihan)

    kotak_catatan = pygame.Rect(40, 74, 560, 32)
    panel(kotak_catatan, (24, 18, 10), JINGGA, 2)
    teks_catatan = buat_teks("setiap pilihan akan menentukan ending!", KECIL, JINGGA)
    kanvas.blit(teks_catatan, (W // 2 - teks_catatan.get_width() // 2, kotak_catatan.y + (kotak_catatan.h - teks_catatan.get_height()) // 2))

    for i, opt in enumerate(daftar_pilihan):
        r = pygame.Rect(40, 122 + i * 96, 560, 76)
        panel(r, HITAM, EMAS if i == indeks_pilihan else PUTIH, 3)
        prefix = "▶ " if i == indeks_pilihan else "  "
        gambar_teks_terbungkus(prefix + opt, r.x + 22, r.y + 22, r.w - 44, HURUF, EMAS if i == indeks_pilihan else PUTIH)
    kanvas.blit(buat_teks("UP/DOWN  •  ENTER", KECIL, ABU), (20, 444))


MAP_W, MAP_H = (dunia_peta.get_size() if dunia_peta else (1536, 858))
gambar_mask_jalan = ambil_aset("walkable_mask.png")
mask_jalan = pygame.transform.scale(gambar_mask_jalan, (MAP_W, MAP_H)) if gambar_mask_jalan else None
# Ukuran karakter disesuaikan dengan map baru (75% dari ukuran map sebelumnya)
SKALA_PETA_BARU = 0.75

pemain_peta = pygame.Rect(0, 0, 18, 14)
mode_peta = "kentongan"
arah_peta = 0
animasi_peta = 0
sudah_ditemukan = False
pesan_peta = ""
kamera_peta_x = 0
kamera_peta_y = 0
barang_obat = []
jumlah_obat = 0
nyawa_peta = 100
pengejar_peta = pygame.Rect(0, 0, 18, 14)
arah_pengejar_peta = 3
jeda_kena_serang = 0
posisi_awal_peta = (220, 565)
kotak_target_peta = pygame.Rect(0, 0, 36, 52)
kilatan_reset_peta = 0
target_acak_peta = (0.0, 0.0)
waktu_jalan_musuh = 0
posisi_pengejar_x = 0.0
posisi_pengejar_y = 0.0
waktu_pengejar_terhenti = 0
patroli_perwira = []
gambar_kentongan = ambil_aset("kentongan_object.png")

# Data Bonus Chapter: labirin Hotel Yamato
# Pengaturan mudah diubah:
UKURAN_SPRITE_BONUS = (36, 48)  # Ukuran tampilan Hariyono dan perwira di labirin
KECEPATAN_KEJAR_PERWIRA = 2.4   # Kecepatan perwira saat mengejar Hariyono
BONUS_W, BONUS_H = latar_hotel_yamato.get_size() if latar_hotel_yamato else (1678, 937)
if mask_hotel_yamato_asli:
    mask_hotel_yamato = pygame.transform.scale(mask_hotel_yamato_asli, (BONUS_W, BONUS_H))
else:
    mask_hotel_yamato = None
pemain_bonus = pygame.Rect(0, 0, 16, 12)
spawn_bonus = (int(BONUS_W * 0.055), int(BONUS_H * 0.90))
tujuan_bonus = (int(BONUS_W * 0.93), int(BONUS_H * 0.15))
kamera_bonus = (0, 0)
arah_bonus = 0
animasi_bonus = 0
penjaga_bonus = []
pesan_bonus = "Cari jalan menuju tangga atap. Hindari lima penjaga Belanda!"
bonus_battle_aktif = False
bonus_sudah_selesai = False


def bonus_titik_bisa_dilewati(x, y):
    if mask_hotel_yamato is None:
        return 0 <= x < BONUS_W and 0 <= y < BONUS_H
    ix, iy = int(x), int(y)
    if ix < 0 or iy < 0 or ix >= BONUS_W or iy >= BONUS_H:
        return False
    warna = mask_hotel_yamato.get_at((ix, iy))
    return warna.r > 180 and warna.g > 180 and warna.b > 180


def bonus_posisi_aman(rect):
    y = rect.bottom - 2
    return all(bonus_titik_bisa_dilewati(x, y) for x in (rect.left + 3, rect.centerx, rect.right - 3))


def bonus_titik_putih_terdekat(titik, radius=180):
    tx, ty = titik
    for jarak in range(0, radius + 1, 4):
        for dx in range(-jarak, jarak + 1, 4):
            for dy in (-jarak, jarak):
                x, y = tx + dx, ty + dy
                r = pygame.Rect(0, 0, pemain_bonus.w, pemain_bonus.h)
                r.center = (x, y)
                if bonus_posisi_aman(r):
                    return (x, y)
        for dy in range(-jarak + 4, jarak, 4):
            for dx in (-jarak, jarak):
                x, y = tx + dx, ty + dy
                r = pygame.Rect(0, 0, pemain_bonus.w, pemain_bonus.h)
                r.center = (x, y)
                if bonus_posisi_aman(r):
                    return (x, y)
    return (tx, ty)


def bonus_titik_acak(jauh_dari=None, jarak_min=0):
    for _ in range(5000):
        x = random.randint(8, BONUS_W - 8)
        y = random.randint(8, BONUS_H - 8)
        r = pygame.Rect(0, 0, 16, 12)
        r.center = (x, y)
        if not bonus_posisi_aman(r):
            continue
        if jauh_dari is not None and math.hypot(x - jauh_dari[0], y - jauh_dari[1]) < jarak_min:
            continue
        return (x, y)
    return bonus_titik_putih_terdekat((BONUS_W // 2, BONUS_H // 2), max(BONUS_W, BONUS_H))


def mulai_bonus_labirin():
    global keadaan, pemain_bonus, spawn_bonus, tujuan_bonus, penjaga_bonus, pesan_bonus, arah_bonus, animasi_bonus
    spawn_bonus = bonus_titik_putih_terdekat((int(BONUS_W * 0.055), int(BONUS_H * 0.90)), 260)
    tujuan_bonus = bonus_titik_putih_terdekat((int(BONUS_W * 0.93), int(BONUS_H * 0.15)), 260)
    pemain_bonus.center = spawn_bonus
    penjaga_bonus = []
    for i in range(5):
        pos = bonus_titik_acak(jauh_dari=spawn_bonus, jarak_min=170 + i * 15)
        kotak = pygame.Rect(0, 0, 16, 12)
        kotak.center = (int(pos[0]), int(pos[1]))
        penjaga_bonus.append({"kotak": kotak, "x": float(kotak.centerx), "y": float(kotak.centery),
                              "target": bonus_titik_acak(jauh_dari=pos, jarak_min=90),
                              "waktu": random.randint(100, 220), "arah": random.randrange(4),
                              "kecepatan": random.uniform(0.65, 1.0)})
    pesan_bonus = "Cari tangga di ujung kanan atas. Hindari lima penjaga!"
    arah_bonus = 0
    animasi_bonus = 0
    keadaan = "BONUS_MAZE"


def gambar_pandangan_bonus(kamera_x, kamera_y, area, radius=185):
    """Gelapkan area labirin di luar lingkaran pandangan Hariyono.

    Overlay hanya diterapkan pada area dunia permainan, bukan panel HUD.
    Bagian tengah dibuat transparan dengan gradasi lembut ke tepi.
    """
    lapisan_gelap = pygame.Surface((W, area.h), pygame.SRCALPHA)
    lapisan_gelap.fill((0, 0, 0, 248))

    pusat_x = int(pemain_bonus.centerx - kamera_x)
    pusat_y = int(pemain_bonus.centery - kamera_y)

    # Alpha makin kecil saat mendekati pusat pandangan.
    # Menggambar dari lingkaran besar ke kecil menghasilkan tepi bergradasi.
    langkah_gradasi = 4
    for r in range(radius, -1, -langkah_gradasi):
        perbandingan = r / max(1, radius)
        alpha = int(248 * (perbandingan ** 2.2))
        pygame.draw.circle(lapisan_gelap, (0, 0, 0, alpha),
                           (pusat_x, pusat_y), r)

    kanvas.blit(lapisan_gelap, (0, area.y))


def gambar_bonus_labirin():
    global kamera_bonus
    kanvas.fill(HITAM)
    area = pygame.Rect(0, 42, W, H - 84)
    kamera_x = max(0, min(BONUS_W - W, pemain_bonus.centerx - W // 2))
    kamera_y = max(0, min(BONUS_H - area.h, pemain_bonus.centery - area.h // 2))
    kamera_bonus = (kamera_x, kamera_y)
    if latar_hotel_yamato:
        kanvas.blit(latar_hotel_yamato, (area.x - kamera_x, area.y - kamera_y))
    else:
        kanvas.fill((25, 12, 10), area)
    # Penanda tangga tujuan dibuat halus agar pemain tahu arah akhir.
    gx, gy = tujuan_bonus
    pygame.draw.circle(kanvas, (245, 190, 90), (gx - kamera_x, gy - kamera_y + area.y), 8, 2)
    for penjaga in penjaga_bonus:
        kotak = penjaga["kotak"]
        frame = penjaga["arah"] * 4 + ((animasi_bonus // 9) % 4)
        sprite = ambil_sprite(gambar_belanda, frame, UKURAN_SPRITE_BONUS)
        kanvas.blit(sprite, (kotak.centerx - kamera_x - sprite.get_width() // 2,
                             kotak.bottom - kamera_y + area.y - sprite.get_height()))
    frame = arah_bonus * 4 + ((animasi_bonus // 8) % 4)
    sprite_hariyono = ambil_sprite(gambar_hariyono, frame, UKURAN_SPRITE_BONUS)
    kanvas.blit(sprite_hariyono, (pemain_bonus.centerx - kamera_x - sprite_hariyono.get_width() // 2,
                                  pemain_bonus.bottom - kamera_y + area.y - sprite_hariyono.get_height()))

    # Efek batas pandangan: hanya area di sekitar Hariyono yang terlihat.
    # Diletakkan setelah menggambar map/karakter, tetapi sebelum HUD.
    gambar_pandangan_bonus(kamera_x, kamera_y, area, radius=185)

    panel(pygame.Rect(8, 7, 624, 31), (12, 8, 8), (190, 105, 65), 2)
    kanvas.blit(buat_teks("BONUS CHAPTER: HOTEL YAMATO", KECIL, EMAS), (18, 16))
    panel(pygame.Rect(8, 405, 624, 67), (12, 8, 8), (190, 105, 65), 2)
    kanvas.blit(buat_teks(pesan_bonus, KECIL, PUTIH), (18, 418))
    kanvas.blit(buat_teks("WASD / PANAH: BERGERAK  •  CARI TANGGA ATAP", KECIL, ABU), (18, 446))


def perbarui_bonus_labirin():
    global arah_bonus, animasi_bonus, pesan_bonus, keadaan
    keys = pygame.key.get_pressed()
    dx = (1 if keys[pygame.K_d] or keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_a] or keys[pygame.K_LEFT] else 0)
    dy = (1 if keys[pygame.K_s] or keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_w] or keys[pygame.K_UP] else 0)
    if dx and dy:
        dx *= 0.7071
        dy *= 0.7071
    if dx or dy:
        animasi_bonus += 1
        arah_bonus = 1 if dx > 0 else 3 if dx < 0 else 0 if dy > 0 else 2
        langkah = 2.5
        uji = pemain_bonus.copy(); uji.x += int(round(dx * langkah))
        if bonus_posisi_aman(uji): pemain_bonus.x = uji.x
        uji = pemain_bonus.copy(); uji.y += int(round(dy * langkah))
        if bonus_posisi_aman(uji): pemain_bonus.y = uji.y
    else:
        animasi_bonus = 0
    for penjaga in penjaga_bonus:
        penjaga["waktu"] -= 1
        # Perwira mulai mengejar Hariyono jika jaraknya cukup dekat.
        jarak_ke_pemain = math.hypot(
            pemain_bonus.centerx - penjaga["x"],
            pemain_bonus.centery - penjaga["y"]
        )
        radius_kejar = 185
        sedang_mengejar = jarak_ke_pemain <= radius_kejar

        if sedang_mengejar:
            tx, ty = pemain_bonus.center
            kecepatan = KECEPATAN_KEJAR_PERWIRA
        else:
            tx, ty = penjaga["target"]
            kecepatan = penjaga["kecepatan"]
            vx_acak, vy_acak = tx - penjaga["x"], ty - penjaga["y"]
            jarak_acak = math.hypot(vx_acak, vy_acak)
            if jarak_acak < 10 or penjaga["waktu"] <= 0:
                penjaga["target"] = bonus_titik_acak((penjaga["x"], penjaga["y"]), 75)
                penjaga["waktu"] = random.randint(100, 220)
                tx, ty = penjaga["target"]

        vx, vy = tx - penjaga["x"], ty - penjaga["y"]
        jarak = math.hypot(vx, vy)
        if jarak > 0.1:
            vx = vx / jarak * kecepatan
            vy = vy / jarak * kecepatan
            # Cek sumbu satu per satu agar perwira tidak menembus dinding.
            uji = penjaga["kotak"].copy()
            uji.x = int(round(penjaga["x"] + vx))
            if bonus_posisi_aman(uji):
                penjaga["x"] += vx
                penjaga["kotak"].x = uji.x
            else:
                # Jika jalur langsung terhalang, cari titik patroli baru.
                if sedang_mengejar:
                    penjaga["target"] = bonus_titik_acak((penjaga["x"], penjaga["y"]), 20)
                    penjaga["waktu"] = 30
            uji = penjaga["kotak"].copy()
            uji.y = int(round(penjaga["y"] + vy))
            if bonus_posisi_aman(uji):
                penjaga["y"] += vy
                penjaga["kotak"].y = uji.y
            else:
                if sedang_mengejar:
                    penjaga["target"] = bonus_titik_acak((penjaga["x"], penjaga["y"]), 20)
                    penjaga["waktu"] = 30
            penjaga["arah"] = 1 if abs(vx) > abs(vy) and vx > 0 else 3 if abs(vx) > abs(vy) else 0 if vy > 0 else 2

        if penjaga["kotak"].colliderect(pemain_bonus):
            pemain_bonus.center = spawn_bonus
            pesan_bonus = "Hariyono tertangkap perwira! Kembali ke titik awal labirin."
            break
    if math.hypot(pemain_bonus.centerx - tujuan_bonus[0], pemain_bonus.centery - tujuan_bonus[1]) < 24:
        atur_dialog(BONUS_DIALOG_ATAP, "BONUS_PLOEGMAN")



def cek_jalan_bisa_dilewati(x, y):
    if mask_jalan is None:
        return 40 <= x <= MAP_W - 40 and 515 <= y <= 585
    ix = int(round(x))
    iy = int(round(y))
    if ix < 0 or iy < 0 or ix >= mask_jalan.get_width() or iy >= mask_jalan.get_height():
        return False
    c = mask_jalan.get_at((ix, iy))
    # Pastikan piksel terang (jalan) dan bukan area sawah/gelap
    return c[0] > 180 and c[1] > 180 and c[2] > 180


def kaki_pemain_di_jalan(rect):
    posisi_kaki_y = rect.bottom - 2
    # Cek titik kaki kiri, tengah, dan kanan agar tidak ada bagian kaki yang menginjak sawah
    return (
        cek_jalan_bisa_dilewati(rect.left + 5, posisi_kaki_y)
        and cek_jalan_bisa_dilewati(rect.centerx, posisi_kaki_y)
        and cek_jalan_bisa_dilewati(rect.right - 5, posisi_kaki_y)
    )


def titik_jalan_acak(lebar=18, tinggi=14, jarak_dari=None, jarak_min=0):
    """Pilih titik acak pada area putih walkable mask, dengan ukuran collision."""
    for _ in range(1200):
        x = random.randint(0, MAP_W - 1)
        y = random.randint(0, MAP_H - 1)
        uji_posisi = pygame.Rect(0, 0, lebar, tinggi)
        uji_posisi.center = (x, y)
        if not kaki_pemain_di_jalan(uji_posisi):
            continue
        if jarak_dari is not None:
            dx = x - jarak_dari[0]
            dy = y - jarak_dari[1]
            if dx * dx + dy * dy < jarak_min * jarak_min:
                continue
        return (float(x), float(y))
    # Jika sampling acak gagal, gunakan posisi awal yang diketahui
    return (float(posisi_awal_peta[0]), float(posisi_awal_peta[1]))


def buat_patrol_perwira(jumlah=5):
    """Buat lima perwira yang berjalan menuju titik acak di area jalan."""
    daftar = []
    for i in range(jumlah):
        posisi = titik_jalan_acak()
        kotak = pygame.Rect(0, 0, 18, 14)
        kotak.center = (int(posisi[0]), int(posisi[1]))
        daftar.append({
            "kotak": kotak,
            "posisi_x": float(kotak.centerx),
            "posisi_y": float(kotak.centery),
            "target": titik_jalan_acak(),
            "arah": random.choice([0, 1, 2, 3]),
            "waktu": random.randint(70, 180),
            "kecepatan": random.uniform(0.75, 1.15),
        })
    return daftar


def mulai_peta(mode="kentongan"):
    global keadaan, peta_aktif, pesan_peta, sudah_ditemukan, objek_peta, pemain_peta, mode_peta
    global barang_obat, jumlah_obat, nyawa_peta, pengejar_peta, posisi_awal_peta, arah_peta, animasi_peta, arah_pengejar_peta, jeda_kena_serang
    global kilatan_reset_peta, target_acak_peta, waktu_jalan_musuh, patroli_perwira
    keadaan = "MAP"
    peta_aktif = True
    mode_peta = mode
    sudah_ditemukan = False
    barang_obat = []
    jumlah_obat = 0
    nyawa_peta = 100
    kilatan_reset_peta = 0
    waktu_jalan_musuh = 0
    if mode == "kentongan":
        pesan_peta = "Cari kentongan di jalan desa. Dekati objek lalu tekan E."
        posisi_awal_peta = (180, 800)
        objek_peta = pygame.Rect(0, 0, 20, 24)
        objek_peta.center = titik_jalan_acak(lebar=20, tinggi=24)
    else:
        pesan_peta = "Cari 3 paket obat. Lima perwira berpatroli—hindari sentuhan!"
        posisi_awal_peta = (180, 800)
        objek_peta = None
        global posisi_pengejar_x, posisi_pengejar_y, waktu_pengejar_terhenti
        barang_obat = []
        # Letakkan 3 paket obat secara acak, semuanya di area putih mask
        for _ in range(3):
            titik_obat = titik_jalan_acak(
                lebar=18, tinggi=18,
                jarak_dari=barang_obat[-1].center if barang_obat else None,
                jarak_min=120
            )
            kotak_obat = pygame.Rect(0, 0, 18, 18)
            kotak_obat.center = (int(titik_obat[0]), int(titik_obat[1]))
            barang_obat.append(kotak_obat)
        pengejar_peta.center = (520, 800)
        posisi_pengejar_x = float(pengejar_peta.centerx)
        posisi_pengejar_y = float(pengejar_peta.centery)
        arah_pengejar_peta = 1
        waktu_pengejar_terhenti = 0
        target_acak_peta = titik_jalan_acak()
        patroli_perwira = buat_patrol_perwira(5)
    pemain_peta.center = posisi_awal_peta
    arah_peta = 0
    animasi_peta = 0
    jeda_kena_serang = 0


def gambar_ikon_obat(x, y):
    pygame.draw.rect(kanvas, (190, 55, 45), (x - 9, y - 7, 18, 15))
    pygame.draw.rect(kanvas, (235, 210, 185), (x - 5, y - 5, 10, 11))
    pygame.draw.rect(kanvas, (200, 45, 45), (x - 2, y - 4, 4, 9))
    pygame.draw.rect(kanvas, (200, 45, 45), (x - 4, y - 1, 8, 3))
    pygame.draw.rect(kanvas, (90, 40, 25), (x - 9, y - 7, 18, 15), 1)


def kamera_peta():
    view_h = H - 88
    kamera_x = max(0, min(MAP_W - W, pemain_peta.centerx - W // 2))
    kamera_y = max(0, min(MAP_H - view_h, pemain_peta.centery - view_h // 2))
    return int(kamera_x), int(kamera_y)


def gambar_peta():
    kanvas.fill(HITAM)
    view = pygame.Rect(0, 44, W, H - 88)
    kamera_x, kamera_y = kamera_peta()
    if dunia_peta:
        kanvas.blit(dunia_peta, (view.x - kamera_x, view.y - kamera_y))
    else:
        kanvas.fill((75, 60, 40), view)
    if mode_peta == "kentongan" and not sudah_ditemukan:
        krect = pygame.Rect(objek_peta.x - kamera_x, objek_peta.y - kamera_y + view.y, objek_peta.w, objek_peta.h)
        if gambar_kentongan:
            k = sesuaikan(gambar_kentongan, (28, 46))
            kanvas.blit(k, (krect.x - 4, krect.y - 12))
        else:
            pygame.draw.rect(kanvas, (145, 85, 25), krect)
        kanvas.blit(buat_teks("KENTONGAN", KECIL, EMAS), (krect.x - 18, krect.y - 22))
    elif mode_peta == "medicine":
        for item in barang_obat:
            gambar_ikon_obat(item.centerx - kamera_x, item.centery - kamera_y + view.y)
        for perwira in patroli_perwira:
            frame_perwira = perwira["arah"] * 4 + ((animasi_peta // 8) % 4)
            sprite_perwira = ambil_sprite(gambar_belanda, frame_perwira, (38, 50))
            kotak_perwira = perwira["kotak"]
            kanvas.blit(sprite_perwira, (kotak_perwira.centerx - kamera_x - sprite_perwira.get_width() // 2, kotak_perwira.bottom - kamera_y + view.y - sprite_perwira.get_height()))
    frame_col = (animasi_peta // 7) % 4
    frame_idx = arah_peta * 4 + frame_col
    gambar_pemain = gambar_budi if mode_peta == "kentongan" else gambar_sari
    p = ambil_sprite(gambar_pemain, frame_idx, (42, 55))
    kanvas.blit(p, (pemain_peta.centerx - kamera_x - p.get_width() // 2, pemain_peta.bottom - kamera_y + view.y - p.get_height()))
    panel(pygame.Rect(8, 8, 624, 34), HITAM, PUTIH, 2)
    title = "MISI: TEMUKAN KENTONGAN" if mode_peta == "kentongan" else "BATTLE 5: CARI OBAT"
    kanvas.blit(buat_teks(title, KECIL, EMAS), (18, 18))
    if mode_peta == "medicine":
        kanvas.blit(buat_teks(f"OBAT {jumlah_obat}/3  •  HINDARI 5 PERWIRA", KECIL, PUTIH), (345, 18))
    panel(pygame.Rect(8, 405, 624, 67), HITAM, PUTIH, 2)
    kanvas.blit(buat_teks(pesan_peta, KECIL), (18, 418))
    kanvas.blit(
        buat_teks(
            "WASD / ARROWS • E INTERACT" if mode_peta == "kentongan" else "WASD / ARROWS • AMBIL OBAT • SENTUH PERWIRA = RESET",
            KECIL,
            ABU,
        ),
        (18, 446),
    )


def gambar_battle():
    kanvas.fill(HITAM)
    if mode_battle == "signal":
        subjudul = "PERTAHANKAN SIARAN RADIO • HITUNG JAWABAN"
        gambar_header(f"BATTLE {nomor_battle}: JAGA SIARAN", subjudul)
        panel(pygame.Rect(40, 100, 560, 300), HITAM, PUTIH, 3)
        kanvas.blit(buat_teks(f"SOAL {min(indeks_soal_sinyal+1,10)}/10", BESAR, EMAS), (65, 125))
        if indeks_soal_sinyal < len(daftar_soal_sinyal):
            q, jawaban = daftar_soal_sinyal[indeks_soal_sinyal]
            kanvas.blit(buat_teks(q, BESAR, PUTIH), (80, 185))
        kanvas.blit(buat_teks("JAWABAN: " + (jawaban_sinyal or "_"), HURUF, HIJAU), (80, 245))
        kanvas.blit(buat_teks(umpan_balik_sinyal, KECIL, EMAS), (80, 285))
        kanvas.blit(buat_teks("Ketik angka • ENTER untuk mengirim", KECIL, ABU), (80, 325))
        bar = pygame.Rect(80, 365, 470, 22)
        panel(bar, (35, 35, 35), PUTIH, 2)
        pygame.draw.rect(kanvas, (50, 210, 120), (bar.x+2,bar.y+2,int((bar.w-4)*nilai_sinyal/100),bar.h-4))
        kanvas.blit(buat_teks(f"SIGNAL {int(nilai_sinyal)}%", KECIL, EMAS), (80, 392))
        return
    if mode_battle == "pattern":
        gambar_header("BATTLE 7: GELOMBANG HARAPAN", "IKUTI POLA ARAH • 4 RONDE")
        panel(pygame.Rect(70, 110, 500, 285), HITAM, PUTIH, 3)
        kanvas.blit(buat_teks(f"RONDE {ronde_pola+1}/4", BESAR, EMAS), (100, 140))
        ditampilkan = " ".join(label_tombol_pola(k) for k in urutan_pola)
        kanvas.blit(buat_teks("POLA: " + ditampilkan, BESAR, PUTIH), (100, 210))
        kanvas.blit(buat_teks("INPUT: " + " ".join(label_tombol_pola(k) for k in masukan_pola), HURUF, HIJAU), (100, 265))
        kanvas.blit(buat_teks(umpan_balik_pola, KECIL, EMAS), (100, 315))
        kanvas.blit(buat_teks("TEKAN TOMBOL PANAH SESUAI URUTAN", KECIL, ABU), (100, 355))
        return
    gambar_header(f"BATTLE {nomor_battle}", "HINDARI PELURU • BERTAHAN")
    arena = pygame.Rect(90, 100, 460, 300)
    panel(arena, HITAM, PUTIH, 4)

    for h in rintangan:
        gambar_peluru = sesuaikan(SPRITE_PELURU, (max(8, h.w + 3), max(16, h.h + 5)))
        tempel_tengah(gambar_peluru, h.centerx, h.centery)

    for item in barang_tujuan:
        pygame.draw.rect(kanvas, EMAS if mode_battle == "medicine" else HIJAU, item)
        pygame.draw.rect(kanvas, PUTIH, item, 1)

    if mode_battle == "medicine":
        musuh = ambil_sprite(gambar_belanda, 4, (34, 42))
        tempel_tengah(musuh, pengejar.centerx, pengejar.centery)
    elif bonus_battle_aktif:
        musuh = ambil_sprite(gambar_belanda, 4, (34, 42))
        tempel_tengah(musuh, W // 2, 125)

    gambar_karakter = gambar_hariyono if bonus_battle_aktif else (gambar_sari if mode_battle == "medicine" else gambar_budi)
    char_sprite = ambil_sprite(gambar_karakter, 0, (26, 30))
    tempel_tengah(char_sprite, pemain.centerx, pemain.centery)

    kanvas.blit(buat_teks("HP", KECIL), (100, 415))
    hpbar = pygame.Rect(130, 414, 160, 12)
    panel(hpbar, (40, 40, 40), PUTIH, 1)
    pygame.draw.rect(kanvas, (220, 70, 70), (hpbar.x + 1, hpbar.y + 1, max(0, int((nyawa_battle / 100) * 158)), 10))
    kanvas.blit(buat_teks("WASD / ARROW KEYS", KECIL), (320, 415))
    detik_tersisa = max(0, (BATAS_FRAME_BATTLE - waktu_battle + 59) // 60)
    kanvas.blit(buat_teks(f"TIME {detik_tersisa}s", KECIL, EMAS), (490, 78))


def mulai_pilihan(which):
    global konteks_pilihan, daftar_pilihan, indeks_pilihan, keadaan, nomor_pilihan
    konteks_pilihan = {1: "CHAPTER 1", 2: "CHAPTER 2", 3: "CHAPTER 3"}.get(which, "CHAPTER")
    daftar_pilihan = {1: PILIHAN1, 2: PILIHAN2, 3: PILIHAN3}.get(which, PILIHAN1)[:]
    indeks_pilihan = 0
    keadaan = "CHOICE"
    nomor_pilihan = which


def jalur_pilihan1(index):
    global daftar_nilai, after_branch
    daftar_nilai[["Nyali", "Harapan", "Gema"][index]] += 1
    if index == 0:
        atur_dialog(CABANG1[0][:2], "B1_BATTLE2")
    elif index == 1:
        atur_dialog(CABANG1[1][:3], "B1_BATTLE3")
    else:
        atur_dialog(CABANG1[2][:5], "B1_MAP")


def jalur_pilihan2(index):
    global daftar_nilai
    daftar_nilai[["Nyali", "Harapan", "Gema"][index]] += 1
    if index == 0:
        atur_dialog(CABANG2[0][:6], "B2_MAP5")
    elif index == 1:
        atur_dialog(CABANG2[1][:6], "B2_BATTLE6")
    else:
        atur_dialog(CABANG2[2][:4], "B2_BATTLE7")


pilihan3_terakhir = "Gema"
def jalur_pilihan3(index):
    global daftar_nilai, pilihan3_terakhir
    pilihan3_terakhir = ["Nyali", "Harapan", "Gema"][index]
    daftar_nilai[pilihan3_terakhir] += 1
    atur_dialog(CABANG3[index], f"C3_BATTLE{8+index}")

def mulai_battle_sinyal(number, after):
    global keadaan, nomor_battle, mode_battle, waktu_battle, setelah_battle, nilai_sinyal, jawaban_sinyal, indeks_soal_sinyal, jeda_sinyal, daftar_soal_sinyal, umpan_balik_sinyal
    nomor_battle = number
    mode_battle = "signal"
    waktu_battle = 0
    setelah_battle = after
    nilai_sinyal = 100.0
    jawaban_sinyal = ""
    indeks_soal_sinyal = 0
    jeda_sinyal = 0
    umpan_balik_sinyal = ""
    daftar_soal_sinyal = buat_soal_matematika(10)
    keadaan = "BATTLE"

def buat_soal_matematika(jumlah):
    qs=[]
    for i in range(jumlah):
        level=i
        if level < 2:
            a,b=random.randint(10,45),random.randint(5,25); op=random.choice(["+","-"])
        elif level < 4:
            a,b=random.randint(3,12),random.randint(3,12); op="×"
        elif level < 6:
            b=random.randint(2,9); a=b*random.randint(3,12); op="÷"
        elif level < 8:
            b,c=random.randint(3,8),random.randint(2,5)
            op=random.choice(["+×","-×"])
            a=random.randint(8,25) if op=="+×" else b*c+random.randint(8,25)
        else:
            op=random.choice(["+","-"])
            b=random.randint(5,25)
            a=random.randint(20,60) if op=="+" else b+random.randint(20,60)
        if op=="+": q=f"{a} + {b}"; jawaban=a+b
        elif op=="-": q=f"{a} - {b}"; jawaban=a-b
        elif op=="×": q=f"{a} × {b}"; jawaban=a*b
        elif op=="÷": q=f"{a} ÷ {b}"; jawaban=a//b
        elif op=="+×": q=f"{a} + {b} × {c}"; jawaban=a+b*c
        else: q=f"{a} - {b} × {c}"; jawaban=a-b*c
        qs.append((q,jawaban))
    return qs

def mulai_battle_pola(after):
    global keadaan,nomor_battle,mode_battle,setelah_battle,ronde_pola,urutan_pola,masukan_pola,umpan_balik_pola,waktu_battle
    nomor_battle=7; mode_battle="pattern"; setelah_battle=after; waktu_battle=0; ronde_pola=0; masukan_pola=[]; umpan_balik_pola=""
    urutan_pola=[random.choice([pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT]) for _ in range(3)]
    keadaan="BATTLE"

def label_tombol_pola(k):
    return {pygame.K_UP:"↑",pygame.K_DOWN:"↓",pygame.K_LEFT:"←",pygame.K_RIGHT:"→"}.get(k,"?")

def dialog_selanjutnya():
    global indeks_dialog, halaman_dialog, indeks_huruf_dialog, keadaan
    if not daftar_dialog or indeks_dialog >= len(daftar_dialog):
        keadaan = dialog_lanjutan
        return
    teks_halaman, page, daftar_halaman = potongan_halaman_dialog()
    if indeks_huruf_dialog < len(teks_halaman):
        indeks_huruf_dialog = len(teks_halaman)
        return
    if halaman_dialog + 1 < daftar_halaman:
        halaman_dialog += 1
        ulang_animasi_teks()
        return
    halaman_dialog = 0
    indeks_dialog += 1
    ulang_animasi_teks()
    if indeks_dialog >= len(daftar_dialog):
        keadaan = dialog_lanjutan


def tampilkan_cabang1_setelah_battle(index):
    if index == 0:
        atur_dialog(CABANG1[0][2:], "B1_DONE")
    elif index == 1:
        atur_dialog(CABANG1[1][3:], "B1_DONE")
    else:
        atur_dialog(CABANG1[2][6:], "B1_DONE")


def tampilkan_cabang2_setelah_battle(index):
    if index == 0:
        atur_dialog(CABANG2[0][6:], "CH2_DONE")
    else:
        atur_dialog(CABANG2[1][6:], "CH2_DONE")


def pilih_hasil_battle():
    global keadaan
    keadaan = "BATTLE_WIN"


# main loop
program_berjalan = True
while program_berjalan:
    dt = jam.tick(60)
    perbarui_animasi_teks()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            program_berjalan = False
        elif event.type == pygame.VIDEORESIZE and not layar_penuh:
            layar = pygame.display.set_mode((max(320, event.w), max(240, event.h)), pygame.RESIZABLE)
        elif event.type == pygame.KEYDOWN:
            cek_tombol_layar_penuh = (
                event.key == pygame.K_F11
                or getattr(event, "scancode", None) == 68
                or (event.key == pygame.K_f and keadaan not in ("MAP", "BATTLE"))
                or (event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT))
            )
            if cek_tombol_layar_penuh:
                ubah_layar_penuh()
                continue
            if keadaan == "TITLE":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    atur_dialog(PEMBUKA, "CH1_START")
            elif keadaan == "CHAPTER_INTRO":
                if event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE) and waktu_intro_bab >= 20:
                    keadaan = intro_bab_lanjutan
            elif keadaan == "DIALOG":
                if event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                    dialog_selanjutnya()
            elif keadaan == "CHOICE":
                if event.key in (pygame.K_UP, pygame.K_w):
                    indeks_pilihan = (indeks_pilihan - 1) % len(daftar_pilihan)
                if event.key in (pygame.K_DOWN, pygame.K_s):
                    indeks_pilihan = (indeks_pilihan + 1) % len(daftar_pilihan)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if konteks_pilihan == "CHAPTER 1":
                        jalur_pilihan1(indeks_pilihan)
                    elif konteks_pilihan == "CHAPTER 2":
                        jalur_pilihan2(indeks_pilihan)
                    else:
                        jalur_pilihan3(indeks_pilihan)
            elif keadaan == "MAP":
                if event.key == pygame.K_e and mode_peta == "kentongan":
                    dx = pemain_peta.centerx - objek_peta.centerx
                    dy = pemain_peta.centery - objek_peta.centery
                    if dx * dx + dy * dy <= 78 * 78:
                        sudah_ditemukan = True
                        pesan_peta = "Kentongan ditemukan! Tekan ENTER untuk melanjutkan."
                    else:
                        pesan_peta = "Kentongan belum terlihat. Jelajahi jalan desa."
                if event.key == pygame.K_RETURN:
                    if mode_peta == "kentongan" and sudah_ditemukan:
                        atur_dialog([CABANG1[2][5]], "B1_BATTLE4")
                    elif mode_peta == "medicine" and jumlah_obat >= 3:
                        keadaan = "B2_B5_POST"
                if event.key == pygame.K_ESCAPE:
                    pesan_peta = "Misi harus diselesaikan untuk melanjutkan cerita."
            elif keadaan == "BONUS_MAZE":
                if event.key == pygame.K_ESCAPE:
                    pesan_bonus = "Selesaikan labirin untuk melanjutkan bonus chapter."
            elif keadaan == "MAP_LOSE":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    mulai_peta("medicine")
            elif keadaan == "BATTLE" and mode_battle == "signal":
                if event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                    jawaban_sinyal = jawaban_sinyal[:-1]
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if jawaban_sinyal.strip():
                        benar = int(jawaban_sinyal) == daftar_soal_sinyal[indeks_soal_sinyal][1]
                        if benar:
                            jeda_sinyal = 95
                            umpan_balik_sinyal = "BENAR! Signal stabil sementara."
                        else:
                            nilai_sinyal = max(0, nilai_sinyal - 12)
                            umpan_balik_sinyal = "SALAH! Signal melemah lebih cepat."
                        indeks_soal_sinyal += 1
                        jawaban_sinyal = ""
                        if indeks_soal_sinyal >= len(daftar_soal_sinyal):
                            keadaan = "BATTLE_WIN" if nilai_sinyal > 0 else "BATTLE_LOSE"
                elif event.unicode.isdigit() and len(jawaban_sinyal) < 5:
                    jawaban_sinyal += event.unicode
            elif keadaan == "BATTLE" and mode_battle == "pattern":
                if event.key in (pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT):
                    masukan_pola.append(event.key)
                    if masukan_pola == urutan_pola[:len(masukan_pola)]:
                        umpan_balik_pola = "Bagus! Pola benar."
                        if len(masukan_pola) >= len(urutan_pola):
                            ronde_pola += 1
                            if ronde_pola >= 4:
                                keadaan = "BATTLE_WIN"
                            else:
                                masukan_pola=[]
                                urutan_pola=[random.choice([pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT]) for _ in range(3+ronde_pola)]
                    else:
                        umpan_balik_pola = "Pola salah, coba ulangi ronde ini!"
                        masukan_pola=[]
            elif keadaan == "BATTLE_WIN":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    keadaan = setelah_battle
            elif keadaan == "BATTLE_LOSE":
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    nyawa_battle = 100
                    if mode_battle == "signal":
                        mulai_battle_sinyal(nomor_battle, setelah_battle)
                    elif mode_battle == "pattern":
                        mulai_battle_pola(setelah_battle)
                    else:
                        mulai_battle(nomor_battle, mode_battle, setelah_battle)
            elif keadaan == "DRAFT_MISSING":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    keadaan = "TITLE"
            elif keadaan == "END":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if not bonus_sudah_selesai:
                        mulai_intro_bab("BONUS CHAPTER", "HOTEL YAMATO • SURABAYA, 1945", "BONUS_DIALOG")
                    else:
                        keadaan = "TITLE"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            vpos = ubah_ke_koordinat_virtual(event.pos)
            if keadaan == "DIALOG":
                dialog_selanjutnya()
            elif keadaan == "CHAPTER_INTRO":
                if waktu_intro_bab >= 20:
                    keadaan = intro_bab_lanjutan
            elif keadaan == "CHOICE":
                for i in range(len(daftar_pilihan)):
                    if pygame.Rect(40, 122 + i * 96, 560, 76).collidepoint(vpos):
                        indeks_pilihan = i
                        if konteks_pilihan == "CHAPTER 1":
                            jalur_pilihan1(i)
                        elif konteks_pilihan == "CHAPTER 2":
                            jalur_pilihan2(i)
                        else:
                            jalur_pilihan3(i)
                        break

    if keadaan == "BONUS_MAZE":
        perbarui_bonus_labirin()

    if keadaan == "MAP":
        keys = pygame.key.get_pressed()
        dx = (1 if keys[pygame.K_d] or keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_a] or keys[pygame.K_LEFT] else 0)
        dy = (1 if keys[pygame.K_s] or keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_w] or keys[pygame.K_UP] else 0)
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        kecepatan_gerak = 2.85
        if dx or dy:
            animasi_peta += 1
            if dx > 0:
                arah_peta = 1
            elif dx < 0:
                arah_peta = 3
            elif dy > 0:
                arah_peta = 0
            elif dy < 0:
                arah_peta = 2
            uji = pemain_peta.copy()
            uji.x += int(round(dx * kecepatan_gerak))
            if kaki_pemain_di_jalan(uji):
                pemain_peta.x = uji.x
            uji = pemain_peta.copy()
            uji.y += int(round(dy * kecepatan_gerak))
            if kaki_pemain_di_jalan(uji):
                pemain_peta.y = uji.y
        else:
            animasi_peta = 0
        if mode_peta == "medicine":
            for item in barang_obat[:]:
                if pemain_peta.colliderect(item.inflate(18, 18)):
                    barang_obat.remove(item)
                    jumlah_obat += 1
                    pesan_peta = f"Paket obat ditemukan {jumlah_obat}/3."
            # Lima perwira Belanda berjalan berpatroli ke titik jalan acak, bukan mengejar pemain.
            kena_perwira = False
            for perwira in patroli_perwira:
                perwira["waktu"] -= 1
                kotak = perwira["kotak"]
                target_x, target_y = perwira["target"]
                dx_musuh = target_x - perwira["posisi_x"]
                dy_musuh = target_y - perwira["posisi_y"]
                jarak = math.hypot(dx_musuh, dy_musuh)

                if jarak < 12 or perwira["waktu"] <= 0:
                    perwira["target"] = titik_jalan_acak()
                    perwira["waktu"] = random.randint(90, 220)
                    target_x, target_y = perwira["target"]
                    dx_musuh = target_x - perwira["posisi_x"]
                    dy_musuh = target_y - perwira["posisi_y"]
                    jarak = math.hypot(dx_musuh, dy_musuh)

                if jarak > 0.1:
                    vx = (dx_musuh / jarak) * perwira["kecepatan"]
                    vy = (dy_musuh / jarak) * perwira["kecepatan"]
                    uji_x = kotak.copy()
                    uji_x.centerx = int(round(perwira["posisi_x"] + vx))
                    if kaki_pemain_di_jalan(uji_x):
                        perwira["posisi_x"] += vx
                        kotak.centerx = uji_x.centerx
                    uji_y = kotak.copy()
                    uji_y.centery = int(round(perwira["posisi_y"] + vy))
                    if kaki_pemain_di_jalan(uji_y):
                        perwira["posisi_y"] += vy
                        kotak.centery = uji_y.centery
                    if abs(vx) > abs(vy):
                        perwira["arah"] = 1 if vx > 0 else 3
                    else:
                        perwira["arah"] = 0 if vy > 0 else 2

                if kotak.colliderect(pemain_peta):
                    kena_perwira = True
                    break

            if kena_perwira:
                pesan_peta = "Tertangkap perwira! Misi diulang dari awal."
                kilatan_reset_peta = 90
                pemain_peta.center = posisi_awal_peta
                jumlah_obat = 0
                barang_obat = [
                    pygame.Rect(375, 697, 18, 18),
                    pygame.Rect(787, 689, 18, 18),
                    pygame.Rect(1305, 743, 18, 18),
                ]
                patroli_perwira = buat_patrol_perwira(5)
                waktu_jalan_musuh = 0
                jeda_kena_serang = 0
                animasi_peta = 0
            elif kilatan_reset_peta > 0:
                kilatan_reset_peta -= 1
                if kilatan_reset_peta == 1:
                    pesan_peta = "Cari 3 paket obat. Lima perwira berpatroli—hindari sentuhan!"
            if jumlah_obat >= 3 and keadaan == "MAP":
                pesan_peta = "Semua obat ditemukan! Tekan ENTER untuk kembali."

    # state update
    if keadaan == "BATTLE":
        if mode_battle == "signal":
            waktu_battle += 1
            if jeda_sinyal > 0:
                jeda_sinyal -= 1
            else:
                nilai_sinyal = max(0.0, nilai_sinyal - (0.045 if umpan_balik_sinyal.startswith("SALAH") else 0.025))
            if nilai_sinyal <= 0:
                keadaan = "BATTLE_LOSE"
        elif mode_battle == "pattern":
            waktu_battle += 1
        else:
            keys = pygame.key.get_pressed()
            bdx = (1 if keys[pygame.K_d] or keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_a] or keys[pygame.K_LEFT] else 0)
            bdy = (1 if keys[pygame.K_s] or keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_w] or keys[pygame.K_UP] else 0)
            if bdx and bdy:
                bdx *= 0.7071
                bdy *= 0.7071
            kecepatan_battle = 4.2
            pemain.x += int(round(bdx * kecepatan_battle))
            pemain.y += int(round(bdy * kecepatan_battle))
            pemain.clamp_ip(pygame.Rect(95, 105, 450, 290))
            waktu_battle += 1
            if waktu_battle % 32 == 0:
                jumlah = 2 if mode_battle == "dodge" else 1
                for _ in range(jumlah):
                    rintangan.append(pygame.Rect(random.randint(105, 530), 95, 7, 17))
            if mode_battle in ("medicine", "rescue") and waktu_battle % 95 == 0 and jumlah_tujuan < 3:
                barang_tujuan.append(pygame.Rect(random.randint(115, 515), random.randint(125, 365), 16, 16))
            if mode_battle == "medicine":
                if pengejar.x < pemain.x:
                    pengejar.x += 2
                elif pengejar.x > pemain.x:
                    pengejar.x -= 2
                if pengejar.y < pemain.y:
                    pengejar.y += 1
                elif pengejar.y > pemain.y:
                    pengejar.y -= 1
                if pengejar.colliderect(pemain):
                    nyawa_battle = max(0, nyawa_battle - 1)
                    pengejar.center = (random.randint(110, 530), random.randint(110, 180))
            for item in barang_tujuan[:]:
                if item.colliderect(pemain):
                    barang_tujuan.remove(item)
                    jumlah_tujuan += 1
            for h in rintangan[:]:
                h.y += 5
                if h.colliderect(pemain):
                    rintangan.remove(h)
                    nyawa_battle = max(0, nyawa_battle - 8)
                elif h.y > 405:
                    rintangan.remove(h)
            if mode_battle in ("medicine", "rescue") and jumlah_tujuan >= 3:
                keadaan = "BATTLE_WIN"
            elif nyawa_battle <= 0:
                keadaan = "BATTLE_LOSE"
            elif waktu_battle >= BATAS_FRAME_BATTLE:
                keadaan = "BATTLE_WIN" if mode_battle == "dodge" else "BATTLE_LOSE"

    if keadaan == "BATTLE_WIN":
        kanvas.fill(HITAM)
        panel(pygame.Rect(50, 120, 540, 220), HITAM, PUTIH, 3)
        kanvas.blit(buat_teks("BATTLE SELESAI", BESAR, EMAS), (80, 155))
        kanvas.blit(buat_teks("Tantangan berhasil dilewati.", HURUF), (80, 205))
        kanvas.blit(buat_teks("ENTER untuk lanjut.", KECIL), (80, 270))
    elif keadaan == "BATTLE_LOSE":
        kanvas.fill(HITAM)
        panel(pygame.Rect(50, 120, 540, 220), HITAM, PUTIH, 3)
        kanvas.blit(buat_teks("TANTANGAN GAGAL", BESAR, MERAH), (80, 155))
        kanvas.blit(buat_teks("ENTER untuk mencoba lagi.", HURUF), (80, 205))
        kanvas.blit(buat_teks("ESC tidak digunakan — restart dengan ENTER.", KECIL), (80, 270))
    elif keadaan == "MAP_LOSE":
        kanvas.fill(HITAM)
        panel(pygame.Rect(55, 115, 530, 235), HITAM, PUTIH, 3)
        kanvas.blit(buat_teks("MISI TERHAMBAT", BESAR, EMAS), (90, 155))
        gambar_teks_terbungkus("Sari perlu mencoba jalur pencarian obat sekali lagi.", 90, 210, 460, HURUF, PUTIH)
        kanvas.blit(buat_teks("ENTER / SPACE — COBA LAGI", KECIL), (90, 290))
    elif keadaan == "CHAPTER_INTRO":
        waktu_intro_bab += 1
        gambar_intro_bab()
        if waktu_intro_bab >= DURASI_INTRO_BAB:
            keadaan = intro_bab_lanjutan
    elif keadaan == "TITLE":
        gambar_judul()
    elif keadaan == "DIALOG":
        gambar_keadaan_dialog()
    elif keadaan == "CHOICE":
        tampilan_pilihan()
    elif keadaan == "MAP":
        gambar_peta()
    elif keadaan == "BONUS_MAZE":
        gambar_bonus_labirin()
    elif keadaan == "BATTLE":
        gambar_battle()
    elif keadaan == "DRAFT_MISSING":
        kanvas.fill(HITAM)
        panel(pygame.Rect(35, 85, 570, 310), HITAM, PUTIH, 3)
        gambar_teks_terbungkus("BAGIAN CERITA BELUM TERSEDIA.", 60, 115, 520, BESAR, EMAS)
        gambar_teks_terbungkus("State ini hanya menjadi fallback jika alur cerita belum terhubung. Chapter 2 dan Chapter 3 kini sudah dilanjutkan dari draft terbaru.", 60, 190, 520, HURUF)
        gambar_teks_terbungkus("ENTER untuk kembali ke title.", 60, 340, 520, KECIL, PUTIH)
    elif keadaan == "END":
        kanvas.fill(HITAM)
        gambar_teks_terbungkus("TERIMA KASIH TELAH BERMAIN WIRA NUSA", 90, 170, 460, BESAR, EMAS)
        if not bonus_sudah_selesai:
            gambar_teks_terbungkus("ENTER — MAINKAN BONUS CHAPTER HOTEL YAMATO", 90, 260, 460, KECIL, PUTIH)
        else:
            gambar_teks_terbungkus("ENTER — KEMBALI KE JUDUL", 90, 260, 460, KECIL, PUTIH)

    layar.fill(HITAM)
    vx, vy, vw, vh = ambil_area_tampilan()
    kanvas_skala = pygame.transform.scale(kanvas, (vw, vh)) if (vw, vh) != (W, H) else kanvas
    layar.blit(kanvas_skala, (vx, vy))
    pygame.display.flip()

    if keadaan == "BONUS_DIALOG":
        atur_dialog(BONUS_DIALOG_PEMBUKA, "BONUS_MAZE_START")
    elif keadaan == "BONUS_MAZE_START":
        mulai_bonus_labirin()
    elif keadaan == "BONUS_PLOEGMAN":
        atur_dialog(BONUS_DIALOG_PLOEGMAN, "BONUS_BATTLE11")
    elif keadaan == "BONUS_BATTLE11":
        bonus_battle_aktif = True
        nyawa_battle = 100
        mulai_battle(11, "dodge", "BONUS_BATTLE_POST")
    elif keadaan == "BONUS_BATTLE_POST":
        bonus_battle_aktif = False
        atur_dialog(BONUS_DIALOG_SELESAI, "BONUS_DONE")
    elif keadaan == "BONUS_DONE":
        bonus_sudah_selesai = True
        bonus_battle_aktif = False
        keadaan = "END"
    elif keadaan == "CH1_START":
        mulai_intro_bab("CHAPTER 1", "BARA DI JEMBATAN MERAH", "CH1_DIALOG")
    elif keadaan == "CH1_DIALOG":
        atur_dialog(BAB1, "B1_PRE")
    elif keadaan == "B1_PRE":
        atur_dialog(CABANG1_AWAL, "B1_START")
    elif keadaan == "B1_START":
        nyawa_battle = 100
        mulai_battle(1, "dodge", "B1_POST")
    elif keadaan == "B1_POST":
        atur_dialog(CABANG1_AKHIR, "CHOICE1")
    elif keadaan == "CHOICE1":
        mulai_pilihan(1)
    elif keadaan == "B1_BATTLE2":
        nyawa_battle = 100
        mulai_battle(2, "dodge", "B1_B2_POST")
    elif keadaan == "B1_BATTLE3":
        nyawa_battle = 100
        mulai_battle(3, "dodge", "B1_B3_POST")
    elif keadaan == "B1_BATTLE4":
        nyawa_battle = 100
        mulai_battle(4, "dodge", "B1_B4_POST")
    elif keadaan == "B1_B2_POST":
        tampilkan_cabang1_setelah_battle(0)
    elif keadaan == "B1_B3_POST":
        tampilkan_cabang1_setelah_battle(1)
    elif keadaan == "B1_B4_POST":
        tampilkan_cabang1_setelah_battle(2)
    elif keadaan == "B1_MAP":
        mulai_peta()
    elif keadaan == "B1_MAP_BATTLE":
        nyawa_battle = 100
        mulai_battle(4, "dodge", "B1_B4_POST")
    elif keadaan == "B1_DONE":
        mulai_intro_bab("CHAPTER 2", "PENJAGA HARAPAN DI TENGAH API", "CH2_DIALOG")
    elif keadaan == "CH2_DIALOG":
        atur_dialog(BAB2, "CHOICE2")
    elif keadaan == "CHOICE2":
        mulai_pilihan(2)
    elif keadaan == "B2_MAP5":
        mulai_peta("medicine")
    elif keadaan == "B2_BATTLE5":
        nyawa_battle = 100
        mulai_battle(5, "medicine", "B2_B5_POST")
    elif keadaan == "B2_BATTLE6":
        nyawa_battle = 100
        mulai_battle(6, "rescue", "B2_B6_POST")
    elif keadaan == "B2_B5_POST":
        tampilkan_cabang2_setelah_battle(0)
    elif keadaan == "B2_B6_POST":
        tampilkan_cabang2_setelah_battle(1)
    elif keadaan == "CH2_DONE":
        mulai_intro_bab("CHAPTER 3", "SUARA YANG MENYATUKAN", "CH3_DIALOG")
    elif keadaan == "CH3_DIALOG":
        atur_dialog(BAB3, "CHOICE3")
    elif keadaan == "CHOICE3":
        mulai_pilihan(3)
    elif keadaan == "B2_BATTLE7":
        mulai_battle_pola("B2_B7_POST")
    elif keadaan == "B2_B7_POST":
        atur_dialog(CABANG2[2][4:], "CH2_DONE")
    elif keadaan == "C3_BATTLE8":
        mulai_battle_sinyal(8, "C3_B8_POST")
    elif keadaan == "C3_BATTLE9":
        mulai_battle_sinyal(9, "C3_B9_POST")
    elif keadaan == "C3_BATTLE10":
        mulai_battle_sinyal(10, "C3_B10_POST")
    elif keadaan == "C3_B8_POST":
        atur_dialog(CABANG3[0][4:], "C3_FINISH")
    elif keadaan == "C3_B9_POST":
        atur_dialog(CABANG3[1][4:], "C3_FINISH")
    elif keadaan == "C3_B10_POST":
        atur_dialog(CABANG3[2][5:], "C3_FINISH")
    elif keadaan == "C3_FINISH":
        nilai_tertinggi = max(daftar_nilai.values())
        imbang = [name for name, nilai in daftar_nilai.items() if nilai == nilai_tertinggi]
        if "Gema" in imbang:
            ending = "Gema"
        elif len(imbang) == 1:
            ending = imbang[0]
        else:
            ending = pilihan3_terakhir if pilihan3_terakhir in imbang else "Harapan"
        atur_dialog(DIALOG_AKHIR[ending], "END")
    elif keadaan == "END":
        pass
#tes
pygame.quit()
sys.exit()