# Google Play のストア画像を 16 言語ぶん作る（play-publisher の置き場所 docs/store/play/<言語>/ に出力）。
#   python3 scripts/make-play-store.py <ゲーム画面のフォルダ> [<フィーチャーグラフィック背景(左書き用)> <背景(右書き用)>]
# ゲーム画面のフォルダには、各言語で撮った <ゲームの言語>-1-air-raid.png … <ゲームの言語>-4-sinking.png（1920×1080）を置く
# （ゲームの言語: ja en es pt de fr it ko zh-TW id ru vi tr th ar my）。ONLY=my-MM で一部の言語だけ作れる。背景を渡さなければフィーチャーグラフィックは作り直さない
# フォントは Noto（fonts-noto-core / fonts-noto-cjk）。アラビア語・タイ語の字形処理に Pillow の raqm を使う。
import os, re, sys
from PIL import Image, ImageDraw, ImageFont, features

assert features.check('raqm'), 'Pillow に raqm がありません（アラビア語・タイ語が正しく組めません）'
ROOT = os.path.join(os.path.dirname(__file__), '..', 'docs', 'store')
OUT = os.path.join(ROOT, 'play')
SHOTS = ['1-air-raid', '2-railgun', '3-torpedoes', '4-sinking']

N = '/usr/share/fonts/truetype/noto/'
CJK = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
FONT = {
    'latin': (N + 'NotoSerif-Bold.ttf', 0),
    'ja': (CJK, 0), 'ko': (CJK, 1), 'zh': (CJK, 3),
    'th': (N + 'NotoSerifThai-Bold.ttf', 0),
    'ar': (N + 'NotoNaskhArabic-Bold.ttf', 0),
    'my': (N + 'NotoSerifMyanmar-Bold.ttf', 0),
}

