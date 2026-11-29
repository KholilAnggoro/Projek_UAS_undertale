import pygame, os, sys, random, math

pygame.init()
W, H = 640, 480
is_fullscreen = False
screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
canvas = pygame.Surface((W, H))
pygame.display.set_caption("WIRA NUSA — 10 NOVEMBER")
clock = pygame.time.Clock()
BASE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(BASE, "assets")

BLACK = (0, 0, 0)
WHITE = (245, 245, 245)
RED = (230, 55, 65)
GOLD = (255, 210, 80)
GREEN = (70, 180, 95)
CYAN = (100, 220, 230)
GRAY = (145, 145, 145)
AMBER = (255, 185, 75)


def find_pixel_font_file():
    candidates = [
        "PressStart2P-Regular.ttf",
        "PressStart2P.ttf",
        "PixelFont.ttf",
        "pixel.ttf",
    ]
    for folder in (AS, BASE):
        if not os.path.isdir(folder):
            continue
        for fname in candidates:
            p = os.path.join(folder, fname)
            if os.path.isfile(p):
                return p
        for fname in sorted(os.listdir(folder)):
            low = fname.lower()
            if low.endswith(".ttf") and ("pixel" in low or "start2p" in low or "8bit" in low or "arcade" in low):
                return os.path.join(folder, fname)
    return None


PIXEL_FONT_PATH = find_pixel_font_file()


def make_pixel_font(size, bold=True):
    if PIXEL_FONT_PATH:
        try:
            scaled_size = max(8, int(round(size * 0.78)))
            return pygame.font.Font(PIXEL_FONT_PATH, scaled_size)
        except Exception:
            pass
    for fam in ("Courier New", "Lucida Console", "DejaVu Sans Mono", "monospace"):
        f = pygame.font.SysFont(fam, size, bold=bold)
        if f:
            return f
    return pygame.font.Font(None, size)


FONT = make_pixel_font(16, bold=True)
SMALL = make_pixel_font(12, bold=True)
TITLE = make_pixel_font(30, bold=True)
BIG = make_pixel_font(21, bold=True)


def get_viewport():
    sw, sh = screen.get_size()
    scale = min(sw / W, sh / H)
    vw = max(1, int(round(W * scale)))
    vh = max(1, int(round(H * scale)))
    vx = (sw - vw) // 2
    vy = (sh - vh) // 2
    return vx, vy, vw, vh


def screen_to_virtual(pos):
    vx, vy, vw, vh = get_viewport()
    mx, my = pos
    if vw <= 0 or vh <= 0:
        return 0, 0
    x = int((mx - vx) * W / vw)
    y = int((my - vy) * H / vh)
    return max(0, min(W - 1, x)), max(0, min(H - 1, y))


def toggle_fullscreen():
    global screen, is_fullscreen
    is_fullscreen = not is_fullscreen
    if is_fullscreen:
        # Use (0, 0) with FULLSCREEN first (most reliable across Windows/Linux/macOS in pygame 2),
        # then fallback to desktop sizes if needed.
        try:
            screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        except Exception:
            try:
                sizes = pygame.display.get_desktop_sizes()
                dw, dh = sizes[0] if sizes else (pygame.display.Info().current_w, pygame.display.Info().current_h)
                screen = pygame.display.set_mode((dw, dh), pygame.FULLSCREEN)
            except Exception:
                screen = pygame.display.set_mode((W, H), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)


def asset(name):
    """Load an asset with tolerant filename matching for Unicode apostrophes.

    Some ZIP/download environments rewrite curly apostrophes as #U2019.
    Match normalized filenames so character sprites don't silently fall back
    to colored placeholder rectangles.
    """
    p = os.path.join(AS, name)
    if not os.path.isfile(p) and os.path.isdir(AS):
        def normalize_filename(value):
            value = value.replace("#U2019", "’").replace("#u2019", "’")
            value = value.replace("'", "’")
            return value.casefold()
        wanted = normalize_filename(name)
        for candidate in os.listdir(AS):
            if normalize_filename(candidate) == wanted:
                p = os.path.join(AS, candidate)
                break
    try:
        if not os.path.isfile(p):
            return None
        return pygame.image.load(p).convert_alpha()
    except Exception:
        return None


def fit(img, size, smooth=False):
    if img is None:
        return pygame.Surface(size, pygame.SRCALPHA)
    return pygame.transform.smoothscale(img, size) if smooth else pygame.transform.scale(img, size)


