# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: 'countdown.pyw'
# Bytecode version: 3.10.b1 (3439)
# Source timestamp: 1970-01-01 00:00:00 UTC (0)

import os
import sys
import json
import datetime
import math
import time
import tkinter as tk
import tkinter.font as tkfont
try:
    import ctypes
    from ctypes import wintypes
    _u32 = ctypes.windll.user32
    _g32 = ctypes.windll.gdi32
    class _POINT(ctypes.Structure):
        _fields_ = [('x', wintypes.LONG), ('y', wintypes.LONG)]
    class _SIZE(ctypes.Structure):
        _fields_ = [('cx', wintypes.LONG), ('cy', wintypes.LONG)]
    class _BLENDFUNCTION(ctypes.Structure):
        _fields_ = [('BlendOp', ctypes.c_ubyte), ('BlendFlags', ctypes.c_ubyte), ('SourceConstantAlpha', ctypes.c_ubyte), ('AlphaFormat', ctypes.c_ubyte)]
    class _BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [('biSize', wintypes.DWORD), ('biWidth', wintypes.LONG), ('biHeight', wintypes.LONG), ('biPlanes', wintypes.WORD), ('biBitCount', wintypes.WORD), ('biCompression', wintypes.DWORD), ('biSizeImage', wintypes.DWORD), ('biXPelsPerMeter', wintypes.LONG), ('biYPelsPerMeter', wintypes.LONG), ('biClrUsed', wintypes.DWORD), ('biClrImportant', wintypes.DWORD)]
    _GWL_EXSTYLE = (-20)
    _WS_EX_LAYERED = 524288
    _WS_EX_TRANSPARENT = 32
    _WS_EX_NOACTIVATE = 134217728
    _WS_EX_TOOLWINDOW = 128
    _AC_SRC_ALPHA = 1
    _ULW_ALPHA = 2
    def _update_layered_window(hwnd, img, x, y):
        """把 PIL RGBA 图以真 alpha 显示到分层窗口 (x,y) 屏幕坐标。"""
        w, h = img.size
        r, g, b, a = img.split()
        data = _PILImage.merge('RGBA', (_PILImageChops.multiply(b, a), _PILImageChops.multiply(g, a), _PILImageChops.multiply(r, a), a)).tobytes()
        hdc = _u32.GetDC(0)
        hdc_mem = _g32.CreateCompatibleDC(hdc)
        bi = _BITMAPINFOHEADER()
        bi.biSize = ctypes.sizeof(_BITMAPINFOHEADER)
        bi.biWidth = w
        bi.biHeight = -h
        bi.biPlanes = 1
        bi.biBitCount = 32
        bi.biCompression = 0
        bits = ctypes.c_void_p()
        hbmp = _g32.CreateDIBSection(hdc_mem, ctypes.byref(bi), 0, ctypes.byref(bits), None, 0)
        try:
            ctypes.memmove(bits, data, w * h * 4)
            old = _g32.SelectObject(hdc_mem, hbmp)
            bf = _BLENDFUNCTION(0, 0, 255, _AC_SRC_ALPHA)
            pt = _POINT(x, y)
            size = _SIZE(w, h)
            src = _POINT(0, 0)
            ok = _u32.UpdateLayeredWindow(hwnd, hdc, ctypes.byref(pt), ctypes.byref(size), hdc_mem, ctypes.byref(src), 0, ctypes.byref(bf), _ULW_ALPHA)
            _g32.SelectObject(hdc_mem, old)
            return ok
        finally:
            _g32.DeleteObject(hbmp)
            _g32.DeleteDC(hdc_mem)
            _u32.ReleaseDC(0, hdc)
    def _cursor_pos():
        p = _POINT()
        _u32.GetCursorPos(ctypes.byref(p))
        return (p.x, p.y)
    def _left_pressed():
        return bool(_u32.GetAsyncKeyState(1) & 32768)
except Exception:
    _u32 = _g32 = None
    _update_layered_window = None
    _cursor_pos = None
    _left_pressed = None
try:
    from PIL import Image as _PILImage, ImageDraw as _PILImageDraw
    from PIL import ImageChops as _PILImageChops, ImageFilter as _PILImageFilter
    from PIL import ImageFont as _PILImageFont, ImageTk as _PILImageTk
    _CONSOLA_BOLD = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'consolab.ttf')
    _PIL_OK = os.path.exists(_CONSOLA_BOLD)
except Exception:
    _PIL_OK = False
_FONT_DIR = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
_TTF_MAP = {'consolas': ('consola.ttf', 'consolab.ttf', 0), 'microsoft yahei ui': ('msyh.ttc', 'msyhbd.ttc', 1), 'microsoft yahei': ('msyh.ttc', 'msyhbd.ttc', 1), 'segoe ui': ('segoeui.ttf', 'segoeuib.ttf', 0), 'arial': ('arial.ttf', 'arialbd.ttf', 0), 'tahoma': ('tahoma.ttf', 'tahomabd.ttf', 0), 'simsun': ('simsun.ttc', 'simsun.ttc', 0)}
def _ttf_spec(family, bold):
    fam = (family or '').lower().strip()
    ent = _TTF_MAP.get(fam)
    if ent is None:
        if 'yahei' in fam or '雅黑' in fam:
            ent = _TTF_MAP['microsoft yahei ui']
        else:
            if 'consol' in fam:
                ent = _TTF_MAP['consolas']
            else:
                if 'segoe' in fam:
                    ent = _TTF_MAP['segoe ui']
                else:
                    ent = _TTF_MAP['microsoft yahei ui']
    reg, bd, idx = ent
    return (os.path.join(_FONT_DIR, bd if bold else reg), idx)
_ANCHORS = {'center': ('m', 'm'), 'w': ('l', 'm'), 'e': ('r', 'm'), 'n': ('m', 'a'), 's': ('m', 'd'), 'nw': ('l', 'a'), 'ne': ('r', 'a'), 'sw': ('l', 'd'), 'se': ('r', 'd')}
if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(APP_DIR, 'countdown_config.json')
DEFAULT_CFG = {'target': '', 'topmost': True, 'theme_name': '深色', 'alpha': 0.95, 'width': 300, 'height': 220, 'x': None, 'y': None, 'mini_width': None, 'mini_height': None, 'mini_x': None, 'mini_y': None, 'todos': [], 'lang': 'zh', 'text_alpha': 1.0, 'show_clock': False, 'reminder_enabled': False, 'reminder_minutes': 60, 'reminder_text': ''}
THEMES = {'深色': {'bg': '#1e1e1e', 'fg': '#f0f0f0', 'sub': '#8c8c8c', 'accent': '#4da3ff', 'panel': '#2a2a2a', 'line': '#3a3a3a', 'done': '#707070'}, '浅色': {'bg': '#f5f5f5', 'fg': '#1a1a1a', 'sub': '#808080', 'accent': '#0a66c2', 'panel': '#ffffff', 'line': '#e0e0e0', 'done': '#a8a8a8'}, '海蓝': {'bg': '#0f172a', 'fg': '#f8fafc', 'sub': '#94a3b8', 'accent': '#38bdf8', 'panel': '#1e293b', 'line': '#334155', 'done': '#64748b'}, '灰色': {'bg': '#2b2b2b', 'fg': '#e0e0e0', 'sub': '#888888', 'accent': '#b3b3b3', 'panel': '#3d3d3d', 'line': '#4d4d4d', 'done': '#777777'}, '高贵紫': {'bg': '#d1c4e9', 'fg': '#311b92', 'sub': '#512da8', 'accent': '#673ab7', 'panel': '#ede7f6', 'line': '#b39ddb', 'done': '#9e9e9e'}, '墨绿': {'bg': '#1b2a1e', 'fg': '#ffffff', 'sub': '#a7f3d0', 'accent': '#4ade80', 'panel': '#2e4a33', 'line': '#3b5e41', 'done': '#6b8e70'}, '落日橙': {'bg': '#2d1b1b', 'fg': '#ffffff', 'sub': '#fed7aa', 'accent': '#fb923c', 'panel': '#422a2a', 'line': '#5c3a3a', 'done': '#9a7b70'}, '雾蓝': {'bg': '#e0e7ff', 'fg': '#1e1b4b', 'sub': '#6366f1', 'accent': '#4f46e5', 'panel': '#c7d2fe', 'line': '#a5b4fc', 'done': '#94a3b8'}, '薄荷': {'bg': '#ecfdf5', 'fg': '#111827', 'sub': '#047857', 'accent': '#059669', 'panel': '#d1fae5', 'line': '#a7f3d0', 'done': '#6ee7b7'}, '便签黄': {'bg': '#fff9c4', 'fg': '#111827', 'sub': '#6b7280', 'accent': '#b45309', 'panel': '#fff59d', 'line': '#e6ee9c', 'done': '#aaaaaa'}, '透明（明）': {'bg': '#000000', 'fg': '#0a0a0a', 'sub': '#222222', 'accent': '#0b57c7', 'panel': '#e8e8e8', 'line': '#ff00ff', 'done': '#666666'}, '透明（暗）': {'bg': '#000000', 'fg': '#ffffff', 'sub': '#f2f2f2', 'accent': '#6cb6ff', 'panel': '#222222', 'line': '#ff00ff', 'done': '#cfcfcf'}, '透明（深蓝）': {'bg': '#000000', 'fg': '#16308c', 'sub': '#2549b8', 'accent': '#3b82f6', 'panel': '#dbeafe', 'line': '#ff00ff', 'done': '#5b7fc7'}, '透明（浅蓝）': {'bg': '#000000', 'fg': '#c7e2ff', 'sub': '#e0efff', 'accent': '#7fc4ff', 'panel': '#16308c', 'line': '#ff00ff', 'done': '#9cc8f0'}, '透明（深粉）': {'bg': '#000000', 'fg': '#9d174d', 'sub': '#be185d', 'accent': '#ec4899', 'panel': '#fce7f3', 'line': '#ff00ff', 'done': '#c77ba3'}, '透明（浅粉）': {'bg': '#000000', 'fg': '#fbcfe8', 'sub': '#fde2ef', 'accent': '#f472b6', 'panel': '#831843', 'line': '#ff00ff', 'done': '#f0a8cf'}, '透明（深黄）': {'bg': '#000000', 'fg': '#8a5200', 'sub': '#a16207', 'accent': '#ca8a04', 'panel': '#fef9c3', 'line': '#ff00ff', 'done': '#b08d3f'}}
THEME_NAMES = list(THEMES.keys())
TRANS_KEY = '#000000'
TRANS_THEMES = tuple((n for n in THEMES if n.startswith('透明（')))
def is_transparent_theme(name):
    return name in TRANS_THEMES
LANG = {'zh': {'size': '大小', 'topmost': '置顶', 'theme': '色', 'settings': '设置', 'today': '今日剩余', 'target': '目标', 'no_todo': '暂无待办，点下方 + 添加', 'add_todo': '+ 添加待办', 'target_time': '目标时间（留空=今日剩余）', 'hint': '提示：年月日不填默认今天，时分不填默认 00:00', 'clear_time': '清空时间', 'alpha': '透明度 (窗口)', 'theme_color': '主题颜色', 'topmost_check': '窗口置顶', 'save': '保存', 'cancel': '取消', 'contact': '联系开发者（可选中复制）：', 'lang': '语言', 'resize_title': '调整大小', 'width': '宽度', 'height': '高度', 'confirm': '确定', 'timeout': '超时', 'days': '天', 'current': '当前', 'mini': '极简', 'text_alpha': '除时间外文字透明度', 'clock': '时钟', 'countdown': '倒计时', 'rem_interval': '走动喝水提醒间隔（分钟）', 'rem_msg_label': '提醒弹窗文字', 'rem_default_msg': '该起来走动走动、喝口水啦！', 'rem_title': '走动与喝水提醒', 'rem_ok': '我知道了（下一轮）', 'rem_turn_off': '暂时关闭提醒', 'rem_on_toast': '已开启提醒：每 %d 分钟', 'rem_off_toast': '已关闭走动喝水提醒', 'rem_reset_toast': '已重置：%d 分钟后提醒', 'rem_disabled_hint': '提醒已关闭（快速双击沙漏开启）', 'rem_tip_on': '剩余 %s\n单击重置 · 双击关闭', 'rem_tip_off': '提醒已关闭\n双击开启'}, 'en': {'size': 'Size', 'topmost': 'Pin', 'theme': 'Color', 'settings': 'Settings', 'today': 'Remaining', 'target': 'Target', 'no_todo': 'No tasks, click + to add', 'add_todo': '+ Add Task', 'target_time': 'Target time (empty=today)', 'hint': 'Hint: empty date=Today, time=00:00', 'clear_time': 'Clear', 'alpha': 'Window Transparency', 'theme_color': 'Theme', 'topmost_check': 'Always on top', 'save': 'Save', 'cancel': 'Cancel', 'contact': 'Contact Developer:', 'lang': 'Language', 'resize_title': 'Resize', 'width': 'Width', 'height': 'Height', 'confirm': 'OK', 'timeout': 'Timeout', 'days': 'd', 'current': 'Current', 'mini': 'Mini', 'text_alpha': 'UI Text Opacity', 'clock': 'Clock', 'countdown': 'Count', 'rem_interval': 'Walk & Water Interval (min)', 'rem_msg_label': 'Reminder Popup Text', 'rem_default_msg': 'Time to stand up, walk around, and drink water!', 'rem_title': 'Walk & Water Reminder', 'rem_ok': 'Got it (Next Cycle)', 'rem_turn_off': 'Turn Off Reminder', 'rem_on_toast': 'Reminder ON: every %d min', 'rem_off_toast': 'Reminder OFF', 'rem_reset_toast': 'Reset: next reminder in %d min', 'rem_disabled_hint': 'Reminder is OFF (double-click to start)', 'rem_tip_on': 'Left %s\nClick: Reset · Double-click: Off', 'rem_tip_off': 'Reminder OFF\nDouble-click: On'}, 'fr': {'size': 'Taille', 'topmost': 'épinglé', 'theme': 'Couleur', 'settings': 'Paramètres', 'today': 'Restant', 'target': 'Cible', 'no_todo': 'Aucune tache, cliquez +', 'add_todo': '+ Ajouter', 'target_time': "Heure cible (vide=aujourd'hui)", 'hint': "Astuce: date vide=Aujourd'hui, heure=00:00", 'clear_time': 'Effacer', 'alpha': 'Transparence (Fenêtre)', 'theme_color': 'Thème', 'topmost_check': 'Toujours au-dessus', 'save': 'Enregistrer', 'cancel': 'Annuler', 'contact': 'Contact Développeur :', 'lang': 'Langue', 'resize_title': 'Redimensionner', 'width': 'Largeur', 'height': 'Hauteur', 'confirm': 'OK', 'timeout': 'Dépassé', 'days': 'j', 'current': 'Actuel', 'mini': 'Mini', 'text_alpha': 'Opacité Texte (UI)', 'clock': 'Horloge', 'countdown': 'Compte', 'rem_interval': 'Rappel marche & eau (min)', 'rem_msg_label': 'Texte du rappel', 'rem_default_msg': "Il est temps de marcher un peu et de boire de l'eau !", 'rem_title': 'Rappel Marche & Eau', 'rem_ok': 'Compris (Cycle suivant)', 'rem_turn_off': 'Désactiver le rappel', 'rem_on_toast': 'Rappel activé : toutes les %d min', 'rem_off_toast': 'Rappel désactivé', 'rem_reset_toast': 'Réinitialisé : rappel dans %d min', 'rem_disabled_hint': 'Rappel désactivé (double-clic pour activer)', 'rem_tip_on': 'Reste %s\nClic: Reset · Double-clic: Off', 'rem_tip_off': 'Rappel désactivé\nDouble-clic: Activer'}}
def trans_color(fg, bg, alpha):
    try:
        fg = fg.lstrip('#')
        bg = bg.lstrip('#')
        r = int(fg[0:2], 16) * alpha + int(bg[0:2], 16) * (1 - alpha)
        g = int(fg[2:4], 16) * alpha + int(bg[2:4], 16) * (1 - alpha)
        b = int(fg[4:6], 16) * alpha + int(bg[4:6], 16) * (1 - alpha)
        return '#%02x%02x%02x' % (int(r), int(g), int(b))
    except:
        return fg