# title は Google Play に登録済みのアプリ名（変更しない）。画像では区切りの「:」で 2 行に分ける
L = {
    'ja-JP': dict(f='ja', title=('戦艦大和 天一号作戦', '3D対空戦闘ゲーム'), date='1945年4月7日', cap=[
        '押し寄せる敵機の大群を撃ち落とせ', 'レールガンを充填し、敵空母を撃沈せよ', '舵を切って、迫る魚雷をかわせ', '傾斜30度で転覆。艦を沈めるな']),
    'en-US': dict(f='latin', title=('Yamato', 'WW2 Battleship Sim'), date='April 7, 1945', cap=[
        'Shoot down wave after wave of attacking aircraft', 'Charge the railgun and sink enemy carriers', 'Steer hard to evade incoming torpedoes', 'Keep the list under 30° — or she capsizes']),
    'es-419': dict(f='latin', title=('Yamato', 'Simulador de acorazado'), date='7 de abril de 1945', cap=[
        'Derriba oleada tras oleada de aviones enemigos', 'Carga el cañón de riel y hunde portaaviones enemigos', 'Gira el timón para esquivar los torpedos', 'Mantén la escora bajo 30° o el barco zozobra']),
    'pt-BR': dict(f='latin', title=('Yamato', 'Simulador Naval'), date='7 de abril de 1945', cap=[
        'Derrube ondas e mais ondas de aviões inimigos', 'Carregue o canhão eletromagnético e afunde porta-aviões', 'Vire o leme para desviar dos torpedos', 'Mantenha a inclinação abaixo de 30° ou o navio vira']),
    'de-DE': dict(f='latin', title=('Yamato', 'Schlachtschiff 1945'), date='7. April 1945', cap=[
        'Schieß Welle um Welle feindlicher Flugzeuge ab', 'Lade die Railgun und versenke feindliche Flugzeugträger', 'Steuere hart, um Torpedos auszuweichen', 'Halte die Schlagseite unter 30° – sonst kentert das Schiff']),
    'fr-FR': dict(f='latin', title=('Yamato', 'simulation navale'), date='7 avril 1945', cap=[
        'Abattez des vagues successives d’avions ennemis', 'Chargez le canon électromagnétique et coulez les porte-avions', 'Virez de bord pour esquiver les torpilles', 'Gardez la gîte sous 30°, sinon le navire chavire']),
    'it-IT': dict(f='latin', title=('Yamato', 'simulatore navale'), date='7 aprile 1945', cap=[
        'Abbatti ondate su ondate di aerei nemici', 'Carica il cannone a rotaia e affonda le portaerei nemiche', 'Vira per schivare i siluri in arrivo', 'Tieni lo sbandamento sotto i 30° o la nave si capovolge']),
    'ko-KR': dict(f='ko', title=('야마토', '2차 대전 전함 시뮬레이터'), date='1945년 4월 7일', cap=[
        '끝없이 몰려오는 적기를 격추하라', '레일건을 충전해 적 항공모함을 격침하라', '키를 돌려 다가오는 어뢰를 피하라', '경사가 30°에 이르면 전복된다']),
    'zh-TW': dict(f='zh', title=('大和號', '二戰戰艦模擬'), date='1945年4月7日', cap=[
        '擊落一波波來襲的敵機', '為電磁砲充能，擊沉敵方航空母艦', '轉舵閃避迎面而來的魚雷', '傾斜達30°便會翻覆，守住大和號']),
    'id': dict(f='latin', title=('Yamato', 'Simulator Kapal Perang'), date='7 April 1945', cap=[
        'Tembak jatuh gelombang demi gelombang pesawat musuh', 'Isi railgun dan tenggelamkan kapal induk musuh', 'Putar kemudi untuk menghindari torpedo', 'Jaga kemiringan di bawah 30° atau kapal terbalik']),
    'ru-RU': dict(f='latin', title=('Ямато', 'симулятор линкора'), date='7 апреля 1945 г.', cap=[
        'Сбивайте волну за волной вражеских самолётов', 'Заряжайте рельсотрон и топите вражеские авианосцы', 'Перекладывайте руль, уклоняясь от торпед', 'Крен 30° — и корабль опрокинется']),
    'vi': dict(f='latin', title=('Yamato', 'Mô phỏng chiến hạm'), date='7 tháng 4 năm 1945', cap=[
        'Bắn hạ từng đợt máy bay địch', 'Nạp pháo điện từ và đánh chìm tàu sân bay địch', 'Bẻ lái để né ngư lôi', 'Giữ độ nghiêng dưới 30° kẻo tàu bị lật']),
    'tr-TR': dict(f='latin', title=('Yamato', 'Zırhlı Savaş Gemisi'), date='7 Nisan 1945', cap=[
        'Dalga dalga gelen düşman uçaklarını düşür', 'Raylı topu doldur, düşman uçak gemilerini batır', 'Torpidolardan kaçmak için dümeni kır', 'Yatma açısını 30°’nin altında tut, yoksa gemi alabora olur']),
    'th': dict(f='th', title=('Yamato', 'จำลองเรือประจัญบาน'), date='7 เมษายน 1945', cap=[
        'ยิงเครื่องบินข้าศึกที่บุกมาเป็นระลอก', 'ชาร์จปืนเรลกัน แล้วจมเรือบรรทุกเครื่องบินข้าศึก', 'หักหางเสือหลบตอร์ปิโดที่พุ่งเข้ามา', 'ถ้าเรือเอียงถึง 30° เรือจะพลิกคว่ำ']),
    'ar': dict(f='ar', title=('ياماتو', 'محاكي البارجة الحربية'), date='7 أبريل 1945', cap=[
        'أسقِط موجات متتالية من طائرات العدو', 'اشحن المدفع الكهرومغناطيسي وأغرق حاملات طائرات العدو', 'أدِر الدفة لتفادي الطوربيدات القادمة', 'حافظ على الميل دون 30 درجة وإلا انقلبت السفينة']),
    'my-MM': dict(f='my', title=('ယာမာတို', 'စစ်သင်္ဘော ဂိမ်း'), date='၁၉၄၅ ခုနှစ်၊ ဧပြီ ၇ ရက်', cap=[
        'တဟုန်ထိုး ဝင်လာသော ရန်သူ့ လေယာဉ်အုပ်ကြီးများကို ပစ်ချပါ', 'ရေးလ်ဂန်းကို အားသွင်းပြီး ရန်သူ့ လေယာဉ်တင်သင်္ဘောကို နစ်မြုပ်စေပါ', 'ပဲ့ကိုင်လှည့်၍ ဝင်လာသော တော်ပီဒိုများကို ရှောင်ပါ', '30° စောင်းလျှင် မှောက်မည် — သင်္ဘောကို မနစ်ပါစေနှင့်']),
}

CREAM, GOLD, BG = (240, 233, 214), (214, 178, 96), (13, 18, 22)


def font(key, size):
    path, idx = FONT[key]
    return ImageFont.truetype(path, size, index=idx, layout_engine=ImageFont.Layout.RAQM)


def opts(lang):
    if lang == 'ar':
        return dict(direction='rtl', language='ar')
    if lang == 'th':
        return dict(language='th')
    if lang == 'my-MM':
        return dict(language='my')
    return {}


SCRIPT = {'th': '\u0E00-\u0E7F', 'my': '\u1000-\u109F'}


class Runs:
    """タイ語・ミャンマー語のフォントにはラテン文字・数字・記号がないので、その部分だけ Noto Serif で組む（左書きのみ）"""
    def __init__(self, d, text, size, o, key='th'):
        self.parts = []
        r = SCRIPT[key]
        for m in re.finditer(rf'[{r}]+(?:\s+[{r}]+)*|[^{r}]+', text):
            f = font(key if re.match(rf'[{r}]', m.group()) else 'latin', size)
            self.parts.append((m.group(), f, d.textlength(m.group(), font=f, **o)))
        tops, bots = [], []
        for t, f, _ in self.parts:
            b = d.textbbox((0, 0), t, font=f, **o)
            tops.append(b[1]); bots.append(b[3])
        self.bbox = (0, min(tops), sum(w for *_, w in self.parts), max(bots))

    def draw(self, d, xy, fill, o):
        x, y = xy
        for t, f, w in self.parts:
            d.text((x, y), t, font=f, fill=fill, **o)
            x += w