def fit_contain(img, box_size):
    """Scale image proportionally so nothing is clipped/stretched inside box_size."""
    bw, bh = int(box_size[0]), int(box_size[1])
    out = pygame.Surface((bw, bh), pygame.SRCALPHA)
    if img is None:
        return out
    iw, ih = img.get_size()
    if iw <= 0 or ih <= 0:
        return out
    scale = min(bw / iw, bh / ih)
    nw = max(1, int(round(iw * scale)))
    nh = max(1, int(round(ih * scale)))
    scaled = pygame.transform.scale(img, (nw, nh))
    out.blit(scaled, ((bw - nw) // 2, (bh - nh) // 2))
    return out


def blit_center(img, x, y):
    canvas.blit(img, (int(x - img.get_width() / 2), int(y - img.get_height() / 2)))


def text(txt, font=FONT, color=WHITE):
    return font.render(str(txt), True, color)


def wrap(txt, font, maxw):
    out = []
    cur = ""
    for word in str(txt).split():
        test = (cur + " " + word).strip()
        if font.size(test)[0] <= maxw:
            cur = test
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def draw_wrapped(txt, x, y, maxw, font=FONT, color=WHITE, leading=4):
    lines = wrap(txt, font, maxw)
    for i, line in enumerate(lines):
        canvas.blit(text(line, font, color), (x, y + i * (font.get_height() + leading)))
    return len(lines)


def panel(rect, fill=BLACK, border=WHITE, width=3):
    pygame.draw.rect(canvas, fill, rect)
    pygame.draw.rect(canvas, border, rect, width)


def image_background(img, tint=None):
    if img:
        canvas.blit(fit(img, (W, H)), (0, 0))
    else:
        canvas.fill((22, 18, 16))
    if tint:
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill(tint)
        canvas.blit(overlay, (0, 0))


# Load backgrounds and source composites
map_img = asset("village_map.jpg")
map_world = asset("map_panorama.png")
intro_peace_bg = asset("intro_peace.jpg")
intro_conflict_bg = asset("intro_conflict.jpg")
frontline_bg = asset("frontline.jpg")
chapter3_bg_sunset = asset("chapter3_scene1.jpg")
chapter3_bg_radio = asset("chapter3_scene2.jpg")
chapter3_bg_hope = asset("chapter3_scene3.jpg")
chapter3_bg_battle = asset("chapter3_scene4.jpg")
kentongan_scene = asset("kentongan_scene.jpg")
kentongan_sheet = asset("Pixel Art Kentongan Village Asset Sheet.png")
budi_dialog_asset = asset("Pixel Soldier Budi Character Sheet (1).png")
sari_dialog_asset = asset("Sari’s Defiant Pixel Dialogue.png")
dutch_dialog_asset = asset("Dutch Officer’s Defiant Ultimatum.png")
japan_dialog_asset = asset("Japanese Soldier Pixel Art Sprite Sheet.png")
budi_sheet = asset("Budi’s Independence Fighter Sprite Sheet.png")
ind_fighter_sheet = asset("Indonesian Freedom Fighter Sprite Sheet.png")
dutch_sheet = asset("Dutch Officer Pixel Sprite Sheet.png")
dutch_sheet2 = asset("Dutch Colonial Officer Sprite Sheet (1).png")
japan_sheet = asset("Japanese Soldier Pixel Art Sprite Sheet.png")
budi_sheet2 = asset("Pixel Soldier Budi Character Sheet (1).png")
yanto_custom_asset = asset("yanto_sprite.png") or asset("yanto.png")


def trim_transparent(surf, pad=2):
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


def crop_sprite(sheet, col, row, cols=4, rows=4, pad=2):
    """Crop a directional frame and trim only transparent padding."""
    if sheet is None:
        return None
    sw, sh = sheet.get_width(), sheet.get_height()
    x0 = round(col * sw / cols)
    x1 = round((col + 1) * sw / cols)
    y0 = round(row * sh / rows)
    y1 = round((row + 1) * sh / rows)
    cell = sheet.subsurface((x0, y0, max(1, x1 - x0), max(1, y1 - y0))).copy().convert_alpha()
    return trim_transparent(cell, pad=pad)


def extract_yanto_portrait():
    """Extract Yanto's full portrait cleanly without cutting off head/shoulders."""
    if yanto_custom_asset is not None:
        trimmed = trim_transparent(yanto_custom_asset, pad=2)
        # If the user supplied a multi-cell sprite sheet as yanto_sprite.png, take the first cell cleanly
        if trimmed.get_width() > trimmed.get_height() * 1.6:
            return crop_sprite(trimmed, 0, 0, 4, 4, pad=2)
        return trimmed
    # Pixel Soldier Budi Character Sheet (1).png is a 2x2 or 4x4 sheet depending on resolution;
    # detect grid dimensions from aspect/opaque regions so Yanto is never half-cropped.
    if budi_sheet2 is not None:
        sw, sh = budi_sheet2.get_size()
        # Check if center vertical/horizontal lines are empty (2x2 layout) vs 4x4 layout
        mid_x_empty = all(budi_sheet2.get_at((sw // 2, y)).a == 0 for y in range(0, sh, max(1, sh // 40)))
        mid_y_empty = all(budi_sheet2.get_at((x, sh // 2)).a == 0 for x in range(0, sw, max(1, sw // 40)))
        q1_x_empty = all(budi_sheet2.get_at((sw // 4, y)).a == 0 for y in range(0, sh, max(1, sh // 40)))
        if mid_x_empty and mid_y_empty and not q1_x_empty:
            return crop_sprite(budi_sheet2, 0, 0, 2, 2, pad=3)
        return crop_sprite(budi_sheet2, 0, 0, 4, 4, pad=3)
    return None


budi_frames = [crop_sprite(budi_sheet, c, r, 4, 4) for r in range(4) for c in range(4)]
sari_frames = [crop_sprite(ind_fighter_sheet, c, r, 4, 4) for r in range(4) for c in range(4)]
dutch_frames = [crop_sprite(dutch_sheet, c, r, 4, 4) for r in range(4) for c in range(4)]
japan_frames = [crop_sprite(japan_sheet, c, r, 4, 4) for r in range(4) for c in range(4)]


def sprite_from(frames, index, size=(74, 98)):
    fr = frames[index % len(frames)] if frames else None
    if fr is None:
        fallback = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(fallback, (120, 70, 35), fallback.get_rect())
        return fallback
    target_w, target_h = int(size[0]), int(size[1])
    fw, fh = fr.get_size()
    scale = min(target_h / max(1, fh), target_w / max(1, fw))
    out_w = max(1, int(round(fw * scale)))
    out_h = max(1, int(round(fh * scale)))
    return pygame.transform.scale(fr, (out_w, out_h))


budi_portrait = sprite_from(budi_frames, 0, (118, 118))
sari_portrait = sprite_from(sari_frames, 0, (118, 118))
dutch_portrait = sprite_from(dutch_frames, 0, (118, 118))
japan_portrait = sprite_from(japan_frames, 0, (118, 118))
yanto_portrait = None


def build_bullet_sprite(w=10, h=22):
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(surf, (255, 225, 110), (w // 2 - 1, 0, 2, 3))
    pygame.draw.rect(surf, (235, 195, 70), (w // 2 - 2, 3, 4, 3))
    pygame.draw.rect(surf, (215, 220, 228), (w // 2 - 2, 6, 4, 8))
    pygame.draw.rect(surf, (250, 250, 255), (w // 2 - 1, 6, 2, 8))
    pygame.draw.rect(surf, (195, 145, 45), (w // 2 - 3, 14, 6, 7))
    pygame.draw.rect(surf, (240, 195, 80), (w // 2 - 2, 14, 2, 7))
    pygame.draw.rect(surf, (140, 100, 25), (w // 2 - 3, 21, 6, 1))
    return surf


BULLET_SPRITE = pygame.transform.rotate(build_bullet_sprite(10, 22), 180)


def format_speaker_message(speaker, message):
    msg = str(message)
    if speaker and speaker.strip().lower() != "narator":
        if not (msg.startswith('"') and msg.endswith('"')):
            return f'"{msg}"'
    return msg


def fit_cover(img, size):
    if img is None:
        return pygame.Surface(size)
    iw, ih = img.get_size()
    scale = max(size[0] / iw, size[1] / ih)
    nw, nh = max(size[0], int(round(iw * scale))), max(size[1], int(round(ih * scale)))
    scaled = pygame.transform.scale(img, (nw, nh))
    x = max(0, (nw - size[0]) // 2)
    y = max(0, (nh - size[1]) // 2)
    return scaled.subsurface((x, y, size[0], size[1])).copy()


def draw_dialogue(speaker, message, portrait=None, prompt=True):
    global dialog_page, dialog_char_idx
    box = pygame.Rect(18, 292, 604, 170)
    panel(box, BLACK, WHITE, 3)
    namew = max(92, FONT.size(speaker)[0] + 24)
    plaque = pygame.Rect(38, 278, namew, 28)
    panel(plaque, BLACK, WHITE, 2)
    canvas.blit(text(speaker, SMALL), (plaque.x + 10, plaque.y + 6))
    if portrait:
        portrait_img = fit_contain(portrait, (112, 112))
        canvas.blit(portrait_img, (30, 326))
        tx = 158
        maxw = 444
    else:
        tx = 42
        maxw = 560
    page_text, page, pages = current_dialog_page_slice()
    shown_chars = min(len(page_text), dialog_char_idx)
    visible = wrap(page_text[:shown_chars], FONT, maxw) if shown_chars > 0 else []
    for i, line in enumerate(visible[:4]):
        canvas.blit(text(line, FONT), (tx, 326 + i * 27))
    if pages > 1:
        canvas.blit(text(f"{page + 1}/{pages}", SMALL, GRAY), (555, 305))
    is_finished = dialog_char_idx >= len(page_text)
    if prompt and is_finished:
        pygame.draw.polygon(canvas, WHITE, [(592, 443), (602, 443), (597, 450)])


def draw_header(title, subtitle=""):
    canvas.blit(text(title, TITLE), (20, 12))
    if subtitle:
        canvas.blit(text(subtitle, SMALL), (22, 50))


def draw_title():
    canvas.fill(BLACK)
    pygame.draw.rect(canvas, (160, 20, 25), (68, 56, 28, 15))
    pygame.draw.rect(canvas, WHITE, (68, 71, 28, 15))
    pygame.draw.rect(canvas, (160, 20, 25), (544, 56, 28, 15))
    pygame.draw.rect(canvas, WHITE, (544, 71, 28, 15))

    t_title = text("WIRA NUSA", TITLE, GOLD)
    canvas.blit(t_title, (W // 2 - t_title.get_width() // 2, 54))

    t_sub = text("10 NOVEMBER 1945", BIG, WHITE)
    canvas.blit(t_sub, (W // 2 - t_sub.get_width() // 2, 106))

    panel(pygame.Rect(92, 168, 456, 130), BLACK, WHITE, 3)
    draw_wrapped("Sebuah kisah perjuangan rakyat Surabaya.", 114, 188, 412, FONT, WHITE, leading=6)
    draw_wrapped("ENTER / SPACE — MULAI", 114, 248, 412, SMALL, GOLD, leading=4)

    footer = text("PIXEL STORY RPG • UAS", SMALL, GRAY)
    canvas.blit(footer, (W // 2 - footer.get_width() // 2, 365))


# Story scenes, preserving the wording and order from the uploaded draft.
INTRO = [
    ("Narator", "Setelah Proklamasi Kemerdekaan Indonesia pada 17 Agustus 1945, rakyat di berbagai daerah menyambutnya dengan sukacita.", None, intro_peace_bg),
    ("Narator", "Namun, situasi politik dan keamanan belum stabil. Jepang yang telah kalah dalam Perang Dunia II masih berada di Indonesia sambil menunggu kedatangan Sekutu untuk melucuti senjata mereka.", None, intro_conflict_bg),
    ("Narator", "Dalam perjanjian internasional, Sekutu mendapat tugas untuk mengurus wilayah bekas jajahan Jepang, termasuk Indonesia, dengan mengirim AFNEI yang dipimpin Letnan Jenderal Sir Philip Christison.", None, intro_conflict_bg),
    ("Narator", "Kedatangan pasukan Sekutu ke Indonesia sebenarnya bertujuan melucuti senjata tentara Jepang dan membebaskan tawanan perang.", None, frontline_bg),
    ("Narator", "Namun, di balik misi tersebut, terselip ambisi Belanda yang tergabung dalam NICA untuk kembali menjajah Indonesia.", None, frontline_bg),
    ("Narator", "Hal inilah yang kemudian memicu ketegangan di berbagai daerah, terutama di Surabaya, yang dikenal sebagai kota dengan semangat perlawanan tinggi.", None, frontline_bg),
]
CH1 = [
    ("Budi", "Teman-teman, kalian sudah lihat beritanya belum? Sekutu datang ke Indonesia hari ini.", budi_portrait),
    ("Budi", "Mereka bilangnya ingin membebaskan tawanan perang, tapi…", budi_portrait),
    ("Budi", "Aku rasa niat mereka tidak hanya itu saja.", budi_portrait),
    ("Yanto", "Kamu benar, Budi.", None),
    ("Yanto", "Lebih baik kita mempersiapkan diri.", None),
    ("Budi", "Baik, Yanto.", budi_portrait),
    ("Narator", "Budi dan Yanto mempersiapkan perlengkapan mereka sebelum menuju barisan depan.", None),
    ("Narator", "Mereka membawa bambu runcing beserta senjata yang mereka buat sendiri.", None),
    ("Narator", "Membawa semangat membara dan harapan untuk menjaga kemerdekaan Indonesia.", None),
    ("Narator", "Sesuai dengan dugaan mereka, Belanda sebenarnya memiliki niat jahat untuk menguasai Indonesia.", None),
    ("Narator", "Setelah Brigadir Jenderal Mallaby tewas di sekitar Jembatan Merah Surabaya.", None),
    ("Narator", "Sekutu mengancam untuk melancarkan serangan besar-besaran.", None),
    ("Budi", "Kami tidak takut!", budi_portrait),
    ("Perwira Belanda", "Kalau begitu kalian rasakan akibatnya!", dutch_portrait),
]
B1_PRE = [
    ("Perwira Belanda", "Berani-beraninya kalian tidak mematuhi kami!", dutch_portrait),
    ("Perwira Belanda", "Inilah balasannya!", dutch_portrait),
]
B1_POST = [
    ("Budi", "Kami tidak akan mundur!", budi_portrait),
    ("Yanto", "Budi! Ada kawan kita yang terjebak di rumah warga!", None),
    ("Yanto", "Apa yang akan kita lakukan sekarang?", None),
]
CHOICE1 = ["Tetap di Garis Depan (+Nyali)", "Membuka Jalur Evakuasi (+Harapan)", "Membuat Taktik Menyerang (+Gema)"]
BRANCH1 = [
    [
        ("Perwira Belanda", "Kamu masih mau bertahan?", dutch_portrait),
        ("Perwira Belanda", "Hahaha! Coba saja kalau bisa!", dutch_portrait),
        ("Budi", "Akhirnya kita bisa mengalahkan Belanda!", budi_portrait),
        ("Yanto", "Jangan senang dulu, Budi! Masih ada lawan yang harus kita hadapi lagi!", None),
        ("Budi", "Kamu benar, Yanto!", budi_portrait),
        ("Budi", "Ayo kita jaga tanah air tercinta ini!", budi_portrait),
        ("Narator", "Budi beserta temannya pun berjuang untuk melawan Belanda. Bertumpah darah pun tak bisa terelakkan. Bersama, mereka bertarung dan saling menjaga satu sama lain.", None),
    ],
    [
        ("Budi", "Lebih baik kita utamakan teman kita yang masih terjebak, Yanto!", budi_portrait),
        ("Yanto", "Kamu benar!", None),
        ("Perwira Belanda", "Apakah kalian pikir bisa lari dariku?!", dutch_portrait),
        ("Perwira Belanda", "Jangan berani untuk kabur!", dutch_portrait),
        ("Budi", "Teman-teman! Segera pergi lewat sini!", budi_portrait),
        ("Budi", "Saling jaga satu lain!", budi_portrait),
        ("Narator", "Budi dan lainnya pun membuka jalur evakuasi, membantu teman-temannya yang terjebak. Dengan tindakan ini, banyak warga sipil yang terselamatkan.", None),
    ],
    [
        ("Budi", "Kawan-kawanku! Dengarkan aku!", budi_portrait),
        ("Budi", "Aku punya rencana bagus. Tapi aku butuh bantuan dari kalian semua!", budi_portrait),
        ("Yanto", "Apa itu Budi?", None),
        ("Budi", "Kita buat isyarat kentongan ke kawan kita di daerah sebelah, agar kita bisa menyerang secara serentak!", budi_portrait),
        ("Yanto", "Oke!", None),
        ("Perwira Belanda", "Hahaha! Apa kalian pikir bisa melawan kami?!", dutch_portrait),
        ("Budi", "Kawan-kawan! Ini saatnya!", budi_portrait),
        ("Yanto", "Kita menang Budi!", None),
        ("Budi", "Belum saatnya Yanto! Belanda masih belum mundur! Ayo kita bantu kawan lainnya!", budi_portrait),
        ("Narator", "Dengan persatuan rakyat Indonesia, Budi dan kawan-kawan berhasil menyerang balik Belanda. Tetapi ini masih belum berakhir. Masih ada tantangan yang menunggu mereka di masa depan.", None),
    ],
]
BRANCH1[2] = [
    (speaker, message, portrait, map_img) if i < 5 else (speaker, message, portrait)
    for i, (speaker, message, portrait) in enumerate(BRANCH1[2])
]
CH2 = [
    ("Narator", "Ketika pertarungan masih memanas dan pertumpah darah terjadi di mana-mana, ada tenaga medis yang ikut berjuang membantu rakyat Indonesia.", None),
    ("Putri", "Sari! Pasokan obat sudah menipis! Tapi masih banyak pejuang yang terluka.", None),
    ("Putri", "Selain itu, rakyat yang terluka mulai kehilangan semangatnya.", None),
    ("Putri", "Apa yang akan kita lakukan sekarang?", None),
    ("Sari", "Tenanglah Sari! Aku pikirkan dulu langkah kita selanjutnya.", sari_portrait),
]
CHOICE2 = ["Menembus Jalur Berbahaya Demi Obat (+Nyali)", "Merawat Semua yang Luka Tanpa Membeda-bedakan (+Harapan)", "Menguatkan Semangat Pengungsi (+Gema)"]
BRANCH2 = [
    [
        ("Sari", "Aku akan mencari obat Putri.", sari_portrait),
        ("Putri", "Apa maksudmu? Di luar sana sangatlah berbahaya!", None),
        ("Sari", "Tidak apa-apa! Aku pasti akan membawakan kalian semua obat.", sari_portrait),
        ("Narator", "Perjalanan Sari dalam mencari obat sangatlah berbahaya. Banyak sekali rintangan yang menghalanginya.", None),
        ("Perwira Belanda", "Hey kamu! Mau ke mana?", dutch_portrait),
        ("Sari", "Jangan halangi aku!", sari_portrait),
        ("Narator", "Sari berhasil membawa obat dan kembali dengan selamat. Kini mereka tidak khawatir kekurangan obat dan menolong banyak pejuang Indonesia.", None),
        ("Putri", "Terima kasih Sari! Berkatmu, banyak nyawa yang terselamatkan.", None),
        ("Sari", "Sama-sama, Putri. Aku senang hati bisa membantu Indonesia untuk ikut berjuang.", sari_portrait),
    ],
    [
        ("Sari", "Kita rawat semua orang yang terluka, Putri.", sari_portrait),
        ("Putri", "Baiklah Sari.", None),
        ("Putri", "Sari! Ada orang yang terluka di luar sana! Bagaimana ini?", None),
        ("Sari", "Aku akan selamatkan mereka, Putri.", sari_portrait),
        ("Narator", "Sari segera pergi ke tempat korban terluka. Walaupun begitu, banyak sekali rintangan yang menghadangnya.", None),
        ("Perwira Belanda", "Hey kamu! Mau ke mana?", dutch_portrait),
        ("Sari", "Jangan halangi aku!", sari_portrait),
        ("Narator", "Sari pun membawa korban yang terluka ke tempat aman. Dengan begitu, Sari bisa menyelamatkan banyak nyawa rakyat Indonesia.", None),
        ("Korban terluka", "Terima kasih telah menyelamatkan nyawa saya.", None),
        ("Sari", "Sama-sama.", sari_portrait),
    ],
    [
        ("Sari", "Kita harus mengembalikan semangat rakyat Indonesia, Putri!", sari_portrait),
        ("Sari", "Ayo kita beri dukungan kepada mereka yang berjuang dan yang terluka!", sari_portrait),
        ("Pikiran Jahat", "Kamu pikir bisa menguatkan semangat rakyat Indonesia?", None),
        ("Pikiran Jahat", "Jangan mimpi!", None),
        ("Narator", "Sari berhasil meningkatkan semangat rakyat Indonesia. Walaupun bukan pejuang di barisan depan, semangatnya untuk melindungi tanah air tetap membara. Banyak korban tergugah oleh dukungannya.", None),
    ],
]

# Chapter 3: Ratna menjaga siaran dan menyatukan suara perjuangan
CH3 = [
    ("Narator", "Sore menjelang senja di Surabaya. Langit memerah oleh cahaya matahari terbenam dan asap tipis di kejauhan, sementara tekanan di sekitar pusat kota semakin rapat.", None, chapter3_bg_sunset),
    ("Narator", "Banyak pejuang kelelahan dan korban berjatuhan. Rakyat dilanda kesedihan dan mulai kebingungan dengan nasib tanah air.", None, chapter3_bg_battle),
    ("Narator", "Di sisi lain, Ratna masih memegang catatan kabar perjuangan serta mikrofon yang menghubungkan barisan pemuda dan pos relawan.", None, chapter3_bg_radio),
    ("Hendra", "Ratna, jalur luar mulai terganggu dan sebagian kawan di sektor timur dengar kabar simpang siur. Kalau suara kita putus sekarang, banyak yang bisa kehilangan arah.", None, chapter3_bg_radio),
    ("Ratna", "Suara kita nggak boleh mati, Hendra. Selama masih ada yang mau mendengar, kebenaran dan semangat kota ini harus terus disiarkan.", None, chapter3_bg_radio),
    ("Ratna", "Satu kalimat yang tepat bisa membuat yang ragu berdiri tegak lagi dan bikin semua barisan sadar mereka nggak jalan sendirian.", None, chapter3_bg_radio),
    ("Hendra", "Lalu apa yang harus kita lakukan sekarang, Ratna?", None, chapter3_bg_radio),
]
CHOICE3 = [
    "Menyiarkan Seruan Bertahan Hingga Titik Terakhir (+Nyali)",
    "Menyerukan Perlindungan Warga & Keselamatan Bersama (+Harapan)",
    "Menyatukan Seluruh Suara Arek & Rakyat Kota (+Gema)",
]
BRANCH3 = [
    [
        ("Ratna", "Buka jalur siarannya! Kita harus tetap menyiarkan seruan agar para pejuang di garis depan tidak goyah!", None, chapter3_bg_battle),
        ("Hendra", "Baik Ratna! Tapi kamu harus hati-hati. Banyak sekali musuh yang akan mencoba memutus siaran kita!", None, chapter3_bg_battle),
        ("Ratna", "Aku tidak takut!", None, chapter3_bg_battle),
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!", dutch_portrait, chapter3_bg_battle),
        ("Narator", "Walaupun pasukan Belanda mencoba memutus siaran, Ratna dan teman-temannya tidak pantang menyerah dan tetap menyiarkannya ke seluruh rakyat Indonesia. Para pejuang yang sebelumnya pesimis kembali mendapatkan semangat.", None, chapter3_bg_battle),
    ],
    [
        ("Ratna", "Masih banyak orang yang terluka, Hendra! Kita harus sisipkan info titik aman dan jalur medis di sela siaran!", None, chapter3_bg_radio),
        ("Ratna", "Warga dan yang terluka harus tahu ke mana harus berlindung.", None, chapter3_bg_radio),
        ("Hendra", "Kamu benar, Ratna. Kita harus utamakan para korban dulu.", None, chapter3_bg_radio),
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!", dutch_portrait, chapter3_bg_battle),
        ("Narator", "Para pejuang yang terluka pun bisa dievakuasi berkat siaran Ratna dan teman-temannya. Rakyat tidak kehilangan semangat, dan Ratna terus menyuarakan kobaran semangat kepada mereka yang masih berjuang.", None, chapter3_bg_hope),
    ],
    [
        ("Ratna", "Kita harus menyatukan seluruh rakyat Indonesia, Hendra! Kalau mereka terpecah belah, Indonesia bisa kalah!", None, chapter3_bg_radio),
        ("Hendra", "Tapi itu tidak akan mudah. Belanda terus mencoba membelah kita!", None, chapter3_bg_radio),
        ("Ratna", "Kita tidak boleh menyerah, Hendra! Kita panggil semua suara pemuda di kali, relawan di pos medis, sampai warga di gang-gang! Hari ini kita satu nama: Wira Nusa!", None, chapter3_bg_radio),
        ("Hendra", "Kamu keren Ratna! Bukan cuma satu sudut kota yang bersuara, tapi seluruh nadi perjuangan!", None, chapter3_bg_radio),
        ("Perwira Belanda", "Jangan biarkan siaran ini terdengar oleh rakyat Indonesia!", dutch_portrait, chapter3_bg_battle),
        ("Narator", "Suara Ratna bergemuruh ke penghujung Nusantara, membangkitkan semangat rakyat yang berjuang dan membuat semua orang bersatu untuk mempertahankan kemerdekaan.", None, chapter3_bg_hope),
        ("Ratna", "Kita berhasil, Hendra! Semua orang mulai bersatu!", None, chapter3_bg_hope),
        ("Hendra", "Dengan begini Indonesia bisa bangkit lagi!", None, chapter3_bg_hope),
    ],
]
ENDING_DIALOGS = {
    "Gema": [
        ("Narator", "GEMA MERDEKA WIRA NUSA", None, chapter3_bg_hope),
        ("Narator", "Pertempuran 10 November tidak hanya dikenang karena dentuman senjata, melainkan karena persatuan luar biasa antara pejuang di garis depan, relawan yang merawat, dan suara yang menyatukan semua orang.", None, chapter3_bg_hope),
        ("Narator", "Kota berdiri tegak dengan martabat dan semangat bersama.", None, chapter3_bg_hope),
    ],
    "Harapan": [
        ("Narator", "FAJAR HARAPAN DI KOTA PAHLAWAN", None, chapter3_bg_hope),
        ("Narator", "Di tengah reruntuhan dan asap pertempuran, nyawa-nyawa berhasil diselamatkan, luka terobati, dan keluarga saling menguatkan.", None, chapter3_bg_hope),
        ("Narator", "Ketika senja berganti fajar, harapan tumbuh paling kuat, menjadi fondasi kehidupan baru yang damai dan saling menjaga.", None, chapter3_bg_hope),
    ],
    "Nyali": [
        ("Narator", "BARA SATRIA SEPULUH NOVEMBER", None, chapter3_bg_battle),
        ("Narator", "Dengan keberanian yang tak gentar, garis pertahanan dipertahankan hingga akhir.", None, chapter3_bg_battle),
        ("Narator", "Kisah keteguhan hati di medan berat menjadi legenda abadi tentang pantang menyerah mempertahankan tanah air dan kehormatan.", None, chapter3_bg_battle),
    ],
}

# State machine
state = "TITLE"
dialog_list = []
dialog_i = 0
dialog_page = 0
dialog_char_idx = 0
dialog_type_timer = 0
TYPEWRITER_INTERVAL = 2  # frames per character (~30 chars/sec at 60 FPS)
choice_list = []
choice_i = 0
choice_context = ""
values = {"Nyali": 0, "Harapan": 0, "Gema": 0}
battle_id = 0
battle_mode = "dodge"
battle_t = 0
BATTLE_MAX_FRAMES = 1200  # 20 seconds at 60 FPS
player = pygame.Rect(W // 2 - 10, 385, 20, 22)
hazards = []
objective_items = []
objective_count = 0
chaser = pygame.Rect(0, 0, 28, 36)
map_player = pygame.Rect(318, 286, 18, 20)
map_obj = None
kentongan_obj_img = None
if kentongan_sheet:
    try:
        kentongan_obj_img = kentongan_sheet.subsurface((390, 20, 260, 980)).copy()
        kentongan_obj_img.set_colorkey((62, 44, 41))
        kentongan_obj_img = fit(kentongan_obj_img, (24, 40))
    except Exception:
        kentongan_obj_img = None
map_active = False
map_message = ""
map_found = False
story_bg_idx = 0
after_branch = 0
dialog_next = ""
battle_after = ""
battle_hp = 100
signal_value = 100.0
signal_answer = ""
signal_question_i = 0
signal_pause = 0
signal_questions = []
signal_feedback = ""
pattern_round = 0
pattern_sequence = []
pattern_input = []
pattern_feedback = ""
choice_num = 1
chapter_intro_title = ""
chapter_intro_sub = ""
chapter_intro_next = ""
chapter_intro_t = 0
CHAPTER_INTRO_DURATION = 240  # ~4 detik pada 60 FPS


def reset_typewriter():
    global dialog_char_idx, dialog_type_timer
    dialog_char_idx = 0
    dialog_type_timer = 0


def current_dialog_full_message():
    if not dialog_list or dialog_i >= len(dialog_list):
        return ""
    item = dialog_list[dialog_i]
    speaker = item[0]
    return format_speaker_message(speaker, item[1])


def current_dialog_portrait():
    if not dialog_list or dialog_i >= len(dialog_list):
        return None
    item = dialog_list[dialog_i]
    return item[2] if len(item) > 2 else None


def current_dialog_page_slice():
    full_msg = current_dialog_full_message()
    portrait = current_dialog_portrait()
    lines = wrap(full_msg, FONT, 444 if portrait else 560)
    max_lines = 4
    pages = max(1, math.ceil(len(lines) / max_lines))
    page = dialog_page % pages
    start_line = page * max_lines
    end_line = start_line + max_lines
    page_text = " ".join(lines[start_line:end_line])
    return page_text, page, pages


def update_typewriter():
    global dialog_char_idx, dialog_type_timer
    if state != "DIALOG" or not dialog_list or dialog_i >= len(dialog_list):
        return
    page_text, _, _ = current_dialog_page_slice()
    total_chars = len(page_text)
    if dialog_char_idx < total_chars:
        dialog_type_timer += 1
        if dialog_type_timer >= TYPEWRITER_INTERVAL:
            dialog_type_timer = 0
            dialog_char_idx = min(total_chars, dialog_char_idx + 1)


def start_chapter_intro(title, subtitle, next_state):
    global state, chapter_intro_title, chapter_intro_sub, chapter_intro_next, chapter_intro_t
    chapter_intro_title = str(title)
    chapter_intro_sub = str(subtitle)
    chapter_intro_next = next_state
    chapter_intro_t = 0
    state = "CHAPTER_INTRO"


def draw_chapter_intro():
    canvas.fill(BLACK)
    t = chapter_intro_t
    total = CHAPTER_INTRO_DURATION

    # Fade in (0..35), hold, fade out (total-35..total)
    if t < 35:
        alpha = int(255 * (t / 35.0))
    elif t > total - 35:
        alpha = max(0, int(255 * ((total - t) / 35.0)))
    else:
        alpha = 255

    # Animasi ketik (typewriter) untuk judul Chapter
    chars_shown = min(len(chapter_intro_title), max(1, t // 4))
    shown_title = chapter_intro_title[:chars_shown]

    # Sedikit efek gerak naik halus di awal
    y_offset = max(0, int((1.0 - min(1.0, t / 30.0)) * 12))

    title_surf = text(shown_title, TITLE, GOLD).convert_alpha()
    title_surf.set_alpha(alpha)
    tx = W // 2 - title_surf.get_width() // 2
    ty = H // 2 - 28 + y_offset
    canvas.blit(title_surf, (tx, ty))

    # Garis pemisah emas yang melebar dari tengah ke samping
    line_progress = min(1.0, max(0.0, (t - 12) / 32.0))
    half_line = int(140 * line_progress)
    if half_line > 0:
        line_surf = pygame.Surface((half_line * 2, 3), pygame.SRCALPHA)
        line_surf.fill((GOLD[0], GOLD[1], GOLD[2], alpha))
        canvas.blit(line_surf, (W // 2 - half_line, H // 2 + 12 + y_offset))

    # Subjudul muncul memudar setelah judul selesai diketik
    if chapter_intro_sub and t >= 24:
        sub_alpha = min(alpha, int(255 * min(1.0, (t - 24) / 28.0)))
        sub_surf = text(chapter_intro_sub, SMALL, WHITE).convert_alpha()
        sub_surf.set_alpha(sub_alpha)
        sx = W // 2 - sub_surf.get_width() // 2
        sy = H // 2 + 26 + y_offset
        canvas.blit(sub_surf, (sx, sy))


def set_dialog(lines, next_state):
    global dialog_list, dialog_i, dialog_page, state, dialog_next
    dialog_list = lines
    dialog_i = 0
    dialog_page = 0
    reset_typewriter()
    dialog_next = next_state
    state = "DIALOG"


def start_battle(number, mode="dodge", after="BATTLE_WIN"):
    global state, battle_id, battle_mode, battle_t, hazards, player, battle_after, objective_items, objective_count, chaser, battle_hp
    battle_hp = 100
    battle_id = number
    battle_mode = mode
    battle_t = 0
    hazards = []
    objective_items = []
    objective_count = 0
    player.center = (W // 2, 370)
    chaser.center = (W // 2, 125)
    battle_after = after
    state = "BATTLE"


def draw_dialog_state():
    canvas.fill((22, 16, 12))
    if dialog_i < len(dialog_list):
        item = dialog_list[dialog_i]
        speaker, msg, portrait = item[:3]
        bg = item[3] if len(item) > 3 and item[3] is not None else map_img
        scene = pygame.Rect(64, 42, 512, 226)
        panel(scene, (18, 14, 12), WHITE, 3)
        if bg:
            canvas.blit(fit_cover(bg, (scene.w - 8, scene.h - 8)), (scene.x + 4, scene.y + 4))
        shade = pygame.Surface((scene.w - 8, scene.h - 8), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 28))
        canvas.blit(shade, (scene.x + 4, scene.y + 4))
        draw_dialogue(speaker, msg, portrait)


def choice_screen():
    canvas.fill(BLACK)
    draw_header("PILIHAN", choice_context)

    # Note placed ABOVE the story options, outside the option boxes
    note_box = pygame.Rect(40, 74, 560, 32)
    panel(note_box, (24, 18, 10), AMBER, 2)
    note_txt = text("setiap pilihan akan menentukan ending!", SMALL, AMBER)
    canvas.blit(note_txt, (W // 2 - note_txt.get_width() // 2, note_box.y + (note_box.h - note_txt.get_height()) // 2))

    for i, opt in enumerate(choice_list):
        r = pygame.Rect(40, 122 + i * 96, 560, 76)
        panel(r, BLACK, GOLD if i == choice_i else WHITE, 3)
        prefix = "▶ " if i == choice_i else "  "
        draw_wrapped(prefix + opt, r.x + 22, r.y + 22, r.w - 44, FONT, GOLD if i == choice_i else WHITE)
    canvas.blit(text("UP/DOWN  •  ENTER", SMALL, GRAY), (20, 444))


# Map mission: the player can only walk inside the white road mask.
walk_mask_img = asset("walkable_mask.png")
walk_mask = walk_mask_img if walk_mask_img else None
MAP_W, MAP_H = (map_world.get_size() if map_world else (2048, 1024))
map_player = pygame.Rect(0, 0, 34, 28)
map_mode = "kentongan"
map_dir = 0
map_anim = 0
map_found = False
map_message = ""
map_camera_x = 0
map_camera_y = 0
map_medicine_items = []
map_medicine_count = 0
map_hp = 100
map_chaser = pygame.Rect(0, 0, 34, 28)
map_chaser_dir = 3
map_hit_cooldown = 0
map_start_pos = (220, 565)
map_target_rect = pygame.Rect(0, 0, 36, 52)
map_reset_flash = 0
map_random_target = (0.0, 0.0)
map_enemy_walk_timer = 0
map_chaser_pos_x = 0.0
map_chaser_pos_y = 0.0
map_chaser_stuck_timer = 0
kentongan_obj_img = asset("kentongan_object.png")


def on_walkable(x, y):
    if walk_mask is None:
        return 40 <= x <= MAP_W - 40 and 515 <= y <= 585
    ix = int(round(x))
    iy = int(round(y))
    if ix < 0 or iy < 0 or ix >= walk_mask.get_width() or iy >= walk_mask.get_height():
        return False
    c = walk_mask.get_at((ix, iy))
    # Pastikan piksel terang (jalan) dan bukan area sawah/gelap
    return c[0] > 180 and c[1] > 180 and c[2] > 180


def player_foot_ok(rect):
    foot_y = rect.bottom - 2
    # Cek titik kaki kiri, tengah, dan kanan agar tidak ada bagian kaki yang menginjak sawah
    return (
        on_walkable(rect.left + 5, foot_y)
        and on_walkable(rect.centerx, foot_y)
        and on_walkable(rect.right - 5, foot_y)
    )


def random_road_point():
    for _ in range(400):
        x = random.uniform(120, MAP_W - 120)
        y = random.uniform(520, 578)
        probe = pygame.Rect(0, 0, map_chaser.w, map_chaser.h)
        probe.center = (int(round(x)), int(round(y)))
        if player_foot_ok(probe):
            return (float(probe.centerx), float(probe.centery))
    return (float(map_start_pos[0]) + 360.0, float(map_start_pos[1]))


def start_map(mode="kentongan"):
    global state, map_active, map_message, map_found, map_obj, map_player, map_mode
    global map_medicine_items, map_medicine_count, map_hp, map_chaser, map_start_pos, map_dir, map_anim, map_chaser_dir, map_hit_cooldown
    global map_reset_flash, map_random_target, map_enemy_walk_timer
    state = "MAP"
    map_active = True
    map_mode = mode
    map_found = False
    map_medicine_items = []
    map_medicine_count = 0
    map_hp = 100
    map_reset_flash = 0
    map_enemy_walk_timer = 0
    if mode == "kentongan":
        map_message = "Cari kentongan di jalan desa. Dekati objek lalu tekan E."
        map_start_pos = (220, 545)
        map_obj = pygame.Rect(1500, 545, 34, 42)
    else:
        map_message = "Cari 3 paket obat. Musuh bergerak acak—hindari sentuhan!"
        map_start_pos = (180, 545)
        map_obj = None
        global map_chaser_pos_x, map_chaser_pos_y, map_chaser_stuck_timer
        map_medicine_items = [
            pygame.Rect(520, 548, 24, 24),
            pygame.Rect(1050, 548, 24, 24),
            pygame.Rect(1740, 548, 24, 24),
        ]
        map_chaser.center = (620, 548)
        map_chaser_pos_x = float(map_chaser.centerx)
        map_chaser_pos_y = float(map_chaser.centery)
        map_chaser_dir = 1
        map_chaser_stuck_timer = 0
        map_random_target = random_road_point()
    map_player.center = map_start_pos
    map_dir = 0
    map_anim = 0
    map_hit_cooldown = 0


def draw_medicine_icon(x, y):
    pygame.draw.rect(canvas, (190, 55, 45), (x - 9, y - 7, 18, 15))
    pygame.draw.rect(canvas, (235, 210, 185), (x - 5, y - 5, 10, 11))
    pygame.draw.rect(canvas, (200, 45, 45), (x - 2, y - 4, 4, 9))
    pygame.draw.rect(canvas, (200, 45, 45), (x - 4, y - 1, 8, 3))
    pygame.draw.rect(canvas, (90, 40, 25), (x - 9, y - 7, 18, 15), 1)


def map_camera():
    view_h = H - 88
    cam_x = max(0, min(MAP_W - W, map_player.centerx - W // 2))
    cam_y = max(0, min(MAP_H - view_h, map_player.centery - view_h // 2))
    return int(cam_x), int(cam_y)


def draw_map():
    canvas.fill(BLACK)
    view = pygame.Rect(0, 44, W, H - 88)
    camx, camy = map_camera()
    if map_world:
        canvas.blit(map_world, (view.x - camx, view.y - camy))
    else:
        canvas.fill((75, 60, 40), view)
    if map_mode == "kentongan" and not map_found:
        krect = pygame.Rect(map_obj.x - camx, map_obj.y - camy + view.y, map_obj.w, map_obj.h)
        if kentongan_obj_img:
            k = fit(kentongan_obj_img, (44, 76))
            canvas.blit(k, (krect.x - 2, krect.y - 8))
        else:
            pygame.draw.rect(canvas, (145, 85, 25), krect)
        canvas.blit(text("KENTONGAN", SMALL, GOLD), (krect.x - 18, krect.y - 22))
    elif map_mode == "medicine":
        for item in map_medicine_items:
            draw_medicine_icon(item.centerx - camx, item.centery - camy + view.y)
        chaser_frame = map_chaser_dir * 4 + ((map_anim // 8) % 4)
        enemy = sprite_from(dutch_frames, chaser_frame, (68, 92))
        canvas.blit(enemy, (map_chaser.centerx - camx - enemy.get_width() // 2, map_chaser.bottom - camy + view.y - enemy.get_height()))
    frame_col = (map_anim // 7) % 4
    frame_idx = map_dir * 4 + frame_col
    player_frames = budi_frames if map_mode == "kentongan" else sari_frames
    p = sprite_from(player_frames, frame_idx, (74, 98))
    canvas.blit(p, (map_player.centerx - camx - p.get_width() // 2, map_player.bottom - camy + view.y - p.get_height()))
    panel(pygame.Rect(8, 8, 624, 34), BLACK, WHITE, 2)
    title = "MISI: TEMUKAN KENTONGAN" if map_mode == "kentongan" else "BATTLE 5: CARI OBAT"
    canvas.blit(text(title, SMALL, GOLD), (18, 18))
    if map_mode == "medicine":
        canvas.blit(text(f"OBAT {map_medicine_count}/3  •  HINDARI MUSUH", SMALL, WHITE), (345, 18))
    panel(pygame.Rect(8, 405, 624, 67), BLACK, WHITE, 2)
    canvas.blit(text(map_message, SMALL), (18, 418))
    canvas.blit(
        text(
            "WASD / ARROWS • E INTERACT" if map_mode == "kentongan" else "WASD / ARROWS • AMBIL OBAT • SENTUH MUSUH = RESET",
            SMALL,
            GRAY,
        ),
        (18, 446),
    )


def draw_battle():
    canvas.fill(BLACK)
    if battle_mode == "signal":
        subtitle = "PERTAHANKAN SIARAN RADIO • HITUNG JAWABAN"
        draw_header(f"BATTLE {battle_id}: JAGA SIARAN", subtitle)
        panel(pygame.Rect(40, 100, 560, 300), BLACK, WHITE, 3)
        canvas.blit(text(f"SOAL {min(signal_question_i+1,10)}/10", BIG, GOLD), (65, 125))
        if signal_question_i < len(signal_questions):
            q, answer = signal_questions[signal_question_i]
            canvas.blit(text(q, BIG, WHITE), (80, 185))
        canvas.blit(text("JAWABAN: " + (signal_answer or "_"), FONT, GREEN), (80, 245))
        canvas.blit(text(signal_feedback, SMALL, GOLD), (80, 285))
        canvas.blit(text("Ketik angka • ENTER untuk mengirim", SMALL, GRAY), (80, 325))
        bar = pygame.Rect(80, 365, 470, 22)
        panel(bar, (35, 35, 35), WHITE, 2)
        pygame.draw.rect(canvas, (50, 210, 120), (bar.x+2,bar.y+2,int((bar.w-4)*signal_value/100),bar.h-4))
        canvas.blit(text(f"SIGNAL {int(signal_value)}%", SMALL, GOLD), (80, 392))
        return
    if battle_mode == "pattern":
        draw_header("BATTLE 7: GELOMBANG HARAPAN", "IKUTI POLA ARAH • 4 RONDE")
        panel(pygame.Rect(70, 110, 500, 285), BLACK, WHITE, 3)
        canvas.blit(text(f"RONDE {pattern_round+1}/4", BIG, GOLD), (100, 140))
        shown = " ".join(pattern_key_label(k) for k in pattern_sequence)
        canvas.blit(text("POLA: " + shown, BIG, WHITE), (100, 210))
        canvas.blit(text("INPUT: " + " ".join(pattern_key_label(k) for k in pattern_input), FONT, GREEN), (100, 265))
        canvas.blit(text(pattern_feedback, SMALL, GOLD), (100, 315))
        canvas.blit(text("TEKAN TOMBOL PANAH SESUAI URUTAN", SMALL, GRAY), (100, 355))
        return
    draw_header(f"BATTLE {battle_id}", "HINDARI PELURU • BERTAHAN")
    arena = pygame.Rect(90, 100, 460, 300)
    panel(arena, BLACK, WHITE, 4)

    for h in hazards:
        bullet_img = fit(BULLET_SPRITE, (max(8, h.w + 3), max(16, h.h + 5)))
        blit_center(bullet_img, h.centerx, h.centery)

    for item in objective_items:
        pygame.draw.rect(canvas, GOLD if battle_mode == "medicine" else GREEN, item)
        pygame.draw.rect(canvas, WHITE, item, 1)

    if battle_mode == "medicine":
        enemy = sprite_from(dutch_frames, 4, (34, 42))
        blit_center(enemy, chaser.centerx, chaser.centery)

    char_frames = sari_frames if battle_mode == "medicine" else budi_frames
    char_sprite = sprite_from(char_frames, 0, (26, 30))
    blit_center(char_sprite, player.centerx, player.centery)

    canvas.blit(text("HP", SMALL), (100, 415))
    hpbar = pygame.Rect(130, 414, 160, 12)
    panel(hpbar, (40, 40, 40), WHITE, 1)
    pygame.draw.rect(canvas, (220, 70, 70), (hpbar.x + 1, hpbar.y + 1, max(0, int((battle_hp / 100) * 158)), 10))
    canvas.blit(text("WASD / ARROW KEYS", SMALL), (320, 415))
    remaining_sec = max(0, (BATTLE_MAX_FRAMES - battle_t + 59) // 60)
    canvas.blit(text(f"TIME {remaining_sec}s", SMALL, GOLD), (490, 78))


def begin_choice(which):
    global choice_context, choice_list, choice_i, state, choice_num
    choice_context = {1: "CHAPTER 1", 2: "CHAPTER 2", 3: "CHAPTER 3"}.get(which, "CHAPTER")
    choice_list = {1: CHOICE1, 2: CHOICE2, 3: CHOICE3}.get(which, CHOICE1)[:]
    choice_i = 0
    state = "CHOICE"
    choice_num = which


def route_choice1(index):
    global values, after_branch
    values[["Nyali", "Harapan", "Gema"][index]] += 1
    if index == 0:
        set_dialog(BRANCH1[0][:2], "B1_BATTLE2")
    elif index == 1:
        set_dialog(BRANCH1[1][:3], "B1_BATTLE3")
    else:
        set_dialog(BRANCH1[2][:5], "B1_MAP")


def route_choice2(index):
    global values
    values[["Nyali", "Harapan", "Gema"][index]] += 1
    if index == 0:
        set_dialog(BRANCH2[0][:6], "B2_MAP5")
    elif index == 1:
        set_dialog(BRANCH2[1][:6], "B2_BATTLE6")
    else:
        set_dialog(BRANCH2[2][:4], "B2_BATTLE7")


last_choice3 = "Gema"
def route_choice3(index):
    global values, last_choice3
    last_choice3 = ["Nyali", "Harapan", "Gema"][index]
    values[last_choice3] += 1
    set_dialog(BRANCH3[index], f"C3_BATTLE{8+index}")

def start_signal_battle(number, after):
    global state, battle_id, battle_mode, battle_t, battle_after, signal_value, signal_answer, signal_question_i, signal_pause, signal_questions, signal_feedback
    battle_id = number
    battle_mode = "signal"
    battle_t = 0
    battle_after = after
    signal_value = 100.0
    signal_answer = ""
    signal_question_i = 0
    signal_pause = 0
    signal_feedback = ""
    signal_questions = make_math_questions(10)
    state = "BATTLE"

def make_math_questions(count):
    qs=[]
    for i in range(count):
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
        if op=="+": q=f"{a} + {b}"; ans=a+b
        elif op=="-": q=f"{a} - {b}"; ans=a-b
        elif op=="×": q=f"{a} × {b}"; ans=a*b
        elif op=="÷": q=f"{a} ÷ {b}"; ans=a//b
        elif op=="+×": q=f"{a} + {b} × {c}"; ans=a+b*c
        else: q=f"{a} - {b} × {c}"; ans=a-b*c
        qs.append((q,ans))
    return qs

def start_pattern_battle(after):
    global state,battle_id,battle_mode,battle_after,pattern_round,pattern_sequence,pattern_input,pattern_feedback,battle_t
    battle_id=7; battle_mode="pattern"; battle_after=after; battle_t=0; pattern_round=0; pattern_input=[]; pattern_feedback=""
    pattern_sequence=[random.choice([pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT]) for _ in range(3)]
    state="BATTLE"

def pattern_key_label(k):
    return {pygame.K_UP:"↑",pygame.K_DOWN:"↓",pygame.K_LEFT:"←",pygame.K_RIGHT:"→"}.get(k,"?")

def next_dialog():
    global dialog_i, dialog_page, dialog_char_idx, state
    if not dialog_list or dialog_i >= len(dialog_list):
        state = dialog_next
        return
    page_text, page, pages = current_dialog_page_slice()
    if dialog_char_idx < len(page_text):
        dialog_char_idx = len(page_text)
        return
    if dialog_page + 1 < pages:
        dialog_page += 1
        reset_typewriter()
        return
    dialog_page = 0
    dialog_i += 1
    reset_typewriter()
    if dialog_i >= len(dialog_list):
        state = dialog_next


def show_branch1_after_battle(index):
    if index == 0:
        set_dialog(BRANCH1[0][2:], "B1_DONE")
    elif index == 1:
        set_dialog(BRANCH1[1][3:], "B1_DONE")
    else:
        set_dialog(BRANCH1[2][6:], "B1_DONE")


def show_branch2_after_battle(index):
    if index == 0:
        set_dialog(BRANCH2[0][6:], "CH2_DONE")
    else:
        set_dialog(BRANCH2[1][6:], "CH2_DONE")


def choose_battle_result():
    global state
    state = "BATTLE_WIN"


# main loop
running = True
while running:
    dt = clock.tick(60)
    update_typewriter()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.VIDEORESIZE and not is_fullscreen:
            screen = pygame.display.set_mode((max(320, event.w), max(240, event.h)), pygame.RESIZABLE)
        elif event.type == pygame.KEYDOWN:
            is_fs_key = (
                event.key == pygame.K_F11
                or getattr(event, "scancode", None) == 68
                or (event.key == pygame.K_f and state not in ("MAP", "BATTLE"))
                or (event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT))
            )
            if is_fs_key:
                toggle_fullscreen()
                continue
            if state == "TITLE":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    set_dialog(INTRO, "CH1_START")
            elif state == "CHAPTER_INTRO":
                if event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE) and chapter_intro_t >= 20:
                    state = chapter_intro_next
            elif state == "DIALOG":
                if event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                    next_dialog()
            elif state == "CHOICE":
                if event.key in (pygame.K_UP, pygame.K_w):
                    choice_i = (choice_i - 1) % len(choice_list)
                if event.key in (pygame.K_DOWN, pygame.K_s):
                    choice_i = (choice_i + 1) % len(choice_list)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if choice_context == "CHAPTER 1":
                        route_choice1(choice_i)
                    elif choice_context == "CHAPTER 2":
                        route_choice2(choice_i)
                    else:
                        route_choice3(choice_i)
            elif state == "MAP":
                if event.key == pygame.K_e and map_mode == "kentongan":
                    dx = map_player.centerx - map_obj.centerx
                    dy = map_player.centery - map_obj.centery
                    if dx * dx + dy * dy <= 78 * 78:
                        map_found = True
                        map_message = "Kentongan ditemukan! Tekan ENTER untuk melanjutkan."
                    else:
                        map_message = "Kentongan belum terlihat. Jelajahi jalan desa."
                if event.key == pygame.K_RETURN:
                    if map_mode == "kentongan" and map_found:
                        set_dialog([BRANCH1[2][5]], "B1_BATTLE4")
                    elif map_mode == "medicine" and map_medicine_count >= 3:
                        state = "B2_B5_POST"
                if event.key == pygame.K_ESCAPE:
                    map_message = "Misi harus diselesaikan untuk melanjutkan cerita."
            elif state == "MAP_LOSE":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    start_map("medicine")
            elif state == "BATTLE" and battle_mode == "signal":
                if event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                    signal_answer = signal_answer[:-1]
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if signal_answer.strip():
                        correct = int(signal_answer) == signal_questions[signal_question_i][1]
                        if correct:
                            signal_pause = 95
                            signal_feedback = "BENAR! Signal stabil sementara."
                        else:
                            signal_value = max(0, signal_value - 12)
                            signal_feedback = "SALAH! Signal melemah lebih cepat."
                        signal_question_i += 1
                        signal_answer = ""
                        if signal_question_i >= len(signal_questions):
                            state = "BATTLE_WIN" if signal_value > 0 else "BATTLE_LOSE"
                elif event.unicode.isdigit() and len(signal_answer) < 5:
                    signal_answer += event.unicode
            elif state == "BATTLE" and battle_mode == "pattern":
                if event.key in (pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT):
                    pattern_input.append(event.key)
                    if pattern_input == pattern_sequence[:len(pattern_input)]:
                        pattern_feedback = "Bagus! Pola benar."
                        if len(pattern_input) >= len(pattern_sequence):
                            pattern_round += 1
                            if pattern_round >= 4:
                                state = "BATTLE_WIN"
                            else:
                                pattern_input=[]
                                pattern_sequence=[random.choice([pygame.K_UP,pygame.K_DOWN,pygame.K_LEFT,pygame.K_RIGHT]) for _ in range(3+pattern_round)]
                    else:
                        pattern_feedback = "Pola salah, coba ulangi ronde ini!"
                        pattern_input=[]
            elif state == "BATTLE_WIN":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    state = battle_after
            elif state == "BATTLE_LOSE":
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    battle_hp = 100
                    if battle_mode == "signal":
                        start_signal_battle(battle_id, battle_after)
                    elif battle_mode == "pattern":
                        start_pattern_battle(battle_after)
                    else:
                        start_battle(battle_id, battle_mode, battle_after)
            elif state == "DRAFT_MISSING":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    state = "TITLE"
            elif state == "END":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    state = "TITLE"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            vpos = screen_to_virtual(event.pos)
            if state == "DIALOG":
                next_dialog()
            elif state == "CHAPTER_INTRO":
                if chapter_intro_t >= 20:
                    state = chapter_intro_next
            elif state == "CHOICE":
                for i in range(len(choice_list)):
                    if pygame.Rect(40, 122 + i * 96, 560, 76).collidepoint(vpos):
                        choice_i = i
                        if choice_context == "CHAPTER 1":
                            route_choice1(i)
                        elif choice_context == "CHAPTER 2":
                            route_choice2(i)
                        else:
                            route_choice3(i)
                        break

    # Continuous map movement (WASD and arrow keys) with road-only collision.
    if state == "MAP":
        keys = pygame.key.get_pressed()
        dx = (1 if keys[pygame.K_d] or keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_a] or keys[pygame.K_LEFT] else 0)
        dy = (1 if keys[pygame.K_s] or keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_w] or keys[pygame.K_UP] else 0)
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        move_speed = 3.8
        if dx or dy:
            map_anim += 1
            if dx > 0:
                map_dir = 1
            elif dx < 0:
                map_dir = 3
            elif dy > 0:
                map_dir = 0
            elif dy < 0:
                map_dir = 2
            test = map_player.copy()
            test.x += int(round(dx * move_speed))
            if player_foot_ok(test):
                map_player.x = test.x
            test = map_player.copy()
            test.y += int(round(dy * move_speed))
            if player_foot_ok(test):
                map_player.y = test.y
        else:
            map_anim = 0
        if map_mode == "medicine":
            for item in map_medicine_items[:]:
                if map_player.colliderect(item.inflate(18, 18)):
                    map_medicine_items.remove(item)
                    map_medicine_count += 1
                    map_message = f"Paket obat ditemukan {map_medicine_count}/3."
            map_enemy_walk_timer += 1
            target_x, target_y = map_random_target
            chase_dx = target_x - map_chaser_pos_x
            chase_dy = target_y - map_chaser_pos_y
            dist = math.hypot(chase_dx, chase_dy)
            if dist < 14.0 or map_enemy_walk_timer >= 150:
                map_enemy_walk_timer = 0
                map_random_target = random_road_point()
                target_x, target_y = map_random_target
                chase_dx = target_x - map_chaser_pos_x
                chase_dy = target_y - map_chaser_pos_y
                dist = math.hypot(chase_dx, chase_dy)

            enemy_speed = 1.5
            moved = False
            if dist > 0.5:
                vx = (chase_dx / dist) * enemy_speed
                vy = (chase_dy / dist) * enemy_speed

                # Coba gerak horizontal
                next_x = map_chaser_pos_x + vx
                test_x = map_chaser.copy()
                test_x.centerx = int(round(next_x))
                if player_foot_ok(test_x):
                    map_chaser_pos_x = next_x
                    map_chaser.centerx = test_x.centerx
                    moved = True

                # Coba gerak vertikal
                next_y = map_chaser_pos_y + vy
                test_y = map_chaser.copy()
                test_y.centery = int(round(next_y))
                if player_foot_ok(test_y):
                    map_chaser_pos_y = next_y
                    map_chaser.centery = test_y.centery
                    moved = True

                # Kunci arah hadap berdasarkan perpindahan aktual agar tidak bolak-balik/muter-muter
                actual_dx = map_chaser.centerx - test_x.centerx if not player_foot_ok(test_x) else vx
                actual_dy = map_chaser.centery - test_y.centery if not player_foot_ok(test_y) else vy
                if abs(vx) >= abs(vy) and player_foot_ok(test_x):
                    map_chaser_dir = 1 if vx > 0 else 3
                elif player_foot_ok(test_y):
                    map_chaser_dir = 0 if vy > 0 else 2

            if not moved:
                map_chaser_stuck_timer += 1
                if map_chaser_stuck_timer >= 12:
                    map_chaser_stuck_timer = 0
                    map_enemy_walk_timer = 0
                    map_random_target = random_road_point()
            else:
                map_chaser_stuck_timer = 0

            if map_chaser.colliderect(map_player):
                map_message = "Kena musuh! Misi diulang dari awal."
                map_reset_flash = 90
                map_player.center = map_start_pos
                map_medicine_count = 0
                map_medicine_items = [
                    pygame.Rect(520, 548, 24, 24),
                    pygame.Rect(1050, 548, 24, 24),
                    pygame.Rect(1740, 548, 24, 24),
                ]
                map_chaser.center = (620, 548)
                map_chaser_pos_x = float(map_chaser.centerx)
                map_chaser_pos_y = float(map_chaser.centery)
                map_chaser_stuck_timer = 0
                map_random_target = random_road_point()
                map_enemy_walk_timer = 0
                map_hit_cooldown = 0
                map_anim = 0
            elif map_reset_flash > 0:
                map_reset_flash -= 1
                if map_reset_flash == 1:
                    map_message = "Cari 3 paket obat. Musuh bergerak acak—hindari sentuhan!"
            if map_medicine_count >= 3 and state == "MAP":
                map_message = "Semua obat ditemukan! Tekan ENTER untuk kembali."

    # state update
    if state == "BATTLE":
        if battle_mode == "signal":
            battle_t += 1
            if signal_pause > 0:
                signal_pause -= 1
            else:
                signal_value = max(0.0, signal_value - (0.045 if signal_feedback.startswith("SALAH") else 0.025))
            if signal_value <= 0:
                state = "BATTLE_LOSE"
            # Avoid entering the movement-based battle update below for signal mode.
        elif battle_mode == "pattern":
            battle_t += 1
        else:
            keys = pygame.key.get_pressed()
            bdx = (1 if keys[pygame.K_d] or keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_a] or keys[pygame.K_LEFT] else 0)
            bdy = (1 if keys[pygame.K_s] or keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_w] or keys[pygame.K_UP] else 0)
            if bdx and bdy:
                bdx *= 0.7071
                bdy *= 0.7071
            battle_speed = 4.2
            player.x += int(round(bdx * battle_speed))
            player.y += int(round(bdy * battle_speed))
            player.clamp_ip(pygame.Rect(95, 105, 450, 290))
            battle_t += 1
            if battle_t % 32 == 0:
                count = 2 if battle_mode == "dodge" else 1
                for _ in range(count):
                    hazards.append(pygame.Rect(random.randint(105, 530), 95, 7, 17))
            if battle_mode in ("medicine", "rescue") and battle_t % 95 == 0 and objective_count < 3:
                objective_items.append(pygame.Rect(random.randint(115, 515), random.randint(125, 365), 16, 16))
            if battle_mode == "medicine":
                if chaser.x < player.x:
                    chaser.x += 2
                elif chaser.x > player.x:
                    chaser.x -= 2
                if chaser.y < player.y:
                    chaser.y += 1
                elif chaser.y > player.y:
                    chaser.y -= 1
                if chaser.colliderect(player):
                    battle_hp = max(0, battle_hp - 1)
                    chaser.center = (random.randint(110, 530), random.randint(110, 180))
            for item in objective_items[:]:
                if item.colliderect(player):
                    objective_items.remove(item)
                    objective_count += 1
            for h in hazards[:]:
                h.y += 5
                if h.colliderect(player):
                    hazards.remove(h)
                    battle_hp = max(0, battle_hp - 8)
                elif h.y > 405:
                    hazards.remove(h)
            if battle_mode in ("medicine", "rescue") and objective_count >= 3:
                state = "BATTLE_WIN"
            elif battle_hp <= 0:
                state = "BATTLE_LOSE"
            elif battle_t >= BATTLE_MAX_FRAMES:
                state = "BATTLE_WIN" if battle_mode == "dodge" else "BATTLE_LOSE"

    if state == "BATTLE_WIN":
        canvas.fill(BLACK)
        panel(pygame.Rect(50, 120, 540, 220), BLACK, WHITE, 3)
        canvas.blit(text("BATTLE SELESAI", BIG, GOLD), (80, 155))
        canvas.blit(text("Tantangan berhasil dilewati.", FONT), (80, 205))
        canvas.blit(text("ENTER untuk lanjut.", SMALL), (80, 270))
    elif state == "BATTLE_LOSE":
        canvas.fill(BLACK)
        panel(pygame.Rect(50, 120, 540, 220), BLACK, WHITE, 3)
        canvas.blit(text("TANTANGAN GAGAL", BIG, RED), (80, 155))
        canvas.blit(text("ENTER untuk mencoba lagi.", FONT), (80, 205))
        canvas.blit(text("ESC tidak digunakan — restart dengan ENTER.", SMALL), (80, 270))
    elif state == "MAP_LOSE":
        canvas.fill(BLACK)
        panel(pygame.Rect(55, 115, 530, 235), BLACK, WHITE, 3)
        canvas.blit(text("MISI TERHAMBAT", BIG, GOLD), (90, 155))
        draw_wrapped("Sari perlu mencoba jalur pencarian obat sekali lagi.", 90, 210, 460, FONT, WHITE)
        canvas.blit(text("ENTER / SPACE — COBA LAGI", SMALL), (90, 290))
    elif state == "CHAPTER_INTRO":
        chapter_intro_t += 1
        draw_chapter_intro()
        if chapter_intro_t >= CHAPTER_INTRO_DURATION:
            state = chapter_intro_next
    elif state == "TITLE":
        draw_title()
    elif state == "DIALOG":
        draw_dialog_state()
    elif state == "CHOICE":
        choice_screen()
    elif state == "MAP":
        draw_map()
    elif state == "BATTLE":
        draw_battle()
    elif state == "DRAFT_MISSING":
        canvas.fill(BLACK)
        panel(pygame.Rect(35, 85, 570, 310), BLACK, WHITE, 3)
        draw_wrapped("BAGIAN CERITA BELUM TERSEDIA.", 60, 115, 520, BIG, GOLD)
        draw_wrapped("State ini hanya menjadi fallback jika alur cerita belum terhubung. Chapter 2 dan Chapter 3 kini sudah dilanjutkan dari draft terbaru.", 60, 190, 520, FONT)
        draw_wrapped("ENTER untuk kembali ke title.", 60, 340, 520, SMALL, WHITE)
    elif state == "END":
        canvas.fill(BLACK)
        draw_wrapped("TERIMA KASIH TELAH BERMAIN WIRA NUSA", 90, 200, 460, BIG, GOLD)

    # Present virtual canvas to screen (supports resizable & fullscreen)
    screen.fill(BLACK)
    vx, vy, vw, vh = get_viewport()
    scaled_canvas = pygame.transform.scale(canvas, (vw, vh)) if (vw, vh) != (W, H) else canvas
    screen.blit(scaled_canvas, (vx, vy))
    pygame.display.flip()

    # state transitions after dialogs
    if state == "CH1_START":
        start_chapter_intro("CHAPTER 1", "BARA DI JEMBATAN MERAH", "CH1_DIALOG")
    elif state == "CH1_DIALOG":
        set_dialog(CH1, "B1_PRE")
    elif state == "B1_PRE":
        set_dialog(B1_PRE, "B1_START")
    elif state == "B1_START":
        battle_hp = 100
        start_battle(1, "dodge", "B1_POST")
    elif state == "B1_POST":
        set_dialog(B1_POST, "CHOICE1")
    elif state == "CHOICE1":
        begin_choice(1)
    elif state == "B1_BATTLE2":
        battle_hp = 100
        start_battle(2, "dodge", "B1_B2_POST")
    elif state == "B1_BATTLE3":
        battle_hp = 100
        start_battle(3, "dodge", "B1_B3_POST")
    elif state == "B1_BATTLE4":
        battle_hp = 100
        start_battle(4, "dodge", "B1_B4_POST")
    elif state == "B1_B2_POST":
        show_branch1_after_battle(0)
    elif state == "B1_B3_POST":
        show_branch1_after_battle(1)
    elif state == "B1_B4_POST":
        show_branch1_after_battle(2)
    elif state == "B1_MAP":
        start_map()
    elif state == "B1_MAP_BATTLE":
        battle_hp = 100
        start_battle(4, "dodge", "B1_B4_POST")
    elif state == "B1_DONE":
        start_chapter_intro("CHAPTER 2", "PENJAGA HARAPAN DI TENGAH API", "CH2_DIALOG")
    elif state == "CH2_DIALOG":
        set_dialog(CH2, "CHOICE2")
    elif state == "CHOICE2":
        begin_choice(2)
    elif state == "B2_MAP5":
        start_map("medicine")
    elif state == "B2_BATTLE5":
        battle_hp = 100
        start_battle(5, "medicine", "B2_B5_POST")
    elif state == "B2_BATTLE6":
        battle_hp = 100
        start_battle(6, "rescue", "B2_B6_POST")
    elif state == "B2_B5_POST":
        show_branch2_after_battle(0)
    elif state == "B2_B6_POST":
        show_branch2_after_battle(1)
    elif state == "CH2_DONE":
        start_chapter_intro("CHAPTER 3", "SUARA YANG MENYATUKAN", "CH3_DIALOG")
    elif state == "CH3_DIALOG":
        set_dialog(CH3, "CHOICE3")
    elif state == "CHOICE3":
        begin_choice(3)
    elif state == "B2_BATTLE7":
        start_pattern_battle("B2_B7_POST")
    elif state == "B2_B7_POST":
        set_dialog(BRANCH2[2][4:], "CH2_DONE")
    elif state == "C3_BATTLE8":
        start_signal_battle(8, "C3_B8_POST")
    elif state == "C3_BATTLE9":
        start_signal_battle(9, "C3_B9_POST")
    elif state == "C3_BATTLE10":
        start_signal_battle(10, "C3_B10_POST")
    elif state == "C3_B8_POST":
        set_dialog(BRANCH3[0][4:], "C3_FINISH")
    elif state == "C3_B9_POST":
        set_dialog(BRANCH3[1][4:], "C3_FINISH")
    elif state == "C3_B10_POST":
        set_dialog(BRANCH3[2][5:], "C3_FINISH")
    elif state == "C3_FINISH":
        highest = max(values.values())
        tied = [name for name, score in values.items() if score == highest]
        if "Gema" in tied:
            ending = "Gema"
        elif len(tied) == 1:
            ending = tied[0]
        else:
            ending = last_choice3 if last_choice3 in tied else "Harapan"
        set_dialog(ENDING_DIALOGS[ending], "END")
    elif state == "END":
        pass
#tes
pygame.quit()
sys.exit()