def contrast_halo(fg):
    """按文字亮度给出反差描边色：深字配白边、浅字配黑边。\n    保证在任意明暗壁纸上文字都能看清；描边同样是纯色，不产生色键杂边。"""
    try:
        f = fg.lstrip('#')
        r, g, b = (int(f[0:2], 16), int(f[2:4], 16), int(f[4:6], 16))
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        return '#ffffff' if lum < 128 else '#0a0a0a'
    except Exception:
        return '#ffffff'
THEME_TRANS = {'zh': {'深色': '深色', '浅色': '浅色', '海蓝': '海蓝', '灰色': '灰色', '高贵紫': '高贵紫', '墨绿': '墨绿', '落日橙': '落日橙', '雾蓝': '雾蓝', '薄荷': '薄荷', '便签黄': '便签黄', '透明（明）': '透明(亮背景)', '透明（暗）': '透明(暗背景)', '透明（深蓝）': '透明(深蓝)', '透明（浅蓝）': '透明(浅蓝)', '透明（深粉）': '透明(深粉)', '透明（浅粉）': '透明(浅粉)', '透明（深黄）': '透明(深黄)'}, 'en': {'深色': 'Dark', '浅色': 'Light', '海蓝': 'Ocean', '灰色': 'Grey', '高贵紫': 'Purple', '墨绿': 'Forest', '落日橙': 'Sunset', '雾蓝': 'Mist', '薄荷': 'Mint', '便签黄': 'Yellow', '透明（明）': 'Transparent (Light)', '透明（暗）': 'Transparent (Dark)', '透明（深蓝）': 'Transparent (Deep Blue)', '透明（浅蓝）': 'Transparent (Light Blue)', '透明（深粉）': 'Transparent (Deep Pink)', '透明（浅粉）': 'Transparent (Light Pink)', '透明（深黄）': 'Transparent (Deep Yellow)'}, 'fr': {'深色': 'Sombre', '浅色': 'Clair', '海蓝': 'Océan', '灰色': 'Gris', '高贵紫': 'Violet', '墨绿': 'Forêt', '落日橙': 'Coucher', '雾蓝': 'Brume', '薄荷': 'Menthe', '便签黄': 'Jaune', '透明（明）': 'Transparent (Clair)', '透明（暗）': 'Transparent (Sombre)', '透明（深蓝）': 'Transparent (Bleu foncé)', '透明（浅蓝）': 'Transparent (Bleu clair)', '透明（深粉）': 'Transparent (Rose foncé)', '透明（浅粉）': 'Transparent (Rose clair)', '透明（深黄）': 'Transparent (Jaune foncé)'}}
REV_THEME_TRANS = {lang: {v: k for k, v in trans.items()} for lang, trans in THEME_TRANS.items()}
def load_cfg():
    cfg = dict(DEFAULT_CFG)
    cfg['todos'] = []
    try:
        if os.path.exists(CFG_PATH):
            with open(CFG_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, dict):
                cfg.update(data)
    except Exception:
        pass
    if not isinstance(cfg.get('todos'), list):
        cfg['todos'] = []
    try:
        cfg['alpha'] = max(0.1, min(1.0, float(cfg.get('alpha', 0.95))))
    except Exception:
        cfg['alpha'] = 0.95
    try:
        cfg['width'] = max(60, int(cfg.get('width', 300)))
        cfg['height'] = max(28, int(cfg.get('height', 220)))
    except Exception:
        cfg['width'], cfg['height'] = (300, 220)
    if cfg.get('theme_name') == '透明':
        cfg['theme_name'] = '透明（暗）'
    if cfg.get('theme_name') not in THEMES:
        cfg['theme_name'] = '深色'
    try:
        cfg['reminder_minutes'] = max(1, min(1440, int(float(cfg.get('reminder_minutes', 60)))))
    except Exception:
        cfg['reminder_minutes'] = 60
    cfg['reminder_enabled'] = bool(cfg.get('reminder_enabled', False))
    if not isinstance(cfg.get('reminder_text'), str):
        cfg['reminder_text'] = ''
    return cfg
def save_cfg(cfg):
    try:
        with open(CFG_PATH, 'w', encoding='utf-8') as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        return None
def parse_target(s):
    s = (s or '').strip()
    if not s:
        return
    else:
        for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d', '%m-%d %H:%M:%S', '%m-%d %H:%M']:
            try:
                dt = datetime.datetime.strptime(s, fmt)
                if fmt.startswith('%m'):
                    dt = dt.replace(year=datetime.date.today().year)
                    if dt < datetime.datetime.now():
                        dt = dt.replace(year=dt.year + 1)
                return dt
            except ValueError:
                continue
def _is_light_bg(hex_color):
    try:
        c = hex_color.lstrip('#')
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        return (0.299 * r + 0.587 * g + 0.114 * b) > 165
    except Exception:
        return False


def _reminder_state_color(running, bg_hex, is_trans=False):
    """运行中返回绿色，关闭返回红色；按背景明暗自动选高对比度色值。"""
    light = (not is_trans) and _is_light_bg(bg_hex)
    if running:
        return '#16a34a' if light else '#22c55e'
    return '#dc2626' if light else '#ef4444'