def fit(d, text, key, size, maxw, o):
    while size > 12:
        if key in SCRIPT:
            f = Runs(d, text, size, o, key)
            b = f.bbox
        else:
            f = font(key, size)
            b = d.textbbox((0, 0), text, font=f, **o)
        if b[2] - b[0] <= maxw:
            return f, b
        size -= 2
    return f, b


def put(d, xy, text, f, fill, o):
    if isinstance(f, Runs):
        f.draw(d, xy, fill, o)
    else:
        d.text(xy, text, font=f, fill=fill, **o)


# Play の言語コード → ゲームの言語
GAME_LANG = {'ja-JP': 'ja', 'en-US': 'en', 'es-419': 'es', 'pt-BR': 'pt', 'de-DE': 'de', 'fr-FR': 'fr', 'it-IT': 'it',
             'ko-KR': 'ko', 'zh-TW': 'zh-TW', 'id': 'id', 'ru-RU': 'ru', 'vi': 'vi', 'tr-TR': 'tr', 'th': 'th', 'ar': 'ar', 'my-MM': 'my'}


def screenshot(lang, cfg, i, name, shots):
    src = Image.open(os.path.join(shots, f'{GAME_LANG[lang]}-{name}.png')).convert('RGB')
    W, H, band = 1920, 1080, 144
    sw, sh = round(src.width * (H - band) / src.height), H - band
    im = Image.new('RGB', (W, H), BG)
    im.paste(src.resize((sw, sh), Image.LANCZOS), ((W - sw) // 2, band))
    d = ImageDraw.Draw(im)
    o = opts(lang)
    f, b = fit(d, cfg['cap'][i], cfg['f'], 66, W - 160, o)
    x = (W - (b[2] - b[0])) / 2 - b[0]
    y = (band - (b[3] - b[1])) / 2 - b[1]
    put(d, (x, y), cfg['cap'][i], f, CREAM, o)
    d.line([(W // 2 - 60, band - 14), (W // 2 + 60, band - 14)], fill=GOLD, width=3)
    p = os.path.join(OUT, lang, 'screenshots')
    os.makedirs(p, exist_ok=True)
    im.save(os.path.join(p, name + '.png'), optimize=True)


def feature(lang, cfg, bg_ltr, bg_rtl):
    rtl = lang == 'ar'
    im = Image.open(bg_rtl if rtl else bg_ltr).convert('RGB').resize((1024, 500), Image.LANCZOS)
    # 文字側を少し暗くして読みやすくする
    shade = Image.new('L', (1024, 500))
    for xx in range(1024):
        t = (1024 - 1 - xx) / 1023 if rtl else xx / 1023
        a = int(max(0, 150 * (1 - t / 0.6)))
        ImageDraw.Draw(shade).line([(xx, 0), (xx, 499)], fill=a)
    im = Image.composite(Image.new('RGB', im.size, BG), im, shade)
    d = ImageDraw.Draw(im)
    o = opts(lang)
    key = cfg['f']
    maxw, margin = 440, 48
    fd, bd = fit(d, cfg['date'], key, 22, maxw, o)
    f1, b1 = fit(d, cfg['title'][0], key, 84, maxw, o)
    f2, b2 = fit(d, cfg['title'][1], key, 44, maxw, o)
    blocks = [(cfg['date'], fd, bd, GOLD, 22), (cfg['title'][0], f1, b1, CREAM, 18), (cfg['title'][1], f2, b2, CREAM, 0)]
    total = sum(b[3] - b[1] + gap for _, _, b, _, gap in blocks)
    y = (500 - total) / 2 - 20
    for text, f, b, col, gap in blocks:
        w = b[2] - b[0]
        x = (1024 - margin - w - b[0]) if rtl else (margin - b[0])
        put(d, (x + 2, y - b[1] + 3), text, f, (0, 0, 0), o)
        put(d, (x, y - b[1]), text, f, col, o)
        y += b[3] - b[1] + gap
    p = os.path.join(OUT, lang)
    os.makedirs(p, exist_ok=True)
    im.save(os.path.join(p, 'feature-graphic.png'), optimize=True)


if __name__ == '__main__':
    only = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None  # 例: ONLY=my-MM
    for lang, cfg in L.items():
        if only and lang not in only:
            continue
        for i, name in enumerate(SHOTS):
            screenshot(lang, cfg, i, name, sys.argv[1])
        if len(sys.argv) > 3:
            feature(lang, cfg, sys.argv[2], sys.argv[3])
        print(lang)