def _draw_hourglass_rgba(px, color_hex, ratio=1.0, running=True):
    """用 4x 超采样绘制抗锯齿 RGBA 沙漏图标（px x px）。"""
    if not _PIL_OK:
        return None
    px = max(12, int(px))
    S = 4
    W = H = px * S
    img = _PILImage.new('RGBA', (W, H), (0, 0, 0, 0))
    d = _PILImageDraw.Draw(img)
    c = color_hex.lstrip('#')
    rgb = (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    stroke = (*rgb, 255)
    sand_fill = (*rgb, 215)
    lw = max(S, int(round(W * 0.085)))
    pad_x = int(round(W * 0.18))
    pad_y = int(round(H * 0.09))
    x0, x1 = pad_x, W - pad_x
    y0, y1 = pad_y, H - pad_y
    cx, cy = W / 2.0, H / 2.0
    neck = max(lw * 0.65, W * 0.045)
    cap_ext = int(round(W * 0.05))
    d.rounded_rectangle([x0 - cap_ext, y0, x1 + cap_ext, y0 + lw], radius=lw // 2, fill=stroke)
    d.rounded_rectangle([x0 - cap_ext, y1 - lw, x1 + cap_ext, y1], radius=lw // 2, fill=stroke)
    yt = y0 + lw
    yb = y1 - lw
    d.line([(x0, yt), (cx - neck, cy), (x0, yb)], fill=stroke, width=lw, joint='curve')
    d.line([(x1, yt), (cx + neck, cy), (x1, yb)], fill=stroke, width=lw, joint='curve')
    inset = lw * 0.85
    half_h = max(1.0, cy - yt - inset * 0.5)
    if running:
        r = max(0.0, min(1.0, float(ratio)))
        if r > 0.03:
            sh = half_h * (0.20 + 0.80 * r)
            sy = cy - inset * 0.3 - sh
            hw_top = max(0.0, (x1 - cx - inset) * ((cy - sy) / max(1.0, cy - yt)))
            if hw_top > 1.0:
                d.polygon([(cx - hw_top, sy), (cx + hw_top, sy), (cx, cy - inset * 0.2)], fill=sand_fill)
        br = 1.0 - r
        if br > 0.03:
            bh = half_h * (0.20 + 0.80 * br)
            by = yb - inset * 0.4
            top_y = by - bh
            hw_bot = max(1.0, x1 - cx - inset)
            hw_mid = max(0.0, hw_bot * ((top_y - cy) / max(1.0, by - cy)))
            d.polygon([(cx - hw_mid, top_y), (cx + hw_mid, top_y), (cx + hw_bot, by), (cx - hw_bot, by)], fill=sand_fill)
        if 0.02 < r < 0.99:
            d.line([(cx, cy - inset * 0.2), (cx, yb - inset * 0.5)], fill=(*rgb, 150), width=max(2, lw // 2))
    else:
        by = yb - inset * 0.4
        bh = half_h * 0.38
        hw_bot = max(1.0, x1 - cx - inset)
        d.polygon([(cx, by - bh), (cx + hw_bot, by), (cx - hw_bot, by)], fill=(*rgb, 165))
    resample = getattr(getattr(_PILImage, 'Resampling', _PILImage), 'LANCZOS', 1)
    return img.resize((px, px), resample)
class CountdownApp:
    def __init__(self, root):
        self.root = root
        self.cfg = load_cfg()
        self._migrate_dpi_geometry()
        self.theme = THEMES[self.cfg.get('theme_name', '深色')]
        self.lang = self.cfg.get('lang', 'zh')
        if self.lang not in LANG:
            self.lang = 'zh'
        self.target_dt = parse_target(self.cfg.get('target', ''))
        self.todo_vars = []
        self._drag_off = None
        self._resize_dir = None
        self._last_len = 0
        self._cur_font_size = (-1)
        self._job = None
        self._prev_left = False
        self._resize_poll_job = None
        self._layer_win = None
        self._layer_hwnd = None
        self._layer_key = None
        self._layer_img = None
        self._layer_topmost = None
        self._tx_fg = {}
        self._pil_fonts = {}
        self._font_specs = {}
        self._tk_click_ts = 0.0
        self._last_click = None
        self._dbl_actions = {}
        self._font_probe = tkfont.Font(family='Consolas', size=100, weight='bold')
        self._rem_end_ts = None
        self._rem_click_job = None
        self._rem_last_dbl_ts = 0.0
        self._rem_popup = None
        self._rem_photo = None
        self._rem_photo_key = None
        self._rem_tip_win = None
        self._rem_tip_job = None
        self._rem_hovering = False
        if self.cfg.get('reminder_enabled', False):
            self._rem_end_ts = time.time() + int(self.cfg.get('reminder_minutes', 60)) * 60
        self._build_window()
        self._build_ui()
        self._apply_theme()
        self._init_bigtext_layer()
        save_cfg(self.cfg)
        self._tick()
    def T(self, key):
        return LANG.get(self.lang, LANG['zh']).get(key, key)
    def _dpi_scale(self):
        """当前显示的缩放倍数（100% = 1.0）。"""
        try:
            return max(1.0, float(self.root.winfo_fpixels('1i')) / 96.0)
        except Exception:
            return 1.0
    def _migrate_dpi_geometry(self):
        """开启 DPI 感知后，坐标/尺寸的单位由「96dpi 虚拟像素」变成物理像素。\n        首次运行时按缩放倍数换算一次，保证窗口的物理大小与位置跟升级前一致。"""
        if self.cfg.get('dpi_aware'):
            return
        else:
            self.cfg['dpi_aware'] = True
            k = self._dpi_scale()
            if abs(k - 1.0) < 0.02:
                return
            else:
                for key in ['width', 'height', 'mini_width', 'mini_height']:
                    v = self.cfg.get(key)
                    if isinstance(v, (int, float)) and v > 0:
                            self.cfg[key] = int(round(v * k))
                for key in ['x', 'y', 'mini_x', 'mini_y']:
                    v = self.cfg.get(key)
                    if isinstance(v, (int, float)):
                        self.cfg[key] = int(round(v * k))
    def _build_window(self):
        r = self.root
        r.title('DesktopCountdown v2.0')
        r.overrideredirect(True)
        w = max(160, int(self.cfg.get('width', 300)))
        h = max(120, int(self.cfg.get('height', 220)))
        x = self.cfg.get('x')
        y = self.cfg.get('y')
        sw = r.winfo_screenwidth()
        sh = r.winfo_screenheight()
        if x is None or y is None or x < 0 or (y < 0) or (x > sw - 100) or (y > sh - 100):
            x = sw - w - 60
            y = 60
        r.geometry('%dx%d+%d+%d' % (w, h, int(x), int(y)))
        try:
            ico = os.path.join(APP_DIR, 'app.ico')
            if os.path.exists(ico):
                r.iconbitmap(ico)
        except Exception:
            pass
        r.attributes('-alpha', max(0.1, min(1.0, float(self.cfg.get('alpha', 0.95)))))
        r.attributes('-topmost', bool(self.cfg.get('topmost', True)))
    def _build_ui(self):
        self.main = tk.Frame(self.root, bd=0, highlightthickness=1)
        self.main.pack(fill='both', expand=True)
        self.drag_bar = tk.Frame(self.main, height=4, cursor='fleur')
        self.drag_bar.pack(fill='x', side='top')
        self.drag_indicator = tk.Label(self.drag_bar, text='···', font=('Consolas', 6), cursor='fleur')
        self.drag_indicator.pack(expand=True, fill='both')
        for w in [self.drag_bar, self.drag_indicator]:
            w.bind('<Button-1>', self.start_move)
            w.bind('<B1-Motion>', self.do_move)
            w.bind('<ButtonRelease-1>', self.stop_move)
        self.bar = tk.Frame(self.main)
        self.bar.pack(fill='x', padx=15, pady=(0, 0))
        self.btn_close = tk.Label(self.bar, text='×', font=('Microsoft YaHei UI', 14, 'bold'), cursor='hand2')
        self.btn_close.pack(side='right', padx=(6, 0))
        self.btn_close.bind('<Button-1>', lambda e: self.on_close())
        self.btn_mini = tk.Label(self.bar, text=self.T('mini'), font=('Microsoft YaHei UI', 11, 'bold'), cursor='hand2')
        self.btn_mini.pack(side='right', padx=6)
        self.btn_mini.bind('<Button-1>', lambda e: self.toggle_mini())
        self.btn_set = tk.Label(self.bar, text=self.T('settings'), font=('Microsoft YaHei UI', 11, 'bold'), cursor='hand2')
        self.btn_set.pack(side='right', padx=6)
        self.btn_set.bind('<Button-1>', lambda e: self.open_settings())
        self.btn_theme = tk.Label(self.bar, text=self.T('theme'), font=('Microsoft YaHei UI', 11, 'bold'), cursor='hand2')
        self.btn_theme.pack(side='right', padx=6)
        self.btn_theme.bind('<Button-1>', lambda e: self.toggle_theme())
        self.btn_pin = tk.Label(self.bar, text=self.T('topmost'), font=('Microsoft YaHei UI', 11, 'bold'), cursor='hand2')
        self.btn_pin.pack(side='right', padx=6)
        self.btn_pin.bind('<Button-1>', lambda e: self.toggle_topmost())
        self.btn_clock = tk.Label(self.bar, text=self.T('clock'), font=('Microsoft YaHei UI', 11, 'bold'), cursor='hand2')
        self.btn_clock.pack(side='right', padx=6)
        self.btn_clock.bind('<Button-1>', lambda e: self.toggle_clock())
        self.sub_frame = tk.Frame(self.main)
        self.sub_frame.pack(fill='x', padx=15, pady=(2, 0))
        self.curr_time_lbl = tk.Label(self.sub_frame, text='', font=('Microsoft YaHei UI', 11, 'bold'))
        self.curr_time_lbl.pack(side='right')
        self.sub_lbl = tk.Label(self.sub_frame, text='', font=('Microsoft YaHei UI', 11, 'bold'), anchor='w')
        self.sub_lbl.pack(side='left', fill='x', expand=True)
        self.time_container = tk.Frame(self.main)
        time_container = self.time_container
        self.time_container.pack(fill='x', padx=15, pady=(2, 0))
        self.time_lbl = tk.Label(time_container, text='--:--:--', font=('Consolas', 34, 'bold'), anchor='center')
        self.time_lbl.pack(fill='x', expand=True)
        self.todo_frame = tk.Frame(self.main)
        self.todo_frame.pack(fill='both', expand=True, padx=12, pady=(2, 8))
        self.todo_box = tk.Frame(self.todo_frame)
        self.todo_box.pack(fill='both', expand=True)
        self.bottom_bar = tk.Frame(self.todo_frame, borderwidth=0, highlightthickness=0)
        self.bottom_bar.pack(fill='x', pady=(4, 0))
        self.btn_add = tk.Label(self.bottom_bar, text=self.T('add_todo'), font=('Microsoft YaHei UI', 11, 'bold'), cursor='hand2', borderwidth=0, highlightthickness=0)
        self.btn_add.pack(side='left')
        self.btn_add.bind('<Button-1>', lambda e: self.add_todo())
        self.btn_reminder = tk.Label(self.bottom_bar, text='', cursor='hand2', borderwidth=0, highlightthickness=0, padx=4, pady=1)
        self.btn_reminder.pack(side='right', padx=(6, 2))
        self.btn_reminder.bind('<Button-1>', self._on_reminder_btn_click)
        self._bind_double(self.btn_reminder, self._on_reminder_btn_double)
        self.btn_reminder.bind('<Enter>', self._on_reminder_enter)
        self.btn_reminder.bind('<Leave>', self._on_reminder_leave)
        for wdg in [self.main, self.time_lbl, self.sub_lbl]:
            wdg.bind('<Button-1>', self.start_move)
            wdg.bind('<B1-Motion>', self.do_move)
            wdg.bind('<ButtonRelease-1>', self.stop_move)
        self.main.bind('<Button-3>', self.show_menu)
        self._bind_double(self.time_lbl, self.open_settings)
        self.root.bind('<MouseWheel>', self.on_mousewheel)
        self.root.bind_all('<Button-1>', self._note_tk_click, add='+')
        self._edge_frames = []
        def add_resize_edges():
            b = 5
            bg_c = self.theme['bg']
            t_e = tk.Frame(self.main, cursor='size_ns', bg=bg_c)
            t_e.place(x=b, y=0, relwidth=1, width=(-2) * b, height=b)
            t_e.bind('<Button-1>', lambda e: self.start_resize(e, 12))
            b_e = tk.Frame(self.main, cursor='size_ns', bg=bg_c)
            b_e.place(x=b, rely=1, y=-b, relwidth=1, width=(-2) * b, height=b)
            b_e.bind('<Button-1>', lambda e: self.start_resize(e, 15))
            l_e = tk.Frame(self.main, cursor='size_we', bg=bg_c)
            l_e.place(x=0, y=b, relheight=1, height=(-2) * b, width=b)
            l_e.bind('<Button-1>', lambda e: self.start_resize(e, 10))
            r_e = tk.Frame(self.main, cursor='size_we', bg=bg_c)
            r_e.place(relx=1, y=b, x=-b, relheight=1, height=(-2) * b, width=b)
            r_e.bind('<Button-1>', lambda e: self.start_resize(e, 11))
            t_l = tk.Frame(self.main, cursor='size_nw_se', bg=bg_c)
            t_l.place(x=0, y=0, width=b, height=b)
            t_l.bind('<Button-1>', lambda e: self.start_resize(e, 13))
            t_r = tk.Frame(self.main, cursor='size_ne_sw', bg=bg_c)
            t_r.place(relx=1, rely=0, x=-b, y=0, width=b, height=b)
            t_r.bind('<Button-1>', lambda e: self.start_resize(e, 14))
            b_l = tk.Frame(self.main, cursor='size_ne_sw', bg=bg_c)
            b_l.place(x=0, rely=1, y=-b, width=b, height=b)
            b_l.bind('<Button-1>', lambda e: self.start_resize(e, 16))
            b_r = tk.Frame(self.main, cursor='size_nw_se', bg=bg_c)
            b_r.place(relx=1, rely=1, x=-b, y=-b, width=b, height=b)
            b_r.bind('<Button-1>', lambda e: self.start_resize(e, 17))
            for w in [t_e, b_e, l_e, r_e, t_l, t_r, b_l, b_r]:
                w.lift()
                self._edge_frames.append(w)
        add_resize_edges()
        self.root.bind('<B1-Motion>', self.do_resize)
        self.root.bind('<ButtonRelease-1>', self.stop_resize)
        self.root.bind('<Configure>', self.on_resize)
        self._poll_resize_edges()
        self.refresh_todos()
        self.root.update_idletasks()
        self._adjust_fonts(self.root.winfo_width())
    def _text_pixel_size(self, txt, size=100):
        """按真实字体度量，返回基准字号下文本的像素 (宽, 高)。"""
        try:
            self._font_probe.configure(size=size)
            w = self._font_probe.measure(txt)
            h = self._font_probe.metrics('ascent') + self._font_probe.metrics('descent')
            return (max(1, w), max(1, h))
        except Exception:
            weight = sum((2 if ord(c) > 127 else 1 for c in txt)) or 8
            return (max(1, int(weight * size * 0.6)), max(1, size))
    def _fit_size(self, txt, avail_w, avail_h, pad=2, cap=600):
        """算出能让文本尽量铺满 avail_w x avail_h 的字号。"""
        ref_w, ref_h = self._text_pixel_size(txt, 100)
        aw = max(1, avail_w - pad * 2)
        ah = max(1, avail_h - pad * 2)
        size = min(aw * 100.0 / ref_w, ah * 100.0 / ref_h)
        return max(1, min(cap, int(size)))
    def _mini_pad(self):
        """极简窗口文字四周的留白（每边像素）。\n\n        需覆盖主容器 1px 边框 + Label 默认 bd=2/padx=1（极简下已清零，\n        仍留少量余量），避免数字左右两端被切掉。\n        """
        return 5
    def _text_ratio(self, txt):
        """当前文本在基准字号下的 高/宽 比例。"""
        ref_w, ref_h = self._text_pixel_size(txt, 100)
        return float(ref_h) / float(ref_w)
    def _mini_geo_for_size(self, txt, size):
        """按字号算极简窗口应是的 (宽, 高)，让字面几乎贴边、两端不被裁。"""
        ref_w, ref_h = self._text_pixel_size(txt, 100)
        pad = self._mini_pad()
        w = max(40, int(math.ceil(ref_w * size / 100.0)) + pad * 2)
        h = max(16, int(math.ceil(ref_h * size / 100.0)) + pad * 2)
        return (w, h)
    def _font_for_width(self, txt, w):
        """极简模式下，给定窗口宽度时能贴合字面的字号。"""
        ref_w, _ = self._text_pixel_size(txt, 100)
        pad = self._mini_pad()
        return max(1, min(600, int((w - pad * 2) * 100.0 / ref_w)))
    def _min_window_size(self):
        """极简模式允许缩得很小；普通模式保持可读下限。"""
        if getattr(self, 'mini_mode', False):
            return (60, 24)
        else:
            return (160, 120)
    _TIME_SIDE_INSET = 40
    def _adjust_fonts(self, w=None):
        txt = self.time_lbl.cget('text') or '00:00:00'
        if w is None:
            w = self.root.winfo_width()
        if getattr(self, 'mini_mode', False):
            size = getattr(self, '_mini_font_size', 38)
        else:
            avail_w = max(40, w - self._TIME_SIDE_INSET)
            ref_w, ref_h = self._text_pixel_size(txt, 100)
            size_w = avail_w * 100.0 / max(1, ref_w)
            avail_h = max(24, int(self.root.winfo_height() * 0.42))
            size_h = avail_h * 100.0 / max(1, ref_h)
            size = int(min(size_w, size_h) * 0.97)
            COMFORT = 14
            if size < COMFORT:
                need_w = int(ref_w * COMFORT / 100.0) + self._TIME_SIDE_INSET + 8
                screen_w = self.root.winfo_screenwidth()
                target_w = min(need_w, screen_w)
                if target_w > w:
                    x = self.root.winfo_x()
                    y = self.root.winfo_y()
                    self.root.geometry('%dx%d+%d+%d' % (target_w, self.root.winfo_height(), x, y))
                    w = target_w
                    avail_w = max(40, w - self._TIME_SIDE_INSET)
                    size_w = avail_w * 100.0 / max(1, ref_w)
                    size = int(min(size_w, size_h) * 0.97)
            size = max(4, min(38, size))
            self._normal_font_size = size
        if getattr(self, '_cur_font_size', (-1)) == size:
            if not getattr(self, 'mini_mode', False) and getattr(self, '_sub_full_text', None) is not None:
                self._set_sub_text(self._sub_full_text)
            return
        else:
            self._cur_font_size = size
            self.time_lbl.configure(font=('Consolas', size, 'bold'))
            try:
                self.curr_time_lbl.configure(font=('Microsoft YaHei UI', max(8, int(round(size * 0.36))), 'bold'))
                self.sub_lbl.configure(font=('Microsoft YaHei UI', max(8, int(round(size * 0.32))), 'bold'))
            except Exception:
                pass
            if not getattr(self, 'mini_mode', False) and getattr(self, '_sub_full_text', None) is not None:
                self._set_sub_text(self._sub_full_text)
            self._restyle_todos()
            self._refresh_sharp_time()
    def _set_sub_text(self, text):
        text = '' if text is None else str(text)
        self._sub_full_text = text
        if not text:
            if self.sub_lbl.cget('text') != '':
                self.sub_lbl.configure(text='')
            return
        try:
            sf_w = self.sub_frame.winfo_width()
        except Exception:
            sf_w = 0
        if sf_w <= 1:
            if self.sub_lbl.cget('text') != text:
                self.sub_lbl.configure(text=text)
            return
        try:
            sub_f = tkfont.Font(root=self.root, font=self.sub_lbl.cget('font'))
            curr_txt = str(self.curr_time_lbl.cget('text') or '')
            if curr_txt:
                curr_f = tkfont.Font(root=self.root, font=self.curr_time_lbl.cget('font'))
                curr_w = curr_f.measure(curr_txt) + 6
            else:
                curr_w = 0
            avail = sf_w - curr_w - 10
            if avail <= 0:
                disp = ''
            elif sub_f.measure(text) <= avail:
                disp = text
            else:
                ell = '...'
                ell_w = sub_f.measure(ell)
                if ell_w >= avail:
                    disp = ''
                else:
                    lo, hi = 0, len(text)
                    while lo < hi:
                        mid = (lo + hi + 1) // 2
                        if sub_f.measure(text[:mid]) + ell_w <= avail:
                            lo = mid
                        else:
                            hi = mid - 1
                    disp = (text[:lo].rstrip() + ell) if lo > 0 else ell
        except Exception:
            disp = text
        if self.sub_lbl.cget('text') != disp:
            self.sub_lbl.configure(text=disp)
    def _scale_of(self, size):
        """相对基准字号（38）的缩放系数。"""
        size = size if size and size > 0 else 38
        return max(0.42, min(1.0, float(size) / 38.0))
    def _todo_sizes(self):
        """(待办正文字号, 删除×字号, 添加按钮字号)。"""
        k = self._scale_of(getattr(self, '_cur_font_size', 38))
        item = max(9, min(13, int(round(13 * k))))
        side = max(9, min(12, int(round(12 * k))))
        add = max(9, min(11, int(round(11 * k))))
        return (item, side, add)
    def _restyle_todos(self):
        """窗口缩放后只改字号，不重建控件（避免拖动时闪烁）。"""
        item, side, add = self._todo_sizes()
        try:
            self.btn_add.configure(font=('Microsoft YaHei UI', add, 'bold'))
        except Exception:
            pass
        self._update_reminder_btn()
        try:
            rows = self.todo_box.winfo_children()
        except Exception:
            return None
        for row in rows:
            try:
                kids = row.winfo_children()
            except Exception:
                continue
            if not kids:
                try:
                    row.configure(font=('Microsoft YaHei UI', item, 'bold'))
                except Exception:
                    pass
            else:
                for ch in kids:
                    try:
                        t = str(ch.cget('text') or '')
                    except Exception:
                        continue
                    if not t.strip():
                        continue
                    else:
                        if t.strip() == '×':
                            try:
                                ch.configure(font=('Microsoft YaHei UI', side, 'bold'))
                            except Exception:
                                pass
                        else:
                            over = 'overstrike' in str(ch.cget('font'))
                            spec = ('Microsoft YaHei UI', item, 'bold', 'overstrike') if over else ('Microsoft YaHei UI', item, 'bold')
                            try:
                                ch.configure(font=spec)
                            except Exception:
                                pass
        self._sync_text_layer()
    def _init_bigtext_layer(self):
        """创建一个覆盖整窗的分层窗口，透明主题下用它渲染窗口内的**所有**文字。\n\n        色键(-transparentcolor)只能做二值抠色：GDI/ClearType 的抗锯齿中间像素\n        抠不干净，必然留下彩色或发暗的毛边（就是用户看到的「模糊/锯齿/颜色不对」）。\n        这里改用 WS_EX_LAYERED + UpdateLayeredWindow 提交带每像素 alpha 的位图，\n        边缘是真正的半透明过渡，无描边、无锯齿，也不受 ClearType 次像素染色影响。\n        窗口设 WS_EX_TRANSPARENT 鼠标穿透，不影响按钮点击、拖拽和边缘缩放。\n        """
        if not _PIL_OK or not _u32 or (not _update_layered_window):
            return None
        else:
            try:
                win = tk.Toplevel(self.root)
                win.overrideredirect(True)
                win.geometry('1x1+0+0')
                win.update()
                hwnd = int(win.frame(), 16)
                ex = _u32.GetWindowLongW(hwnd, _GWL_EXSTYLE)
                _u32.SetWindowLongW(hwnd, _GWL_EXSTYLE, ex | _WS_EX_LAYERED | _WS_EX_TRANSPARENT | _WS_EX_NOACTIVATE | _WS_EX_TOOLWINDOW)
                self._layer_win, self._layer_hwnd = (win, hwnd)
                self._layer_key = None
                self._sync_text_layer()
                self._poll_bigtext_layer()
            except Exception:
                self._layer_win = None
                self._layer_hwnd = None
    def _hide_bigtext_layer(self):
        """用一张全透明 1x1 图把分层窗口隐藏（不改 WS_VISIBLE，避免分层失效）。"""
        if not self._layer_hwnd:
            return
        else:
            try:
                img = _PILImage.new('RGBA', (1, 1), (0, 0, 0, 0))
                _update_layered_window(self._layer_hwnd, img, 0, 0)
                self._layer_img = img
                self._layer_key = ('hidden',)
            except Exception:
                return None
    def _poll_bigtext_layer(self):
        """轮询文字内容/颜色/位置/主题变化，变化时才重绘分层图。覆盖移动、缩放、\n        极简切换、主题切换、勾选待办、每秒跳字等所有场景，无需逐个方法挂钩。"""
        try:
            self._update_bigtext_layer()
        except Exception:
            pass
        try:
            self._layer_poll_job = self.root.after(20, self._poll_bigtext_layer)
        except Exception:
            return None
    def _px_per_pt(self):
        """Tk 字号（磅）→ 像素 的换算系数。DPI 感知后该值随显示缩放变化。"""
        try:
            return float(self.root.tk.call('tk', 'scaling'))
        except Exception:
            return 1.3333333333333333
    def _font_spec(self, widget):
        """解析控件字体，返回 (family, 像素字号, 是否粗体, 是否删除线)。"""
        try:
            spec = str(widget.cget('font'))
        except Exception:
            return ('Microsoft YaHei UI', 15, True, 0)
        got = self._font_specs.get(spec)
        if got:
            return got
        else:
            try:
                a = tkfont.Font(root=self.root, font=spec).actual()
                size = int(a.get('size', 12))
                px = -size if size < 0 else int(round(size * self._px_per_pt()))
                got = (str(a.get('family', '')), max(1, px), str(a.get('weight', 'normal')) == 'bold', 1 if a.get('overstrike') in [1, '1', True] else 0)
            except Exception:
                got = ('Microsoft YaHei UI', 15, True, 0)
            if len(self._font_specs) > 200:
                self._font_specs.clear()
            self._font_specs[spec] = got
            return got
    def _pil_font(self, family, bold, px):
        key = (family.lower(), bool(bold), int(px))
        f = self._pil_fonts.get(key)
        if f is not None:
            return f
        else:
            path, idx = _ttf_spec(family, bold)
            try:
                f = _PILImageFont.truetype(path, max(1, int(px)), index=idx)
            except Exception:
                try:
                    f = _PILImageFont.truetype(_CONSOLA_BOLD, max(1, int(px)))
                except Exception:
                    return
            if len(self._pil_fonts) > 40:
                self._pil_fonts.clear()
            self._pil_fonts[key] = f
            return f
    def _iter_labels(self, parent):
        try:
            children = parent.winfo_children()
        except Exception:
            return None
        for c in children:
            try:
                if c.winfo_class() == 'Label':
                    yield c
            except Exception:
                pass
            for g in self._iter_labels(c):
                yield g
    def _restore_native_text(self):
        """离开透明主题时，把被抠成键色的原生文字恢复成真实颜色。"""
        for path, fg in list(self._tx_fg.items()):
            try:
                w = self.root.nametowidget(path)
                if str(w.cget('fg')).lower() == TRANS_KEY:
                    w.configure(fg=fg)
            except Exception:
                continue
        self._tx_fg.clear()
    def _collect_text_items(self):
        """收集主窗口内所有可见标签：文字、颜色、字体、矩形（相对窗口左上角）。"""
        ox, oy = self.root.winfo_rootx(), self.root.winfo_rooty()
        items = []
        for lbl in self._iter_labels(self.main):
            try:
                if not lbl.winfo_ismapped():
                    continue
                text = lbl.cget('text')
            except Exception:
                continue
            text = '' if text is None else str(text)
            if not text.strip():
                continue
            path = str(lbl)
            try:
                fg = str(lbl.cget('fg'))
            except Exception:
                fg = self.theme.get('fg', '#ffffff')
            if fg.lower() == TRANS_KEY:
                fg = self._tx_fg.get(path, self.theme.get('fg', '#ffffff'))
            else:
                self._tx_fg[path] = fg
                try:
                    lbl.configure(fg=TRANS_KEY)
                except Exception:
                    pass
            fam, px, bold, over = self._font_spec(lbl)

            def _num(name, alt=None):
                for n in (name,) if alt is None else (name, alt):
                    try:
                        return int(float(lbl.cget(n) or 0))
                    except Exception:
                        continue
                return 0

            bd = _num('borderwidth', 'bd') + _num('highlightthickness')
            ins_x = bd + _num('padx')
            ins_y = bd + _num('pady')
            try:
                x = lbl.winfo_rootx() - ox + ins_x
                y = lbl.winfo_rooty() - oy + ins_y
                w = lbl.winfo_width() - 2 * ins_x
                h = lbl.winfo_height() - 2 * ins_y
            except Exception:
                continue
            if w <= 0 or h <= 0:
                continue
            try:
                anchor = str(lbl.cget('anchor') or 'center')
            except Exception:
                anchor = 'center'
            items.append((text, fg, fam, px, bold, over, x, y, w, h, anchor))
        return items
    def _render_text_layer(self, items, W, H):
        img = _PILImage.new('RGBA', (W, H), (0, 0, 0, 0))
        d = _PILImageDraw.Draw(img)
        for text, fg, fam, px, bold, over, x, y, w, h, anchor in items:
            font = self._pil_font(fam, bold, px)
            if font is None:
                continue
            else:
                lines = text.split('\n')
                try:
                    asc, desc = font.getmetrics()
                except Exception:
                    asc, desc = (px, 0)
                lh = max(1, asc + desc)
                total = lh * len(lines)
                ha, va = _ANCHORS.get(anchor, ('m', 'm'))
                tx = x if ha == 'l' else x + w if ha == 'r' else x + w / 2.0
                ty = y if va == 'a' else y + h - total if va == 'd' else y + (h - total) / 2.0
                base_anchor = {'l': 'ls', 'm': 'ms', 'r': 'rs'}[ha]
                for i, ln in enumerate(lines):
                    by = ty + i * lh + asc
                    d.text((tx, by), ln, font=font, fill=fg, anchor=base_anchor)
                    if over:
                        tw = d.textlength(ln, font=font)
                        x0 = tx if ha == 'l' else tx - tw if ha == 'r' else tx - tw / 2.0
                        yy = by - asc * 0.32
                        d.line([(x0, yy), (x0 + tw, yy)], fill=fg, width=max(1, px // 14))
        return img
    def _reminder_icon_px(self):
        _, _, add_pt = self._todo_sizes()
        return max(16, min(24, int(round(add_pt * self._px_per_pt() * 1.18))))
    def _reminder_progress_ratio(self):
        if not self.cfg.get('reminder_enabled', False) or self._rem_end_ts is None:
            return 0.0
        total = max(60, int(self.cfg.get('reminder_minutes', 60)) * 60)
        rem = max(0.0, self._rem_end_ts - time.time())
        return max(0.0, min(1.0, rem / float(total)))
    def _collect_hourglass_spec(self):
        btn = getattr(self, 'btn_reminder', None)
        if not btn or not _PIL_OK:
            return None
        try:
            if not btn.winfo_ismapped():
                return None
            ox, oy = self.root.winfo_rootx(), self.root.winfo_rooty()
            bx = btn.winfo_rootx() - ox
            by = btn.winfo_rooty() - oy
            bw = btn.winfo_width()
            bh = btn.winfo_height()
        except Exception:
            return None
        if bw <= 1 or bh <= 1:
            return None
        px = self._reminder_icon_px()
        hx = bx + (bw - px) // 2
        hy = by + (bh - px) // 2
        running = bool(self.cfg.get('reminder_enabled', False))
        color = _reminder_state_color(running, self.theme.get('bg', '#000000'), is_trans=True)
        step = int(round(self._reminder_progress_ratio() * 20)) if running else 0
        return (hx, hy, px, color, step, running)
    def _hover_border_state(self, rx, ry, W, H):
        pos = _cursor_pos()
        mode = getattr(self, '_poll_mode', None)
        if pos is None and mode not in ('move', 'resize'):
            return (False, False)
        show_border = mode in ('move', 'resize')
        if not show_border and pos is not None:
            px, py = pos
            show_border = (rx - 10 <= px <= rx + W + 10 and ry - 10 <= py <= ry + H + 10)
        if not show_border:
            return (False, False)
        on_edge = (mode == 'resize') or (pos is not None and self._edge_dir_from_point(pos[0], pos[1]) is not None)
        return (True, on_edge)
    def _update_bigtext_layer(self):
        if not self._layer_hwnd or getattr(self, '_layer_broken', False):
            return
        is_trans = is_transparent_theme(self.cfg.get('theme_name'))
        if not is_trans:
            if self._layer_key != ('hidden',):
                self._restore_native_text()
                self._hide_bigtext_layer()
            return
        try:
            if self.root.state() != 'normal':
                return
        except Exception:
            pass
        try:
            if self.root.grab_current() is not None:
                if self._layer_key != ('hidden',):
                    self._hide_bigtext_layer()
                return
        except Exception:
            pass
        rx, ry = self.root.winfo_rootx(), self.root.winfo_rooty()
        W, H = self.root.winfo_width(), self.root.winfo_height()
        if W <= 1 or H <= 1:
            return
        items = self._collect_text_items()
        hg_spec = self._collect_hourglass_spec()
        hover_state = self._hover_border_state(rx, ry, W, H)
        topmost = bool(self.cfg.get('topmost', True))
        sig = (W, H, rx, ry, topmost, hg_spec, hover_state) + tuple(items)
        if sig == self._layer_key:
            return
        self._layer_key = sig
        try:
            img = self._render_text_layer(items, W, H)
            if hg_spec is not None:
                hx, hy, px, color, step, running = hg_spec
                hg = _draw_hourglass_rgba(px, color, step / 20.0, running)
                if hg is not None:
                    x0 = max(0, int(hx))
                    y0 = max(0, int(hy))
                    x1 = min(W, int(hx) + hg.width)
                    y1 = min(H, int(hy) + hg.height)
                    if x1 > x0 and y1 > y0:
                        sub = hg.crop((x0 - int(hx), y0 - int(hy), x1 - int(hx), y1 - int(hy)))
                        img.alpha_composite(sub, (x0, y0))
            if hover_state[0] and W > 2 and H > 2:
                fg_hex = str(self.theme.get('fg', '#FFFFFF')).lstrip('#')
                if len(fg_hex) == 6:
                    try:
                        r, g, b = int(fg_hex[0:2], 16), int(fg_hex[2:4], 16), int(fg_hex[4:6], 16)
                    except Exception:
                        r, g, b = 255, 255, 255
                else:
                    r, g, b = 255, 255, 255
                alpha = 110 if hover_state[1] else 55
                bd = _PILImageDraw.Draw(img)
                try:
                    bd.rounded_rectangle((0, 0, W - 1, H - 1), radius=6, outline=(r, g, b, alpha), width=1)
                except Exception:
                    bd.rectangle((0, 0, W - 1, H - 1), outline=(r, g, b, alpha), width=1)
            if not _update_layered_window(self._layer_hwnd, img, rx, ry):
                self._layer_broken = True
                self._restore_native_text()
                return
            self._layer_img = img
            if getattr(self, '_layer_topmost', None) != topmost:
                self._layer_topmost = topmost
                self._layer_win.attributes('-topmost', topmost)
                return
            return
        except Exception:
            return
    def _sync_text_layer(self):
        """立即重绘覆盖层（换主题/改待办后立刻生效，避免闪一下原生文字）。"""
        try:
            self._layer_key = None
            self._update_bigtext_layer()
        except Exception:
            return None
    def _refresh_sharp_time(self):
        """兼容原有调用点：让文字覆盖层在下一次轮询重绘。"""
        self._layer_key = None
    def _apply_theme(self):
        t = self.theme
        is_trans = is_transparent_theme(self.cfg.get('theme_name'))
        key = TRANS_KEY
        if is_trans:
            self.root.attributes('-transparentcolor', key)
            self.root.attributes('-alpha', 1.0)
            self.root.configure(bg=key)
            self.main.configure(bg=key, highlightthickness=0)
        else:
            try:
                self.root.attributes('-transparentcolor', '')
            except Exception:
                pass
            self.root.attributes('-alpha', max(0.1, min(1.0, float(self.cfg.get('alpha', 0.95)))))
            self.root.configure(bg=t['bg'])
            self.main.configure(bg=t['bg'], highlightbackground=t['line'], highlightcolor=t['line'])
        for child in self.main.winfo_children():
            try:
                child.configure(bg=key if is_trans else t['bg'])
            except Exception:
                continue
        bg_c = key if is_trans else t['bg']
        self.drag_bar.configure(bg=bg_c)
        self.drag_indicator.configure(bg=bg_c, fg=t['sub'])
        ta = 1.0 if is_trans else self.cfg.get('text_alpha', 1.0)
        bg_for_mix = key if is_trans else t['bg']
        fg_c = trans_color(t['fg'], bg_for_mix, ta)
        sub_c = trans_color(t['sub'], bg_for_mix, ta)
        acc_c = trans_color(t['accent'], bg_for_mix, ta)
        self.time_lbl.configure(bg=key if is_trans else t['bg'], fg=t['fg'])
        self.sub_lbl.configure(bg=key if is_trans else t['bg'], fg=sub_c)
        self.sub_lbl.master.configure(bg=key if is_trans else t['bg'])
        self.curr_time_lbl.configure(bg=key if is_trans else t['bg'], fg=acc_c)
        self.btn_mini.configure(bg=key if is_trans else t['bg'], fg=sub_c)
        for b in [self.btn_close, self.btn_set, self.btn_theme]:
            b.configure(bg=key if is_trans else t['bg'], fg=sub_c)
        self.btn_pin.configure(bg=key if is_trans else t['bg'], fg=acc_c if self.cfg.get('topmost') else sub_c)
        self.btn_clock.configure(bg=key if is_trans else t['bg'])
        self.btn_add.configure(bg=key if is_trans else t['bg'], fg=acc_c, borderwidth=0, highlightthickness=0)
        self.bottom_bar.configure(bg=key if is_trans else t['bg'])
        self.btn_reminder.configure(bg=key if is_trans else t['bg'])
        self._rem_photo_key = None
        self._update_reminder_btn()
        for f in getattr(self, '_edge_frames', []):
            f.configure(bg=key if is_trans else t['bg'])
        self._refresh_sharp_time()
        self._update_clock_btn()
        self.refresh_todos()
        self._sync_text_layer()
    def toggle_mini(self):
        self.mini_mode = not getattr(self, 'mini_mode', False)
        if self.mini_mode:
            self._saved_geo = (self.root.winfo_width(), self.root.winfo_height(), self.root.winfo_x(), self.root.winfo_y())
            self.drag_bar.pack_forget()
            self.bar.pack_forget()
            self.sub_frame.pack_forget()
            self.todo_frame.pack_forget()
            self.time_container.pack_configure(fill='both', expand=True, padx=0, pady=0)
            self.time_lbl.configure(bd=0, padx=0, pady=0, highlightthickness=0)
            self.main.configure(highlightthickness=0)
            self.time_lbl.pack_configure(side='top', expand=True, fill='both', anchor='center')
            txt = self.time_lbl.cget('text') or '00:00:00'
            base_size = getattr(self, '_normal_font_size', 38)
            self._mini_font_size = base_size
            mw, mh = self._mini_geo_for_size(txt, base_size)
            saved_w = int(self.cfg.get('mini_width') or 0)
            if saved_w >= 40:
                self._mini_font_size = self._font_for_width(txt, saved_w)
                mw, mh = self._mini_geo_for_size(txt, self._mini_font_size)
            mx, my = (self.cfg.get('mini_x'), self.cfg.get('mini_y'))
            if mx is None or my is None:
                mx, my = (self.root.winfo_x(), self.root.winfo_y())
            self.root.geometry(f'{mw}x{mh}+{int(mx)}+{int(my)}')
            self._cur_font_size = (-1)
            self._bind_double(self.time_lbl, self.toggle_mini)
            self.show_toast('双击大字可恢复界面')
        else:
            self.drag_bar.pack(fill='x', side='top', before=self.time_container)
            self.bar.pack(fill='x', padx=15, pady=(0, 0), before=self.time_container)
            self.sub_frame.pack(fill='x', padx=15, pady=(2, 0), before=self.time_container)
            self.todo_frame.pack(fill='both', expand=True, padx=12, pady=(2, 8))
            self.time_container.pack_configure(fill='x', expand=False, padx=15, pady=(2, 0))
            self.time_lbl.configure(bd=2, padx=1, pady=1)
            if not is_transparent_theme(self.cfg.get('theme_name')):
                self.main.configure(highlightthickness=1)
            self.time_lbl.pack_configure(side='top', fill='x', expand=True, anchor='center')
            if hasattr(self, '_saved_geo'):
                w, h, x, y = self._saved_geo
                self.root.geometry(f'{w}x{h}+{x}+{y}')
            self._bind_double(self.time_lbl, self.open_settings)
        self._last_len = 0
        self._adjust_fonts(self.root.winfo_width())
        self.root.after(100, lambda: self._adjust_fonts(self.root.winfo_width()))
    def show_toast(self, msg):
        top = tk.Toplevel(self.root)
        top.overrideredirect(True)
        top.attributes('-topmost', True)
        top.attributes('-alpha', 0.85)
        top.configure(bg='#333333')
        lbl = tk.Label(top, text=msg, bg='#333333', fg='#ffffff', font=('Microsoft YaHei UI', 10), padx=15, pady=8)
        lbl.pack()
        self.root.update_idletasks()
        w = top.winfo_reqwidth()
        h = top.winfo_reqheight()
        x = self.root.winfo_x() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - h) // 2
        top.geometry(f'+{x}+{y}')
        self.root.after(2000, top.destroy)
    def _update_reminder_btn(self):
        btn = getattr(self, 'btn_reminder', None)
        if not btn:
            return
        is_trans = is_transparent_theme(self.cfg.get('theme_name'))
        bg_c = TRANS_KEY if is_trans else self.theme['bg']
        running = bool(self.cfg.get('reminder_enabled', False))
        color = _reminder_state_color(running, bg_c, is_trans=is_trans)
        px = self._reminder_icon_px()
        step = int(round(self._reminder_progress_ratio() * 20)) if running else 0
        if not _PIL_OK:
            btn.configure(text='⧗', fg=color, bg=bg_c, font=('Segoe UI Symbol', max(10, int(px * 0.75)), 'bold'))
            return
        cache_key = (is_trans, bg_c, running, color, px, 0 if is_trans else step)
        if cache_key == getattr(self, '_rem_photo_key', None) and self._rem_photo is not None:
            return
        self._rem_photo_key = cache_key
        if is_trans:
            placeholder = _PILImage.new('RGB', (px, px), (0, 0, 0))
            self._rem_photo = _PILImageTk.PhotoImage(placeholder)
            btn.configure(image=self._rem_photo, text='', bg=TRANS_KEY)
            self._refresh_sharp_time()
        else:
            c = bg_c.lstrip('#')
            bg_rgba = (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)
            base = _PILImage.new('RGBA', (px, px), bg_rgba)
            hg = _draw_hourglass_rgba(px, color, step / 20.0, running)
            if hg is not None:
                base.alpha_composite(hg, (0, 0))
            self._rem_photo = _PILImageTk.PhotoImage(base.convert('RGB'))
            btn.configure(image=self._rem_photo, text='', bg=bg_c)
    def _on_reminder_btn_click(self, _e=None):
        self._hide_reminder_tip()
        now = time.time()
        if now - getattr(self, '_rem_last_dbl_ts', 0.0) < 0.35:
            return 'break'
        if self._rem_click_job is not None:
            try:
                self.root.after_cancel(self._rem_click_job)
            except Exception:
                pass
            self._rem_click_job = None
            self._on_reminder_btn_double()
            return 'break'
        self._rem_click_job = self.root.after(260, self._do_reminder_single_click)
        return 'break'
    def _on_reminder_btn_double(self, _e=None):
        self._hide_reminder_tip()
        if self._rem_click_job is not None:
            try:
                self.root.after_cancel(self._rem_click_job)
            except Exception:
                pass
            self._rem_click_job = None
        now = time.time()
        if now - getattr(self, '_rem_last_dbl_ts', 0.0) < 0.30:
            return 'break'
        self._rem_last_dbl_ts = now
        self.toggle_reminder()
        return 'break'
    def _do_reminder_single_click(self):
        self._rem_click_job = None
        if time.time() - getattr(self, '_rem_last_dbl_ts', 0.0) < 0.35:
            return
        self.reset_reminder()
    def toggle_reminder(self):
        on = not bool(self.cfg.get('reminder_enabled', False))
        self.cfg['reminder_enabled'] = on
        mins = max(1, int(self.cfg.get('reminder_minutes', 60)))
        if on:
            self._rem_end_ts = time.time() + mins * 60
            self._close_reminder_popup()
            self.show_toast(self.T('rem_on_toast') % mins)
        else:
            self._rem_end_ts = None
            self._close_reminder_popup()
            self.show_toast(self.T('rem_off_toast'))
        save_cfg(self.cfg)
        self._rem_photo_key = None
        self._update_reminder_btn()
        self._sync_text_layer()
    def reset_reminder(self):
        if not self.cfg.get('reminder_enabled', False):
            self.show_toast(self.T('rem_disabled_hint'))
            return
        mins = max(1, int(self.cfg.get('reminder_minutes', 60)))
        self._rem_end_ts = time.time() + mins * 60
        self._close_reminder_popup()
        self._rem_photo_key = None
        self._update_reminder_btn()
        self._sync_text_layer()
        self.show_toast(self.T('rem_reset_toast') % mins)
    def _check_reminder(self):
        if not self.cfg.get('reminder_enabled', False):
            return
        if self._rem_popup is not None:
            try:
                if self._rem_popup.winfo_exists():
                    return
            except Exception:
                pass
            self._rem_popup = None
        mins = max(1, int(self.cfg.get('reminder_minutes', 60)))
        if self._rem_end_ts is None:
            self._rem_end_ts = time.time() + mins * 60
        rem = self._rem_end_ts - time.time()
        self._update_reminder_btn()
        if getattr(self, '_rem_tip_win', None) is not None:
            self._refresh_reminder_tip_text()
        if rem <= 0:
            self._show_reminder_popup()
    def _close_reminder_popup(self):
        pop = getattr(self, '_rem_popup', None)
        self._rem_popup = None
        if pop is not None:
            try:
                if pop.winfo_exists():
                    pop.destroy()
            except Exception:
                pass
    def _show_reminder_popup(self):
        if self._rem_popup is not None:
            try:
                if self._rem_popup.winfo_exists():
                    self._rem_popup.lift()
                    return
            except Exception:
                pass
        t = self._dialog_theme()
        pop = tk.Toplevel(self.root)
        self._rem_popup = pop
        pop.title(self.T('rem_title'))
        pop.configure(bg=t['bg'])
        pop.attributes('-topmost', True)
        pop.resizable(False, False)
        try:
            self.root.bell()
        except Exception:
            pass
        msg = (self.cfg.get('reminder_text') or '').strip() or self.T('rem_default_msg')
        body = tk.Frame(pop, bg=t['bg'], padx=24, pady=18)
        body.pack(fill='both', expand=True)
        hdr = tk.Frame(body, bg=t['bg'])
        hdr.pack(pady=(0, 10))
        if _PIL_OK:
            c = t['bg'].lstrip('#')
            base = _PILImage.new('RGBA', (28, 28), (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255))
            hg = _draw_hourglass_rgba(28, _reminder_state_color(True, t['bg'], False), 0.05, True)
            if hg is not None:
                base.alpha_composite(hg, (0, 0))
            pop._icon_ref = _PILImageTk.PhotoImage(base.convert('RGB'))
            tk.Label(hdr, image=pop._icon_ref, bg=t['bg']).pack(side='left', padx=(0, 8))
        tk.Label(hdr, text=self.T('rem_title'), bg=t['bg'], fg=t['accent'], font=('Microsoft YaHei UI', 12, 'bold')).pack(side='left')
        tk.Label(body, text=msg, bg=t['bg'], fg=t['fg'], font=('Microsoft YaHei UI', 12), wraplength=320, justify='center').pack(pady=(4, 16))
        def start_next(_=None):
            self._close_reminder_popup()
            if self.cfg.get('reminder_enabled', False):
                mins = max(1, int(self.cfg.get('reminder_minutes', 60)))
                self._rem_end_ts = time.time() + mins * 60
                self._rem_photo_key = None
                self._update_reminder_btn()
                self._sync_text_layer()
        def turn_off():
            self.cfg['reminder_enabled'] = False
            self._rem_end_ts = None
            save_cfg(self.cfg)
            self._close_reminder_popup()
            self._rem_photo_key = None
            self._update_reminder_btn()
            self._sync_text_layer()
            self.show_toast(self.T('rem_off_toast'))
        bf = tk.Frame(body, bg=t['bg'])
        bf.pack()
        tk.Button(bf, text=self.T('rem_ok'), font=('Microsoft YaHei UI', 10, 'bold'), padx=12, pady=3, command=start_next).pack(side='left', padx=6)
        tk.Button(bf, text=self.T('rem_turn_off'), font=('Microsoft YaHei UI', 9), padx=8, pady=3, command=turn_off).pack(side='left', padx=6)
        pop.protocol('WM_DELETE_WINDOW', start_next)
        pop.bind('<Return>', start_next)
        pop.bind('<Escape>', start_next)
        pop.update_idletasks()
        pw = max(300, pop.winfo_reqwidth())
        ph = max(150, pop.winfo_reqheight())
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        px = max(20, (sw - pw) // 2)
        py = max(20, (sh - ph) // 3)
        pop.geometry(f'{pw}x{ph}+{px}+{py}')
        try:
            pop.lift()
            pop.focus_force()
        except Exception:
            pass
    def _format_reminder_left(self):
        if not self.cfg.get('reminder_enabled', False) or self._rem_end_ts is None:
            return '00:00'
        secs = max(0, int(math.ceil(self._rem_end_ts - time.time())))
        h, rem = divmod(secs, 3600)
        m, s = divmod(rem, 60)
        return ('%d:%02d:%02d' % (h, m, s)) if h > 0 else ('%02d:%02d' % (m, s))
    def _reminder_tip_str(self):
        if self.cfg.get('reminder_enabled', False):
            return self.T('rem_tip_on') % self._format_reminder_left()
        return self.T('rem_tip_off')
    def _on_reminder_enter(self, _e=None):
        self._rem_hovering = True
        if self._rem_tip_job is None and self._rem_tip_win is None:
            self._rem_tip_job = self.root.after(350, self._show_reminder_tip)
    def _on_reminder_leave(self, _e=None):
        self._rem_hovering = False
        self._hide_reminder_tip()
    def _poll_transparent_hover(self):
        if not is_transparent_theme(self.cfg.get('theme_name')) or not _cursor_pos:
            return
        btn = getattr(self, 'btn_reminder', None)
        if not btn or not btn.winfo_ismapped():
            if self._rem_hovering:
                self._on_reminder_leave()
            return
        px, py = _cursor_pos()
        bx, by = btn.winfo_rootx(), btn.winfo_rooty()
        inside = (bx <= px <= bx + btn.winfo_width() and by <= py <= by + btn.winfo_height())
        if inside and not self._rem_hovering:
            self._on_reminder_enter()
        elif not inside and self._rem_hovering:
            self._on_reminder_leave()
    def _show_reminder_tip(self):
        self._rem_tip_job = None
        btn = getattr(self, 'btn_reminder', None)
        if not self._rem_hovering or not btn or not btn.winfo_ismapped():
            return
        self._hide_reminder_tip(keep_hover=True)
        tip = tk.Toplevel(self.root)
        tip.overrideredirect(True)
        tip.attributes('-topmost', True)
        tip.attributes('-alpha', 0.92)
        tip.configure(bg='#262626')
        lbl = tk.Label(tip, text=self._reminder_tip_str(), bg='#262626', fg='#f5f5f5', font=('Microsoft YaHei UI', 9), padx=10, pady=5, justify='left')
        lbl.pack()
        tip._lbl = lbl
        tip.update_idletasks()
        tw, th = tip.winfo_reqwidth(), tip.winfo_reqheight()
        sw = self.root.winfo_screenwidth()
        bx = btn.winfo_rootx() + btn.winfo_width() - tw
        by = btn.winfo_rooty() - th - 6
        if by < 4:
            by = btn.winfo_rooty() + btn.winfo_height() + 6
        if bx < 4:
            bx = 4
        elif bx < sw and bx + tw > sw - 4:
            bx = sw - tw - 4
        tip.geometry(f'+{int(bx)}+{int(by)}')
        self._rem_tip_win = tip
    def _refresh_reminder_tip_text(self):
        tip = getattr(self, '_rem_tip_win', None)
        if tip is not None and hasattr(tip, '_lbl'):
            try:
                tip._lbl.configure(text=self._reminder_tip_str())
            except Exception:
                pass
    def _hide_reminder_tip(self, keep_hover=False):
        if not keep_hover:
            self._rem_hovering = False
        if self._rem_tip_job is not None:
            try:
                self.root.after_cancel(self._rem_tip_job)
            except Exception:
                pass
            self._rem_tip_job = None
        if self._rem_tip_win is not None:
            try:
                self._rem_tip_win.destroy()
            except Exception:
                pass
            self._rem_tip_win = None
    def _tick(self):
        self._check_reminder()
        now = datetime.datetime.now()
        if self.cfg.get('show_clock', False):
            clock_text = now.strftime('%H:%M:%S')
            try:
                weekdays = {'zh': ('星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'), 'en': ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'), 'fr': ('Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam', 'Dim')}
                wd = weekdays.get(self.lang, weekdays['zh'])[(int(now.strftime('%w')) + 6) % 7]
                self.curr_time_lbl.configure(text=wd)
            except Exception:
                pass
            self._set_sub_text(now.strftime('%Y-%m-%d'))
            if self.time_lbl.cget('text') != clock_text:
                self.time_lbl.configure(text=clock_text)
                self._refresh_sharp_time()
                if getattr(self, '_last_len', (-1)) != len(clock_text):
                    self._last_len = len(clock_text)
                    if getattr(self, 'mini_mode', False):
                        size = getattr(self, '_mini_font_size', 38)
                        w, h = self._mini_geo_for_size(clock_text, size)
                        self.root.geometry(f'{w}x{h}+{self.root.winfo_x()}+{self.root.winfo_y()}')
                    self._adjust_fonts(self.root.winfo_width())
            self._job = self.root.after(1000, self._tick)
        else:
            if self.target_dt is None:
                end = now.replace(hour=23, minute=59, second=59, microsecond=0)
                left = end - now
                sub_text = self.T('today')
            else:
                left = self.target_dt - now
                sub_text = self.T('target') + ' ' + self.target_dt.strftime('%Y-%m-%d %H:%M')
            try:
                self.curr_time_lbl.configure(text=f"{self.T('current')} {now.strftime('%H:%M')}")
            except Exception:
                pass
            self._set_sub_text(sub_text)
            secs = int(left.total_seconds())
            neg = secs < 0
            secs = abs(secs)
            d, rem = divmod(secs, 86400)
            h, rem = divmod(rem, 3600)
            m, s = divmod(rem, 60)
            if d > 0:
                txt = '%d%s %02d:%02d:%02d' % (d, self.T('days'), h, m, s)
            else:
                txt = '%02d:%02d:%02d' % (h, m, s)
            prefix = self.T('timeout') + ' ' if neg else ''
            new_text = prefix + txt
            if self.time_lbl.cget('text') != new_text:
                self.time_lbl.configure(text=new_text)
                self._refresh_sharp_time()
                if getattr(self, '_last_len', (-1)) != len(new_text):
                    self._last_len = len(new_text)
                    if getattr(self, 'mini_mode', False):
                        size = getattr(self, '_mini_font_size', 38)
                        w, h = self._mini_geo_for_size(new_text, size)
                        self.root.geometry(f'{w}x{h}+{self.root.winfo_x()}+{self.root.winfo_y()}')
                    self._adjust_fonts(self.root.winfo_width())
            self._job = self.root.after(1000, self._tick)
    def start_move(self, e):
        self._drag_off = (e.x_root - self.root.winfo_x(), e.y_root - self.root.winfo_y())
    def do_move(self, e):
        if getattr(self, '_drag_off', None):
            x = e.x_root - self._drag_off[0]
            y = e.y_root - self._drag_off[1]
            self.root.geometry(f'+{x}+{y}')
    def stop_move(self, e):
        self._drag_off = None
    def _begin_resize(self, direction, abs_x, abs_y):
        self._resize_dir = direction
        self._start_x = abs_x
        self._start_y = abs_y
        self._start_w = self.root.winfo_width()
        self._start_h = self.root.winfo_height()
        self._start_win_x = self.root.winfo_x()
        self._start_win_y = self.root.winfo_y()
    def start_resize(self, e, direction):
        self._begin_resize(direction, e.x_root, e.y_root)
        return 'break'
    def _resize_from_abs(self, abs_x, abs_y):
        if not getattr(self, '_resize_dir', None):
            return
        else:
            dx = abs_x - self._start_x
            dy = abs_y - self._start_y
            new_w, new_h = (self._start_w, self._start_h)
            new_x, new_y = (self._start_win_x, self._start_win_y)
            d = self._resize_dir
            if d in [10, 13, 16]:
                new_w -= dx
                new_x += dx
            if d in [11, 14, 17]:
                new_w += dx
            if d in [12, 13, 14]:
                new_h -= dy
                new_y += dy
            if d in [15, 16, 17]:
                new_h += dy
            min_w, min_h = self._min_window_size()
            if getattr(self, 'mini_mode', False):
                txt = self.time_lbl.cget('text') or '00:00:00'
                new_w = max(min_w, new_w)
                fs = self._font_for_width(txt, new_w)
                self._mini_font_size = fs
                new_w, new_h = self._mini_geo_for_size(txt, fs)
            else:
                new_w = max(min_w, new_w)
                new_h = max(min_h, new_h)
            self.root.geometry(f'{new_w}x{new_h}+{new_x}+{new_y}')
    def do_resize(self, e):
        if not getattr(self, '_resize_dir', None):
            return 'break'
        else:
            self._resize_from_abs(e.x_root, e.y_root)
            return 'break'
    def _edge_dir_from_point(self, px, py):
        """全局坐标落在窗口哪条边/角上，返回方向编号，否则 None。"""
        x, y = self.root.winfo_x(), self.root.winfo_y()
        w, h = self.root.winfo_width(), self.root.winfo_height()
        mini = getattr(self, 'mini_mode', False)
        b = 3 if mini else 6
        if not (x - b <= px <= x + w + b) or not (y - b <= py <= y + h + b):
            return None
        left = abs(px - x) <= b
        right = abs(px - (x + w)) <= b
        top = abs(py - y) <= b
        bottom = abs(py - (y + h)) <= b
        if top and self.drag_indicator.winfo_ismapped():
            try:
                handle_cx = self.drag_indicator.winfo_rootx() + self.drag_indicator.winfo_width() // 2
                if abs(px - handle_cx) <= 18:
                    top = False
            except Exception:
                pass
        if top and left:
            return 13
        if top and right:
            return 14
        if bottom and left:
            return 16
        if bottom and right:
            return 17
        if left:
            return 10
        if right:
            return 11
        if not mini:
            if top:
                return 12
            if bottom:
                return 15
        return None
    def _point_in_window(self, px, py):
        x, y = (self.root.winfo_x(), self.root.winfo_y())
        return x <= px <= x + self.root.winfo_width() and y <= py <= y + self.root.winfo_height()
    def _note_tk_click(self, _e=None):
        self._tk_click_ts = time.time()
    def _bind_double(self, widget, action):
        """绑定双击，同时登记回调：Tk 不允许 event_generate(\'<Double-Button-1>\')，\n        所以透明主题下由轮询识别出双击后直接调用回调。"""
        widget.bind('<Double-Button-1>', lambda e: action())
        self._dbl_actions[str(widget)] = action
    def _click_target(self, px, py):
        """返回指针下最具体的控件（子控件优先于父容器）。"""
        cands = []
        rows = []
        try:
            rows = self.todo_box.winfo_children()
        except Exception:
            pass
        for row in rows:
            try:
                children = row.winfo_children()
            except Exception:
                children = []
            for child in children:
                try:
                    if child.bind('<Button-1>') or child.bind('<Double-Button-1>') or str(child) in self._dbl_actions:
                        cands.append(child)
                except Exception:
                    continue
        cands.extend([self.btn_close, self.btn_mini, self.btn_set, self.btn_theme,
                      self.btn_pin, self.btn_clock, self.btn_add, self.btn_reminder,
                      self.drag_indicator, self.sub_lbl, self.time_lbl])
        cands.append(self.main)
        for w in cands:
            try:
                if not w.winfo_ismapped():
                    continue
                x, y = w.winfo_rootx(), w.winfo_rooty()
                if x <= px <= x + w.winfo_width() and y <= py <= y + w.winfo_height():
                    return w
            except Exception:
                continue
        return None
    def _moving_widget(self, w):
        """这些控件本身负责拖动窗口：单击不做派发，交给全局轮询移动。"""
        for name in ['main', 'drag_bar', 'drag_indicator', 'time_lbl', 'sub_lbl']:
            if getattr(self, name, None) is w:
                return True
        return False
    def _dispatch_click(self, w, px, py):
        now = time.time()
        moving = self._moving_widget(w)
        last = getattr(self, '_last_click', None)
        is_double = bool(last and last[0] == str(w) and now - last[1] < 0.45)
        self._last_click = (str(w), now)
        if not is_double and now - getattr(self, '_tk_click_ts', 0.0) < 0.12:
            return
        if is_double:
            self._last_click = None
            act = self._dbl_actions.get(str(w))
            if act:
                try:
                    act()
                except Exception:
                    pass
                return
        if moving or not w.bind('<Button-1>'):
            return
        try:
            w.event_generate('<Button-1>', x=px - w.winfo_rootx(), y=py - w.winfo_rooty(), when='now')
        except Exception:
            return
    def _is_control_at(self, px, py):
        """指针是否落在按钮/待办等控件上——这些位置交给 Tk 自己的事件处理。"""
        ctrls = [self.drag_indicator, self.btn_close, self.btn_set, self.btn_theme,
                 self.btn_mini, self.btn_pin, self.btn_clock, self.btn_add, self.btn_reminder]
        try:
            for row in self.todo_box.winfo_children():
                ctrls.append(row)
                ctrls.extend(row.winfo_children())
        except Exception:
            pass
        for w in ctrls:
            try:
                if not w.winfo_ismapped():
                    continue
                x, y = w.winfo_rootx(), w.winfo_rooty()
                if (x - 2 <= px <= x + w.winfo_width() + 2 and
                        y - 2 <= py <= y + w.winfo_height() + 2):
                    return True
            except Exception:
                continue
        return False
    def _poll_resize_edges(self):
        """透明主题下透明键色像素鼠标穿透，Tk 收不到事件；
        用全局坐标轮询接管：边缘=缩放，窗口内透明区=拖动移动。"""
        try:
            self._poll_transparent_hover()
            pos = _cursor_pos()
            if is_transparent_theme(self.cfg.get('theme_name')) and pos:
                px, py = pos
                pressed = _left_pressed()
                if pressed and not self._prev_left and not getattr(self, '_resize_dir', None):
                    on_control = self._is_control_at(px, py)
                    d = None if on_control else self._edge_dir_from_point(px, py)
                    if d is not None:
                        self._begin_resize(d, px, py)
                        self._poll_mode = 'resize'
                    elif self._point_in_window(px, py):
                        target = self._click_target(px, py)
                        if target is not None:
                            self._dispatch_click(target, px, py)
                        if ((target is None or self._moving_widget(target)) and
                                not getattr(self, '_drag_off', None)):
                            self._poll_move_off = (px - self.root.winfo_x(), py - self.root.winfo_y())
                            self._poll_move_start = (px, py)
                            self._poll_move_active = False
                            self._poll_mode = 'move'
                if pressed and getattr(self, '_poll_mode', None) == 'resize':
                    self._resize_from_abs(px, py)
                elif pressed and getattr(self, '_poll_mode', None) == 'move':
                    if not getattr(self, '_poll_move_active', False):
                        sx, sy = getattr(self, '_poll_move_start', (px, py))
                        if abs(px - sx) + abs(py - sy) >= 3:
                            self._poll_move_active = True
                    if getattr(self, '_poll_move_active', False):
                        x = px - self._poll_move_off[0]
                        y = py - self._poll_move_off[1]
                        self.root.geometry(f'+{x}+{y}')
                if not pressed:
                    if getattr(self, '_poll_mode', None) == 'resize' or getattr(self, '_resize_dir', None):
                        self._resize_dir = None
                        self._last_len = 0
                        self._adjust_fonts(self.root.winfo_width())
                    self._poll_mode = None
                    self._prev_left = False
                    self._drag_off = None
                else:
                    self._prev_left = pressed
            else:
                self._prev_left = False
                self._poll_mode = None
        except Exception:
            pass
        try:
            self._resize_poll_job = self.root.after(20, self._poll_resize_edges)
        except Exception:
            return
    def stop_resize(self, e):
        if getattr(self, '_resize_dir', None):
            self._resize_dir = None
            self._last_len = 0
            self._adjust_fonts(self.root.winfo_width())
        return 'break'
    def on_mousewheel(self, e):
        """极简模式下滚轮缩放字号：正滚放大、反滚缩小，窗口按文字比例贴合。"""
        if not getattr(self, 'mini_mode', False):
            return
        else:
            txt = self.time_lbl.cget('text') or '00:00:00'
            step = 1 if e.delta > 0 else (-1)
            new_size = max(4, getattr(self, '_mini_font_size', 38) + step)
            self._mini_font_size = new_size
            new_w, new_h = self._mini_geo_for_size(txt, new_size)
            self.root.geometry(f'{new_w}x{new_h}+{self.root.winfo_x()}+{self.root.winfo_y()}')
            self._last_len = 0
            self._adjust_fonts(self.root.winfo_width())
            return 'break'
    def toggle_topmost(self):
        v = not self.cfg.get('topmost', True)
        self.cfg['topmost'] = v
        self.root.attributes('-topmost', v)
        self.btn_pin.configure(fg=self.theme['accent'] if v else self.theme['sub'])
        save_cfg(self.cfg)
    def toggle_clock(self):
        """一键在倒计时 / 当前时间之间切换。"""
        v = not self.cfg.get('show_clock', False)
        self.cfg['show_clock'] = v
        self._last_len = 0
        self._cur_font_size = (-1)
        self._update_clock_btn()
        if getattr(self, '_job', None):
            try:
                self.root.after_cancel(self._job)
            except Exception:
                pass
        self._tick()
        save_cfg(self.cfg)
    def _update_clock_btn(self):
        """时钟按钮：激活时用强调色高亮，文字在「时钟/倒计时」间切换。"""
        try:
            is_trans = is_transparent_theme(self.cfg.get('theme_name'))
            on = self.cfg.get('show_clock', False)
            self.btn_clock.configure(text=self.T('countdown') if on else self.T('clock'), fg=self.theme['accent'] if on else trans_color(self.theme['sub'], TRANS_KEY, self.cfg.get('text_alpha', 1.0)) if is_trans else self.theme['sub'])
        except Exception:
            return None
    def toggle_theme(self):
        idx = THEME_NAMES.index(self.cfg.get('theme_name', '深色'))
        idx = (idx + 1) % len(THEME_NAMES)
        self.cfg['theme_name'] = THEME_NAMES[idx]
        self.theme = THEMES[self.cfg['theme_name']]
        self._apply_theme()
        save_cfg(self.cfg)
    def on_close(self):
        w, h = (self.root.winfo_width(), self.root.winfo_height())
        x, y = (self.root.winfo_x(), self.root.winfo_y())
        if getattr(self, 'mini_mode', False):
            self.cfg['mini_width'], self.cfg['mini_height'] = (w, h)
            self.cfg['mini_x'], self.cfg['mini_y'] = (x, y)
            if hasattr(self, '_saved_geo'):
                self.cfg['width'], self.cfg['height'] = (self._saved_geo[0], self._saved_geo[1])
                self.cfg['x'], self.cfg['y'] = (self._saved_geo[2], self._saved_geo[3])
            else:
                self.cfg['x'], self.cfg['y'] = (x, y)
        else:
            self.cfg['width'], self.cfg['height'] = (w, h)
            self.cfg['x'], self.cfg['y'] = (x, y)
        save_cfg(self.cfg)
        for attr in ['_resize_poll_job', '_layer_poll_job', '_job', '_rem_click_job', '_rem_tip_job']:
            try:
                job = getattr(self, attr, None)
                if job:
                    self.root.after_cancel(job)
            except Exception:
                continue
        for win_attr in ['_rem_popup', '_rem_tip_win', '_layer_win']:
            try:
                w_obj = getattr(self, win_attr, None)
                if w_obj:
                    w_obj.destroy()
            except Exception:
                pass
        self.root.destroy()
    def on_resize(self, e):
        if e.widget == self.root:
            self._adjust_fonts(e.width)
    def show_menu(self, e):
        m = tk.Menu(self.root, tearoff=0)
        m.add_command(label='调整大小', command=self.open_size_dialog)
        m.add_command(label='切换置顶', command=self.toggle_topmost)
        m.add_command(label='退出', command=self.on_close)
        m.post(e.x_root, e.y_root)
    def _dialog_theme(self):
        """对话框用色：透明主题的主背景是透明键色（纯黑），直接拿来当对话框\n        底色会让文字看不见，改用主题里配套的对比色 panel 作底色。"""
        t = self.theme
        if is_transparent_theme(self.cfg.get('theme_name')):
            t = dict(t)
            t['bg'] = self.theme.get('panel', '#ffffff')
        return t
    def _prompt_text(self, title, init=''):
        t = self._dialog_theme()
        top = tk.Toplevel(self.root)
        top.title(title)
        top.configure(bg=t['bg'])
        top.attributes('-topmost', True)
        top.resizable(False, False)
        top.geometry('+%d+%d' % (self.root.winfo_x() + 50, self.root.winfo_y() + 50))
        ent = tk.Entry(top, width=30, font=('Microsoft YaHei UI', 10))
        ent.insert(0, init)
        ent.pack(padx=14, pady=14)
        result = {'text': None}
        def ok(_=None):
            result['text'] = ent.get().strip()
            top.destroy()
        bf = tk.Frame(top, bg=t['bg'])
        bf.pack(pady=10)
        tk.Button(bf, text=self.T('confirm'), width=8, command=ok).pack(side='left', padx=5)
        tk.Button(bf, text=self.T('cancel'), width=8, command=top.destroy).pack(side='left', padx=5)
        ent.bind('<Return>', ok)
        top.grab_set()
        self.root.wait_window(top)
        return result['text']
    def refresh_todos(self):
        t = self.theme
        is_trans = is_transparent_theme(self.cfg.get('theme_name'))
        bg_c = TRANS_KEY if is_trans else t['bg']
        for k in list(self._dbl_actions):
            try:
                self.root.nametowidget(k)
            except Exception:
                self._dbl_actions.pop(k, None)
        self.todo_frame.configure(bg=bg_c)
        self.todo_box.configure(bg=bg_c)
        if hasattr(self, 'bottom_bar'):
            self.bottom_bar.configure(bg=bg_c)
        for w in self.todo_box.winfo_children():
            w.destroy()
        self.todo_vars.clear()
        ta = 1.0 if is_trans else self.cfg.get('text_alpha', 1.0)
        fg_c = trans_color(t['fg'], bg_c, ta)
        sub_c = trans_color(t['sub'], bg_c, ta)
        done_c = trans_color(t['done'], bg_c, ta)
        todos = self.cfg.get('todos', [])
        item_px, side_px, _add_px = self._todo_sizes()
        if not todos:
            tk.Label(self.todo_box, text=self.T('no_todo'), bg=bg_c, fg=sub_c, font=('Microsoft YaHei UI', item_px, 'bold'), borderwidth=0, highlightthickness=0).pack(anchor='w', pady=4)
            self._sync_text_layer()
            return
        else:
            for idx, item in enumerate(todos):
                row = tk.Frame(self.todo_box, bg=bg_c, borderwidth=0, highlightthickness=0)
                row.pack(fill='x', pady=2)
                var = tk.BooleanVar(value=item.get('done', False))
                self.todo_vars.append(var)
                cb = tk.Checkbutton(row, variable=var, bg=bg_c, activebackground=bg_c, selectcolor=contrast_halo(t['fg']) if is_trans else t['panel'], fg=fg_c, bd=0, highlightthickness=0)
                cb.pack(side='left')
                cb.bind('<Button-1>', lambda e, i=idx: self.toggle_todo(i))
                txt = item.get('text', '')
                lbl = tk.Label(row, text=txt, bg=bg_c, fg=done_c if item.get('done') else fg_c, font=('Microsoft YaHei UI', item_px, 'bold'), cursor='hand2', borderwidth=0, highlightthickness=0)
                lbl.pack(side='left', fill='x', expand=True)
                if item.get('done'):
                    lbl.configure(font=('Microsoft YaHei UI', item_px, 'bold', 'overstrike'))
                self._bind_double(lbl, lambda i=idx: self.edit_todo(i))
                del_btn = tk.Label(row, text='×', bg=bg_c, fg=sub_c, font=('Microsoft YaHei UI', side_px, 'bold'), cursor='hand2', borderwidth=0, highlightthickness=0)
                del_btn.pack(side='right')
                del_btn.bind('<Button-1>', lambda e, i=idx: self.del_todo(i))
            self._sync_text_layer()
    def toggle_todo(self, idx):
        todos = self.cfg.get('todos', [])
        if idx < len(todos):
            todos[idx]['done'] = not todos[idx].get('done', False)
            save_cfg(self.cfg)
            self.refresh_todos()
    def del_todo(self, idx):
        todos = self.cfg.get('todos', [])
        if idx < len(todos):
            del todos[idx]
            save_cfg(self.cfg)
            self.refresh_todos()
    def add_todo(self):
        txt = self._prompt_text(self.T('add_todo'))
        if txt:
            if 'todos' not in self.cfg:
                self.cfg['todos'] = []
            self.cfg['todos'].append({'text': txt, 'done': False})
            save_cfg(self.cfg)
            self.refresh_todos()
    def edit_todo(self, idx):
        todos = self.cfg.get('todos', [])
        if idx < len(todos):
            old = todos[idx].get('text', '')
            new = self._prompt_text(self.T('add_todo'), old)
            if new:
                todos[idx]['text'] = new
                save_cfg(self.cfg)
                self.refresh_todos()
    def open_size_dialog(self):
        t = self._dialog_theme()
        top = tk.Toplevel(self.root)
        top.title(self.T('resize_title'))
        top.configure(bg=t['bg'])
        top.attributes('-topmost', True)
        top.resizable(False, False)
        top.geometry('+%d+%d' % (self.root.winfo_x() + 30, self.root.winfo_y() + 40))
        w_var = tk.IntVar(value=self.root.winfo_width())
        h_var = tk.IntVar(value=self.root.winfo_height())
        tk.Label(top, text=self.T('width'), bg=t['bg'], fg=t['sub']).pack(anchor='w', padx=14, pady=(10, 2))
        tk.Entry(top, textvariable=w_var, width=10).pack(anchor='w', padx=14)
        tk.Label(top, text=self.T('height'), bg=t['bg'], fg=t['sub']).pack(anchor='w', padx=14, pady=(6, 2))
        tk.Entry(top, textvariable=h_var, width=10).pack(anchor='w', padx=14)
        def apply_size():
            try:
                min_w, min_h = self._min_window_size()
                w = max(min_w, w_var.get())
                h = max(min_h, h_var.get())
                self.root.geometry(f'{w}x{h}')
                self.cfg['width'] = w
                self.cfg['height'] = h
                self._last_len = 0
                self._adjust_fonts(w)
            except:
                return None
        def save_and_close():
            apply_size()
            save_cfg(self.cfg)
            top.destroy()
        bf = tk.Frame(top, bg=t['bg'])
        bf.pack(pady=12)
        tk.Button(bf, text=self.T('confirm'), width=9, command=save_and_close).pack(side='left', padx=5)
        top.grab_set()
    def _refresh_texts(self):
        try:
            self.btn_mini.configure(text=self.T('mini'))
            self.btn_set.configure(text=self.T('settings'))
            self.btn_theme.configure(text=self.T('theme'))
            self.btn_pin.configure(text=self.T('topmost'))
            self.btn_add.configure(text=self.T('add_todo'))
            self._update_clock_btn()
            self.refresh_todos()
        except Exception:
            pass
    def open_settings(self):
        t = self._dialog_theme()
        top = tk.Toplevel(self.root)
        top.title(self.T('settings'))
        top.configure(bg=t['bg'])
        top.attributes('-topmost', True)
        top.resizable(False, False)
        top.geometry('+%d+%d' % (self.root.winfo_x() + 30, self.root.winfo_y() + 40))
        tk.Label(top, text=self.T('target_time'), bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 9)).pack(anchor='w', padx=14, pady=(12, 2))
        time_frame = tk.Frame(top, bg=t['bg'])
        time_frame.pack(anchor='w', padx=14, pady=2)
        cur = self.cfg.get('target', '')
        dt_cur = self.target_dt
        if not dt_cur and cur:
                dt_cur = parse_target(cur)
        y, m, d = ('', '', '')
        h, min_v = ('', '')
        if dt_cur:
            y = dt_cur.strftime('%Y')
            m = dt_cur.strftime('%m')
            d = dt_cur.strftime('%d')
            h = dt_cur.strftime('%H')
            min_v = dt_cur.strftime('%M')
        year_ent = tk.Entry(time_frame, width=5, font=('Microsoft YaHei UI', 10))
        year_ent.insert(0, y)
        year_ent.pack(side='left')
        tk.Label(time_frame, text='-', bg=t['bg'], fg=t['fg']).pack(side='left')
        month_ent = tk.Entry(time_frame, width=3, font=('Microsoft YaHei UI', 10))
        month_ent.insert(0, m)
        month_ent.pack(side='left')
        tk.Label(time_frame, text='-', bg=t['bg'], fg=t['fg']).pack(side='left')
        day_ent = tk.Entry(time_frame, width=3, font=('Microsoft YaHei UI', 10))
        day_ent.insert(0, d)
        day_ent.pack(side='left')
        tk.Label(time_frame, text=' ', bg=t['bg']).pack(side='left')
        hour_ent = tk.Entry(time_frame, width=3, font=('Microsoft YaHei UI', 10))
        hour_ent.insert(0, h)
        hour_ent.pack(side='left')
        tk.Label(time_frame, text=':', bg=t['bg'], fg=t['fg'], font=('Microsoft YaHei UI', 10, 'bold')).pack(side='left')
        min_ent = tk.Entry(time_frame, width=3, font=('Microsoft YaHei UI', 10))
        min_ent.insert(0, min_v)
        min_ent.pack(side='left')
        def clear_time():
            self.cfg['target'] = ''
            self.target_dt = None
            self._last_len = 0
            self._tick()
            save_cfg(self.cfg)
            top.destroy()
        tk.Button(time_frame, text=self.T('clear_time'), font=('Microsoft YaHei UI', 8), command=clear_time).pack(side='left', padx=(15, 0))
        tk.Label(top, text=self.T('hint'), bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 8)).pack(anchor='w', padx=14)
        tk.Label(top, text=self.T('alpha') + ' (窗口)', bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 9)).pack(anchor='w', padx=14, pady=(10, 0))
        alpha_var = tk.DoubleVar(value=float(self.cfg.get('alpha', 0.95)))
        def on_alpha(_=None):
            self.root.attributes('-alpha', alpha_var.get())
        sc = tk.Scale(top, from_=0.1, to=1.0, resolution=0.01, orient='horizontal', variable=alpha_var, command=on_alpha, length=280, bg=t['bg'], fg=t['fg'], highlightthickness=0)
        sc.pack(padx=14)
        tk.Label(top, text=self.T('text_alpha'), bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 9)).pack(anchor='w', padx=14, pady=(4, 0))
        text_alpha_var = tk.DoubleVar(value=float(self.cfg.get('text_alpha', 1.0)))
        def on_text_alpha(_=None):
            self.cfg['text_alpha'] = max(0.1, min(1.0, round(text_alpha_var.get(), 2)))
            self._apply_theme()
        sc2 = tk.Scale(top, from_=0.1, to=1.0, resolution=0.01, orient='horizontal', variable=text_alpha_var, command=on_text_alpha, length=280, bg=t['bg'], fg=t['fg'], highlightthickness=0)
        sc2.pack(padx=14)
        top_var = tk.BooleanVar(value=bool(self.cfg.get('topmost', True)))
        tk.Label(top, text=self.T('lang'), bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 9)).pack(anchor='w', padx=14, pady=(6, 0))
        lang_map = {'中文': 'zh', 'English': 'en', 'Français': 'fr'}
        inv_lang_map = {'zh': '中文', 'en': 'English', 'fr': 'Français'}
        lang_display = tk.StringVar(value=inv_lang_map.get(self.lang, '中文'))
        lm = tk.OptionMenu(top, lang_display, *lang_map.keys())
        lm.configure(bg=t['panel'], fg=t['fg'], highlightthickness=0)
        lm.pack(anchor='w', padx=14, pady=(2, 6))
        tk.Label(top, text=self.T('theme_color'), bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 9)).pack(anchor='w', padx=14, pady=(6, 0))
        cur_theme_zh = self.cfg.get('theme_name', '深色')
        cur_theme_disp = THEME_TRANS.get(self.lang, THEME_TRANS['zh']).get(cur_theme_zh, cur_theme_zh)
        theme_var = tk.StringVar(value=cur_theme_disp)
        trans_names = list(THEME_TRANS.get(self.lang, THEME_TRANS['zh']).values())
        om = tk.OptionMenu(top, theme_var, *trans_names)
        om.configure(bg=t['panel'], fg=t['fg'], highlightthickness=0)
        om.pack(anchor='w', padx=14, pady=(2, 6))
        tk.Checkbutton(top, text=self.T('topmost_check'), variable=top_var, bg=t['bg'], fg=t['fg'], selectcolor=t['panel'], activebackground=t['bg']).pack(anchor='w', padx=14)
        rem_row = tk.Frame(top, bg=t['bg'])
        rem_row.pack(fill='x', padx=14, pady=(8, 2))
        tk.Label(rem_row, text=self.T('rem_interval'), bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 9)).pack(side='left')
        rem_min_ent = tk.Entry(rem_row, width=6, font=('Microsoft YaHei UI', 10))
        rem_min_ent.insert(0, str(int(self.cfg.get('reminder_minutes', 60))))
        rem_min_ent.pack(side='left', padx=(8, 0))
        tk.Label(top, text=self.T('rem_msg_label'), bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 9)).pack(anchor='w', padx=14, pady=(4, 2))
        rem_msg_ent = tk.Entry(top, width=34, font=('Microsoft YaHei UI', 10))
        init_rem_msg = (self.cfg.get('reminder_text') or '').strip() or self.T('rem_default_msg')
        rem_msg_ent.insert(0, init_rem_msg)
        rem_msg_ent.pack(fill='x', padx=14, pady=(0, 2))
        def apply():
            ys = year_ent.get().strip()
            mos = month_ent.get().strip()
            ds = day_ent.get().strip()
            hs = hour_ent.get().strip()
            mis = min_ent.get().strip()
            if not ys and (not mos) and (not ds) and (not hs) and (not mis):
                s = ''
            else:
                now = datetime.datetime.now()
                y_val = ys or str(now.year)
                m_val = mos or str(now.month).zfill(2)
                d_val = ds or str(now.day).zfill(2)
                h_val = hs or '00'
                mi_val = mis or '00'
                s = f'{y_val}-{m_val.zfill(2)}-{d_val.zfill(2)} {h_val.zfill(2)}:{mi_val.zfill(2)}'
            self.cfg['target'] = s
            self.target_dt = parse_target(s)
            self.cfg['alpha'] = max(0.1, min(1.0, round(alpha_var.get(), 2)))
            self.cfg['text_alpha'] = max(0.1, min(1.0, round(text_alpha_var.get(), 2)))
            self.cfg['topmost'] = bool(top_var.get())
            old_mins = int(self.cfg.get('reminder_minutes', 60))
            try:
                new_mins = max(1, min(1440, int(float(rem_min_ent.get().strip() or 60))))
            except Exception:
                new_mins = old_mins
            self.cfg['reminder_minutes'] = new_mins
            raw_msg = rem_msg_ent.get().strip()
            default_msgs = {LANG[k]['rem_default_msg'] for k in LANG}
            self.cfg['reminder_text'] = '' if (not raw_msg or raw_msg in default_msgs) else raw_msg
            if self.cfg.get('reminder_enabled', False):
                if new_mins != old_mins or self._rem_end_ts is None or (self._rem_end_ts - time.time() > new_mins * 60):
                    self._rem_end_ts = time.time() + new_mins * 60
            sel_theme_disp = theme_var.get()
            sel_theme_zh = REV_THEME_TRANS.get(self.lang, REV_THEME_TRANS['zh']).get(sel_theme_disp, '深色')
            self.cfg['theme_name'] = sel_theme_zh
            self.lang = lang_map.get(lang_display.get(), 'zh')
            self.cfg['lang'] = self.lang
            self.btn_set.configure(text=self.T('settings'))
            self.btn_theme.configure(text=self.T('theme'))
            self.btn_pin.configure(text=self.T('topmost'))
            self.btn_add.configure(text=self.T('add_todo'))
            self.root.attributes('-alpha', self.cfg['alpha'])
            self.root.attributes('-topmost', self.cfg['topmost'])
            self.theme = THEMES[self.cfg['theme_name']]
            self._apply_theme()
            self._refresh_texts()
            self._last_len = 0
            self._tick()
            save_cfg(self.cfg)
            top.destroy()
        tk.Label(top, text=self.T('contact'), bg=t['bg'], fg=t['sub'], font=('Microsoft YaHei UI', 9)).pack(anchor='w', padx=14, pady=(10, 0))
        em1 = tk.Entry(top, font=('Microsoft YaHei UI', 9), bg=t['bg'], fg=t['fg'], relief='flat', readonlybackground=t['bg'], borderwidth=0)
        em1.insert(0, 'bryantkkk@163.com')
        em1.configure(state='readonly')
        em1.pack(fill='x', padx=14, pady=1)
        em2 = tk.Entry(top, font=('Microsoft YaHei UI', 9), bg=t['bg'], fg=t['fg'], relief='flat', readonlybackground=t['bg'], borderwidth=0)
        em2.insert(0, 'jamesmcrolin@gmail.com')
        em2.configure(state='readonly')
        em2.pack(fill='x', padx=14, pady=1)
        bf = tk.Frame(top, bg=t['bg'])
        bf.pack(pady=12)
        tk.Button(bf, text=self.T('save'), width=9, command=apply).pack(side='left', padx=5)
        tk.Button(bf, text=self.T('cancel'), width=9, command=top.destroy).pack(side='left', padx=5)
        top.update_idletasks()
        tw, th = top.winfo_reqwidth(), top.winfo_reqheight()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        tx = self.root.winfo_x() + 30
        ty = self.root.winfo_y() + 40
        if self.root.winfo_x() < sw:
            tx = max(10, min(tx, sw - tw - 10))
        if self.root.winfo_y() < sh:
            ty = max(10, min(ty, sh - th - 40))
        top.geometry(f'+{int(tx)}+{int(ty)}')
        top.grab_set()
import base64 as _b64
import tempfile as _tmp
_ICON_B64 = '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'
def _enable_dpi_awareness():
    """按物理像素渲染（DPI 感知）。\n\n    不声明感知时，Windows 会把整个窗口按显示缩放（如 125%）整体位图拉伸，\n    文字被重采样后必然发虚、出现彩色毛边——这是「模糊 + 锯齿 + 颜色不对」的根因。\n    """
    if not _u32:
        return False
    else:
        try:
            if _u32.SetProcessDpiAwarenessContext(ctypes.c_void_p((-4))):
                return True
        except Exception:
            pass
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
            return True
        except Exception:
            pass
        try:
            _u32.SetProcessDPIAware()
            return True
        except Exception:
            return False
def _set_icon(root):
    if not _ICON_B64:
        return
    try:
        ico_data = _b64.b64decode(_ICON_B64)
        fd, tmp_path = _tmp.mkstemp(suffix='.ico')
        os.close(fd)
        with open(tmp_path, 'wb') as f:
            f.write(ico_data)
        root.iconbitmap(default=tmp_path)
    except Exception:
        return None
def main():
    _enable_dpi_awareness()
    root = tk.Tk()
    _set_icon(root)
    app = CountdownApp(root)
    root.mainloop()
if __name__ == '__main__':
    main()