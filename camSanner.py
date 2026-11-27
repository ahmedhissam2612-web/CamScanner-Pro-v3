
import os
import io
import json
import base64
import zipfile
import threading
import datetime as dt
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog, colorchooser
from PIL import (
    Image, ImageTk, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance,
    ImageGrab,
)
import numpy as np
import cv2
from reportlab.pdfgen import canvas as pdf_canvas
from reportlab.lib.pagesizes import A4, A5, LETTER, LEGAL

# ---------- optional deps ----------
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False

try:
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

try:
    from pyzbar.pyzbar import decode as zbar_decode
    ZBAR_AVAILABLE = True
except ImportError:
    ZBAR_AVAILABLE = False


APP_NAME = "Cam Scanner Pro"
APP_VERSION = "3.0"
SETTINGS_PATH = os.path.join(os.path.expanduser("~"), ".camscanner_pro.json")
PAGE_SIZES = {"A4": A4, "A5": A5, "Letter": LETTER, "Legal": LEGAL}


# ============================================================
#  THEMES
# ============================================================
THEMES = {
    "Dark":   {"bg": "#0f1117", "panel": "#171a23", "panel2": "#1f2330",
               "border": "#262b3a", "text": "#e6e8ee", "muted": "#8a92a6",
               "accent": "#f5c451", "primary": "#5b8dff", "danger": "#ef4444",
               "success": "#4ade80"},
    "Light":  {"bg": "#f6f7fb", "panel": "#ffffff", "panel2": "#eef0f6",
               "border": "#d4d8e2", "text": "#1a1d27", "muted": "#5d6577",
               "accent": "#b07a14", "primary": "#3b66e0", "danger": "#dc2626",
               "success": "#15803d"},
    "Sepia":  {"bg": "#2b2316", "panel": "#3a2f1f", "panel2": "#4a3d28",
               "border": "#5a4a30", "text": "#f0e1c1", "muted": "#c5b48a",
               "accent": "#e0a040", "primary": "#d2691e", "danger": "#b22222",
               "success": "#6b8e23"},
    "Forest": {"bg": "#0e1a14", "panel": "#13231b", "panel2": "#1a2f24",
               "border": "#244635", "text": "#dff5e6", "muted": "#85a896",
               "accent": "#a3e635", "primary": "#22c55e", "danger": "#ef4444",
               "success": "#16a34a"},
    "Ocean":  {"bg": "#0a1726", "panel": "#0f223a", "panel2": "#162d4a",
               "border": "#234a73", "text": "#dcecff", "muted": "#7da2c4",
               "accent": "#38bdf8", "primary": "#0ea5e9", "danger": "#f43f5e",
               "success": "#10b981"},
}


# ============================================================
#  IMAGE PROCESSING HELPERS
# ============================================================
def pil_to_cv(img: Image.Image) -> np.ndarray:
    arr = np.array(img.convert("RGB"))
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)


def cv_to_pil(arr: np.ndarray) -> Image.Image:
    if len(arr.shape) == 2:
        return Image.fromarray(arr)
    return Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))


def auto_deskew(img: Image.Image) -> Image.Image:
    """Detect text orientation skew and rotate to correct it."""
    cv = pil_to_cv(img)
    gray = cv2.cvtColor(cv, cv2.COLOR_BGR2GRAY)
    gray = cv2.bitwise_not(gray)
    thr = cv2.threshold(gray, 0, 255,
                        cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    coords = np.column_stack(np.where(thr > 0))
    if len(coords) < 50:
        return img
    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    if abs(angle) < 0.3:
        return img
    (h, w) = cv.shape[:2]
    M = cv2.getRotationMatrix2D((w // 2, h // 2), angle, 1.0)
    rot = cv2.warpAffine(cv, M, (w, h),
                         flags=cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_REPLICATE)
    return cv_to_pil(rot)


def auto_document_crop(img: Image.Image) -> Image.Image:
    """Detect page edges and apply perspective transform."""
    cv = pil_to_cv(img)
    gray = cv2.cvtColor(cv, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(gray, 75, 200)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST,
                                   cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]
    for c in contours:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4 and cv2.contourArea(approx) > 0.2 * cv.shape[0] * cv.shape[1]:
            pts = approx.reshape(4, 2).astype("float32")
            s = pts.sum(axis=1)
            d = np.diff(pts, axis=1)
            rect = np.array([
                pts[np.argmin(s)],
                pts[np.argmin(d)],
                pts[np.argmax(s)],
                pts[np.argmax(d)],
            ], dtype="float32")
            (tl, tr, br, bl) = rect
            wA = np.linalg.norm(br - bl)
            wB = np.linalg.norm(tr - tl)
            hA = np.linalg.norm(tr - br)
            hB = np.linalg.norm(tl - bl)
            W, H = int(max(wA, wB)), int(max(hA, hB))
            dst = np.array([[0, 0], [W - 1, 0],
                            [W - 1, H - 1], [0, H - 1]], dtype="float32")
            M = cv2.getPerspectiveTransform(rect, dst)
            warp = cv2.warpPerspective(cv, M, (W, H))
            return cv_to_pil(warp)
    return img


def magic_color(img: Image.Image) -> Image.Image:
    """Boost contrast + saturation for documents."""
    img = ImageEnhance.Contrast(img).enhance(1.3)
    img = ImageEnhance.Color(img).enhance(1.25)
    img = ImageEnhance.Sharpness(img).enhance(1.5)
    return img


def black_and_white(img: Image.Image, threshold=128) -> Image.Image:

    gray_img = grayscale(img)

    width, height = gray_img.size
    pixels = gray_img.load()

    result = Image.new("RGB", (width, height))
    result_pixels = result.load()

    for y in range(height):
        for x in range(width):

            gray = pixels[x, y][0]

            if gray >= threshold:
                result_pixels[x, y] = (255, 255, 255)

            else:
                result_pixels[x, y] = (0, 0, 0)

    return result


def grayscale(img: Image.Image) -> Image.Image:

    img = img.convert("RGB")

    width, height = img.size
    pixels = img.load()

    result = Image.new("RGB", (width, height))
    result_pixels = result.load()

    for y in range(height):
        for x in range(width):

            r, g, b = pixels[x, y]

            gray = int(0.299 * r + 0.587 * g + 0.114 * b)

            result_pixels[x, y] = (gray, gray, gray)

    return result


def manual_brightness(img: Image.Image, value=30) -> Image.Image:

    img = img.convert("RGB")

    width, height = img.size
    pixels = img.load()

    result = Image.new("RGB", (width, height))
    result_pixels = result.load()

    for y in range(height):
        for x in range(width):

            r, g, b = pixels[x, y]

            r = max(0, min(255, r + value))
            g = max(0, min(255, g + value))
            b = max(0, min(255, b + value))

            result_pixels[x, y] = (r, g, b)

    return result


def manual_contrast(img: Image.Image, factor=1.5) -> Image.Image:

    img = img.convert("RGB")

    width, height = img.size
    pixels = img.load()

    result = Image.new("RGB", (width, height))
    result_pixels = result.load()

    for y in range(height):
        for x in range(width):

            r, g, b = pixels[x, y]

            r_new = int(factor * (r - 128) + 128)
            g_new = int(factor * (g - 128) + 128)
            b_new = int(factor * (b - 128) + 128)

            r_new = max(0, min(255, r_new))
            g_new = max(0, min(255, g_new))
            b_new = max(0, min(255, b_new))

            result_pixels[x, y] = (r_new, g_new, b_new)

    return result

def lighten(img: Image.Image) -> Image.Image:

    return manual_brightness(img, 30)

def darken(img: Image.Image) -> Image.Image:

    return manual_brightness(img, -30)

def denoise(img: Image.Image) -> Image.Image:
    cv = pil_to_cv(img)
    denoised = cv2.fastNlMeansDenoisingColored(cv, None, 10, 10, 7, 21)
    return cv_to_pil(denoised)

def unsharp(img: Image.Image) -> Image.Image:
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=150))


def adjust_gamma(img: Image.Image, gamma: float) -> Image.Image:
    invG = 1.0 / max(0.01, gamma)
    table = np.array([((i / 255.0) ** invG) * 255
                      for i in range(256)]).astype("uint8")
    cv = pil_to_cv(img)
    return cv_to_pil(cv2.LUT(cv, table))

def histogram_equalization(img: Image.Image) -> Image.Image:

    gray_img = grayscale(img)

    width, height = gray_img.size
    pixels = gray_img.load()

    histogram = [0] * 256

    # Histogram
    for y in range(height):
        for x in range(width):

            gray = pixels[x, y][0]

            histogram[gray] += 1

    # Probability Distribution
    total_pixels = width * height

    probability = [0] * 256

    for i in range(256):
        probability[i] = histogram[i] / total_pixels

    # CDF
    cdf = [0] * 256

    cdf[0] = probability[0]

    for i in range(1, 256):
        cdf[i] = cdf[i - 1] + probability[i]

    # Mapping
    result = Image.new("RGB", (width, height))
    result_pixels = result.load()

    for y in range(height):
        for x in range(width):

            gray = pixels[x, y][0]

            new_gray = int(cdf[gray] * 255)

            result_pixels[x, y] = (
                new_gray,
                new_gray,
                new_gray
            )

    return result


FILTERS = {

    "Original": lambda im: im,

    "Magic Color": magic_color,

    "Grayscale": grayscale,

    "Histogram Equalization": histogram_equalization,

    "Black & White": black_and_white,

    "Lighten": lighten,

    "Darken": darken,

    "Denoise": denoise,

    "Sharpen": unsharp,

    "Auto Deskew": auto_deskew,

    "Auto Crop": auto_document_crop,
}


# ============================================================
#  PAGE OBJECT
# ============================================================
class Page:
    def __init__(self, image: Image.Image, name: str = "Page"):
        self.original = image.copy()
        self.image = image.copy()
        self.name = name
        self.history = [image.copy()]
        self.future = []
        self.annotations = []  # list of dicts
        self.ocr_text = ""

    def push(self, img):
        self.history.append(img.copy())
        if len(self.history) > 30:
            self.history.pop(0)
        self.future.clear()
        self.image = img

    def undo(self):
        if len(self.history) > 1:
            self.future.append(self.history.pop())
            self.image = self.history[-1].copy()

    def redo(self):
        if self.future:
            img = self.future.pop()
            self.history.append(img.copy())
            self.image = img.copy()


# ============================================================
#  MAIN APP
# ============================================================
class CamScannerProV3:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.geometry("1400x880")

        self.settings = self._load_settings()
        self.theme_name = self.settings.get("theme", "Dark")
        self.lang = self.settings.get("lang", "en")
        self.theme = THEMES[self.theme_name]

        self.pages: list[Page] = []
        self.current_index = -1
        self.zoom = 1.0
        self.tk_image = None

        # annotation state
        self.annot_mode = None  # None | "draw" | "rect" | "arrow" | "text" | "highlight" | "crop"
        self.annot_color = "#ff3b30"
        self.annot_size = 3
        self._draw_start = None
        self._tmp_shape = None

        self.cap = None  # webcam

        self._build_ui()
        self._bind_shortcuts()

        if DND_AVAILABLE:
            self.root.drop_target_register(DND_FILES)
            self.root.dnd_bind("<<Drop>>", self._on_drop)

        self._toast(f"{APP_NAME} v{APP_VERSION} ready")

    # ---------- settings ----------
    def _load_settings(self):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_settings(self):
        try:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    # ---------- UI ----------
    def _build_ui(self):
        T = self.theme
        self.root.configure(bg=T["bg"])

        # ---- menubar ----
        menubar = tk.Menu(self.root)
        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="Open Image…",  command=self.open_images,  accelerator="Ctrl+O")
        m_file.add_command(label="Capture from Camera", command=self.open_camera_dialog)
        m_file.add_command(label="Paste from Clipboard", command=self.paste_clipboard, accelerator="Ctrl+V")
        m_file.add_separator()
        m_file.add_command(label="Save Project…", command=self.save_project, accelerator="Ctrl+S")
        m_file.add_command(label="Load Project…", command=self.load_project)
        m_file.add_separator()
        m_file.add_command(label="Export PDF…",     command=self.export_pdf)
        m_file.add_command(label="Export ZIP…",     command=self.export_zip)
        m_file.add_command(label="Export OCR Text", command=self.export_ocr_text)
        m_file.add_separator()
        m_file.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=m_file)

        m_edit = tk.Menu(menubar, tearoff=0)
        m_edit.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        m_edit.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        m_edit.add_separator()
        m_edit.add_command(label="Rotate 90° CW",  command=lambda: self.transform("rot_cw"),  accelerator="R")
        m_edit.add_command(label="Rotate 90° CCW", command=lambda: self.transform("rot_ccw"), accelerator="L")
        m_edit.add_command(label="Flip Horizontal", command=lambda: self.transform("flip_h"))
        m_edit.add_command(label="Flip Vertical",   command=lambda: self.transform("flip_v"))
        m_edit.add_separator()
        m_edit.add_command(label="Crop (drag on canvas)", command=lambda: self.set_mode("crop"))
        m_edit.add_command(label="Add Watermark…",        command=self.add_watermark)
        m_edit.add_command(label="Add Signature…",        command=self.add_signature)
        menubar.add_cascade(label="Edit", menu=m_edit)

        m_tools = tk.Menu(menubar, tearoff=0)
        m_tools.add_command(label="OCR (extract text)",   command=self.run_ocr)
        m_tools.add_command(label="Detect QR / Barcode",  command=self.detect_qr)
        m_tools.add_command(label="Auto Deskew",          command=lambda: self.apply_filter("Auto Deskew"))
        m_tools.add_command(label="Auto Crop Document",   command=lambda: self.apply_filter("Auto Crop"))
        menubar.add_cascade(label="Tools", menu=m_tools)

        m_view = tk.Menu(menubar, tearoff=0)
        for name in THEMES:
            m_view.add_command(label=f"Theme: {name}",
                               command=lambda n=name: self.set_theme(n))
        m_view.add_separator()
        m_view.add_command(label="Language: English", command=lambda: self.set_lang("en"))
        m_view.add_command(label="Language: العربية", command=lambda: self.set_lang("ar"))
        menubar.add_cascade(label="View", menu=m_view)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label="Keyboard Shortcuts", command=self.show_shortcuts)
        m_help.add_command(label="About",              command=self.show_about)
        menubar.add_cascade(label="Help", menu=m_help)
        self.root.config(menu=menubar)

        # ---- top toolbar ----
        top = tk.Frame(self.root, bg=T["panel"], height=52)
        top.pack(side="top", fill="x")
        self._tb_btn(top, "📂 Open",      self.open_images)
        self._tb_btn(top, "📷 Camera",    self.open_camera_dialog)
        self._tb_btn(top, "📋 Paste",     self.paste_clipboard)
        self._tb_sep(top)
        self._tb_btn(top, "↶ Undo",       self.undo)
        self._tb_btn(top, "↷ Redo",       self.redo)
        self._tb_sep(top)
        self._tb_btn(top, "✂ Crop",       lambda: self.set_mode("crop"))
        self._tb_btn(top, "✏ Draw",       lambda: self.set_mode("draw"))
        self._tb_btn(top, "▭ Rect",       lambda: self.set_mode("rect"))
        self._tb_btn(top, "➤ Arrow",      lambda: self.set_mode("arrow"))
        self._tb_btn(top, "🖍 Highlight",  lambda: self.set_mode("highlight"))
        self._tb_btn(top, "🅰 Text",       lambda: self.set_mode("text"))
        self._tb_btn(top, "🎨 Color",     self.pick_color)
        self._tb_sep(top)
        self._tb_btn(top, "🔍+", lambda: self.set_zoom(self.zoom * 1.2))
        self._tb_btn(top, "🔍-", lambda: self.set_zoom(self.zoom / 1.2))
        self._tb_btn(top, "⛶ Fit", self.fit_zoom)
        self._tb_sep(top)
        self._tb_btn(top, "💾 PDF", self.export_pdf, primary=True)

        # ---- main split ----
        main = tk.Frame(self.root, bg=T["bg"])
        main.pack(fill="both", expand=True)

        # left: queue
        left = tk.Frame(main, bg=T["panel"], width=210)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Label(left, text="Pages", bg=T["panel"], fg=T["text"],
                 font=("Segoe UI", 11, "bold")).pack(pady=8)
        self.queue_canvas = tk.Canvas(left, bg=T["panel"], highlightthickness=0)
        sb = ttk.Scrollbar(left, orient="vertical", command=self.queue_canvas.yview)
        self.queue_frame = tk.Frame(self.queue_canvas, bg=T["panel"])
        self.queue_frame.bind("<Configure>",
                              lambda e: self.queue_canvas.configure(scrollregion=self.queue_canvas.bbox("all")))
        self.queue_canvas.create_window((0, 0), window=self.queue_frame, anchor="nw")
        self.queue_canvas.configure(yscrollcommand=sb.set)
        self.queue_canvas.pack(side="left", fill="both", expand=True, padx=4)
        sb.pack(side="right", fill="y")

        qbtns = tk.Frame(left, bg=T["panel"])
        qbtns.pack(fill="x", pady=4)
        self._tb_btn(qbtns, "▲", lambda: self.move_page(-1), small=True)
        self._tb_btn(qbtns, "▼", lambda: self.move_page(1),  small=True)
        self._tb_btn(qbtns, "🗑", self.remove_page,           small=True)

        # center: canvas
        center = tk.Frame(main, bg=T["bg"])
        center.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(center, bg=T["panel2"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=8, pady=8)
        self.canvas.bind("<ButtonPress-1>",   self._on_canvas_press)
        self.canvas.bind("<B1-Motion>",       self._on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_canvas_release)

        # right: filters + adjustments
        right = tk.Frame(main, bg=T["panel"], width=290)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        tk.Label(right, text="Filters", bg=T["panel"], fg=T["text"],
                 font=("Segoe UI", 11, "bold")).pack(pady=(8, 4))
        fwrap = tk.Frame(right, bg=T["panel"])
        fwrap.pack(fill="x", padx=6)
        for i, name in enumerate(FILTERS):
            b = tk.Button(fwrap, text=name, relief="flat",
                          bg=T["panel2"], fg=T["text"], bd=0,
                          activebackground=T["primary"],
                          activeforeground="white",
                          command=lambda n=name: self.apply_filter(n))
            b.grid(row=i // 2, column=i % 2, sticky="ew", padx=3, pady=3)
            fwrap.grid_columnconfigure(i % 2, weight=1)

        tk.Label(right, text="Adjustments", bg=T["panel"], fg=T["text"],
                 font=("Segoe UI", 11, "bold")).pack(pady=(14, 4))
        self.adj_vars = {}
        for label, key, default, frm, to in [
            ("Brightness",  "bright",  1.0, 0.2, 2.0),
            ("Contrast",    "contr",   1.0, 0.2, 2.5),
            ("Saturation",  "sat",     1.0, 0.0, 2.5),
            ("Sharpness",   "sharp",   1.0, 0.0, 3.0),
            ("Gamma",       "gamma",   1.0, 0.3, 2.5),
        ]:
            self._slider(right, label, key, default, frm, to)

        tk.Button(right, text="Apply Adjustments",
                  bg=T["primary"], fg="white", bd=0, relief="flat",
                  activebackground=T["accent"],
                  command=self.apply_adjustments).pack(fill="x", padx=8, pady=8)
        tk.Button(right, text="Reset",
                  bg=T["panel2"], fg=T["text"], bd=0, relief="flat",
                  command=self.reset_image).pack(fill="x", padx=8)

        # ---- status bar ----
        self.status = tk.Label(self.root, text="Ready", anchor="w",
                               bg=T["panel2"], fg=T["muted"],
                               font=("Segoe UI", 9))
        self.status.pack(side="bottom", fill="x")

    def _tb_btn(self, parent, text, cmd, primary=False, small=False):
        T = self.theme
        bg = T["primary"] if primary else T["panel2"]
        fg = "white" if primary else T["text"]
        b = tk.Button(parent, text=text, command=cmd, relief="flat", bd=0,
                      bg=bg, fg=fg, activebackground=T["accent"],
                      activeforeground="white",
                      padx=8 if small else 12, pady=4 if small else 6,
                      font=("Segoe UI", 9 if small else 10))
        b.pack(side="left", padx=3, pady=6)
        return b

    def _tb_sep(self, parent):
        tk.Frame(parent, width=1, bg=self.theme["border"]).pack(side="left", fill="y", padx=4, pady=8)

    def _slider(self, parent, label, key, default, frm, to):
        T = self.theme
        f = tk.Frame(parent, bg=T["panel"])
        f.pack(fill="x", padx=8, pady=2)
        tk.Label(f, text=label, bg=T["panel"], fg=T["muted"],
                 font=("Segoe UI", 9), anchor="w").pack(fill="x")
        var = tk.DoubleVar(value=default)
        self.adj_vars[key] = var
        s = ttk.Scale(f, from_=frm, to=to, variable=var, orient="horizontal")
        s.pack(fill="x")

    def _bind_shortcuts(self):
        self.root.bind("<Control-o>", lambda e: self.open_images())
        self.root.bind("<Control-v>", lambda e: self.paste_clipboard())
        self.root.bind("<Control-s>", lambda e: self.save_project())
        self.root.bind("<Control-z>", lambda e: self.undo())
        self.root.bind("<Control-y>", lambda e: self.redo())
        self.root.bind("<Delete>",    lambda e: self.remove_page())
        self.root.bind("r",           lambda e: self.transform("rot_cw"))
        self.root.bind("l",           lambda e: self.transform("rot_ccw"))
        self.root.bind("<plus>",      lambda e: self.set_zoom(self.zoom * 1.2))
        self.root.bind("<minus>",     lambda e: self.set_zoom(self.zoom / 1.2))

    # ---------- file ops ----------
    def open_images(self):
        paths = filedialog.askopenfilenames(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.tiff *.webp")])
        for p in paths:
            try:
                img = Image.open(p).convert("RGB")
                self.pages.append(Page(img, os.path.basename(p)))
            except Exception as e:
                messagebox.showerror("Error", f"Cannot open {p}: {e}")
        if paths:
            self.current_index = len(self.pages) - 1
            self.refresh_queue()
            self.show_current()

    def paste_clipboard(self):
        try:
            img = ImageGrab.grabclipboard()
            if isinstance(img, Image.Image):
                self.pages.append(Page(img.convert("RGB"), "Clipboard"))
                self.current_index = len(self.pages) - 1
                self.refresh_queue()
                self.show_current()
                self._toast("Pasted from clipboard")
            else:
                messagebox.showinfo("Clipboard", "No image in clipboard.")
        except Exception as e:
            messagebox.showerror("Clipboard", str(e))

    def _on_drop(self, event):
        files = self.root.tk.splitlist(event.data)
        for p in files:
            try:
                img = Image.open(p).convert("RGB")
                self.pages.append(Page(img, os.path.basename(p)))
            except Exception:
                pass
        self.current_index = len(self.pages) - 1
        self.refresh_queue()
        self.show_current()

    # ---------- camera ----------
    def open_camera_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("Camera Capture")
        win.configure(bg=self.theme["bg"])
        lbl = tk.Label(win, bg="black")
        lbl.pack(padx=8, pady=8)

        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW if os.name == "nt" else 0)
        if not cap.isOpened():
            messagebox.showerror("Camera", "Cannot open camera.")
            win.destroy()
            return

        state = {"frame": None}

        def loop():
            ok, frame = cap.read()
            if ok:
                state["frame"] = frame
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                im = Image.fromarray(rgb).resize((640, 480))
                tkim = ImageTk.PhotoImage(im)
                lbl.configure(image=tkim)
                lbl.image = tkim
            if win.winfo_exists():
                win.after(30, loop)

        def capture():
            f = state.get("frame")
            if f is not None:
                self.pages.append(Page(cv_to_pil(f), "Camera"))
                self.current_index = len(self.pages) - 1
                self.refresh_queue()
                self.show_current()
                self._toast("Captured")

        def close():
            cap.release()
            win.destroy()

        bf = tk.Frame(win, bg=self.theme["bg"])
        bf.pack(pady=6)
        self._tb_btn(bf, "📸 Capture", capture, primary=True)
        self._tb_btn(bf, "Close", close)
        win.protocol("WM_DELETE_WINDOW", close)
        loop()

    # ---------- queue ----------
    def refresh_queue(self):
        for w in self.queue_frame.winfo_children():
            w.destroy()
        for i, p in enumerate(self.pages):
            thumb = p.image.copy()
            thumb.thumbnail((170, 170))
            tkim = ImageTk.PhotoImage(thumb)
            bg = self.theme["primary"] if i == self.current_index else self.theme["panel2"]
            f = tk.Frame(self.queue_frame, bg=bg, padx=2, pady=2)
            f.pack(fill="x", pady=3, padx=4)
            l = tk.Label(f, image=tkim, bg=bg)
            l.image = tkim
            l.pack()
            tk.Label(f, text=f"{i+1}. {p.name[:18]}",
                     bg=bg, fg=self.theme["text"],
                     font=("Segoe UI", 8)).pack()
            f.bind("<Button-1>", lambda e, idx=i: self.select_page(idx))
            l.bind("<Button-1>", lambda e, idx=i: self.select_page(idx))

    def select_page(self, idx):
        self.current_index = idx
        self.refresh_queue()
        self.show_current()

    def move_page(self, delta):
        i = self.current_index
        j = i + delta
        if 0 <= i < len(self.pages) and 0 <= j < len(self.pages):
            self.pages[i], self.pages[j] = self.pages[j], self.pages[i]
            self.current_index = j
            self.refresh_queue()
            self.show_current()

    def remove_page(self):
        if 0 <= self.current_index < len(self.pages):
            self.pages.pop(self.current_index)
            self.current_index = max(0, self.current_index - 1)
            if not self.pages:
                self.current_index = -1
                self.canvas.delete("all")
            self.refresh_queue()
            self.show_current()

    # ---------- canvas / display ----------
    def current_page(self) -> Page | None:
        if 0 <= self.current_index < len(self.pages):
            return self.pages[self.current_index]
        return None

    def show_current(self):
        self.canvas.delete("all")
        p = self.current_page()
        if not p:
            self.status.config(text="No image")
            return
        w, h = p.image.size
        cw, ch = self.canvas.winfo_width() or 800, self.canvas.winfo_height() or 600
        if self.zoom <= 0:
            self.zoom = min(cw / w, ch / h, 1.0)
        nw, nh = max(1, int(w * self.zoom)), max(1, int(h * self.zoom))
        disp = p.image.resize((nw, nh), Image.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(disp)
        self.canvas.create_image(cw // 2, ch // 2, image=self.tk_image)
        self.status.config(
            text=f"{p.name}  |  {w}×{h}  |  zoom {int(self.zoom*100)}%  "
                 f"|  page {self.current_index+1}/{len(self.pages)}"
                 f"  |  mode: {self.annot_mode or 'view'}")

    def set_zoom(self, z):
        self.zoom = max(0.1, min(z, 5.0))
        self.show_current()

    def fit_zoom(self):
        self.zoom = 0
        self.show_current()

    # ---------- transforms ----------
    def transform(self, op):
        p = self.current_page()
        if not p:
            return
        img = p.image
        if op == "rot_cw":
            img = img.rotate(-90, expand=True)
        elif op == "rot_ccw":
            img = img.rotate(90, expand=True)
        elif op == "flip_h":
            img = ImageOps.mirror(img)
        elif op == "flip_v":
            img = ImageOps.flip(img)
        p.push(img)
        self.refresh_queue()
        self.show_current()

    # ---------- filters / adjustments ----------
    def apply_filter(self, name):
        p = self.current_page()
        if not p:
            return
        try:
            img = FILTERS[name](p.image)
            p.push(img.convert("RGB"))
            self.refresh_queue()
            self.show_current()
            self._toast(f"Applied: {name}")
        except Exception as e:
            messagebox.showerror("Filter", str(e))

    def apply_adjustments(self):
        p = self.current_page()
        if not p:
            return
        img = p.image
        v = self.adj_vars
        brightness_value = int((v["bright"].get() - 1.0) * 100)

        img = manual_brightness(img, brightness_value)

        img = manual_contrast(img, v["contr"].get())
        img = ImageEnhance.Color(img).enhance(v["sat"].get())
        img = ImageEnhance.Sharpness(img).enhance(v["sharp"].get())
        img = adjust_gamma(img, v["gamma"].get())
        p.push(img)
        self.refresh_queue()
        self.show_current()

    def reset_image(self):
        p = self.current_page()
        if not p:
            return
        p.push(p.original.copy())
        for v in self.adj_vars.values():
            v.set(1.0)
        self.refresh_queue()
        self.show_current()

    # ---------- annotation ----------
    def set_mode(self, m):
        self.annot_mode = m
        self.status.config(text=f"Mode: {m}")

    def pick_color(self):
        c = colorchooser.askcolor(self.annot_color)[1]
        if c:
            self.annot_color = c

    def _canvas_to_image_coords(self, x, y):
        p = self.current_page()
        if not p:
            return None
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        w, h = p.image.size
        nw, nh = int(w * self.zoom), int(h * self.zoom)
        ox, oy = (cw - nw) // 2, (ch - nh) // 2
        ix, iy = (x - ox) / self.zoom, (y - oy) / self.zoom
        if 0 <= ix <= w and 0 <= iy <= h:
            return ix, iy
        return None

    def _on_canvas_press(self, e):
        if not self.annot_mode:
            return
        self._draw_start = (e.x, e.y)

    def _on_canvas_drag(self, e):
        if not self._draw_start or not self.annot_mode:
            return
        if self._tmp_shape:
            self.canvas.delete(self._tmp_shape)
        x0, y0 = self._draw_start
        if self.annot_mode in ("rect", "crop", "highlight"):
            color = self.annot_color
            stipple = "gray50" if self.annot_mode == "highlight" else ""
            self._tmp_shape = self.canvas.create_rectangle(
                x0, y0, e.x, e.y, outline=color, width=2,
                fill=color if self.annot_mode == "highlight" else "",
                stipple=stipple)
        elif self.annot_mode == "arrow":
            self._tmp_shape = self.canvas.create_line(
                x0, y0, e.x, e.y, fill=self.annot_color, width=3, arrow=tk.LAST)
        elif self.annot_mode == "draw":
            self.canvas.create_line(x0, y0, e.x, e.y,
                                    fill=self.annot_color, width=self.annot_size,
                                    capstyle=tk.ROUND, smooth=True)
            self._draw_start = (e.x, e.y)

    def _on_canvas_release(self, e):
        if not self.annot_mode or not self._draw_start:
            return
        x0, y0 = self._draw_start
        p = self.current_page()
        if p:
            a = self._canvas_to_image_coords(x0, y0)
            b = self._canvas_to_image_coords(e.x, e.y)
            if a and b:
                ax, ay = a
                bx, by = b
                if self.annot_mode == "crop":
                    box = (int(min(ax, bx)), int(min(ay, by)),
                           int(max(ax, bx)), int(max(ay, by)))
                    if box[2] - box[0] > 5 and box[3] - box[1] > 5:
                        p.push(p.image.crop(box))
                else:
                    img = p.image.copy()
                    d = ImageDraw.Draw(img, "RGBA")
                    if self.annot_mode == "rect":
                        d.rectangle((ax, ay, bx, by), outline=self.annot_color, width=4)
                    elif self.annot_mode == "highlight":
                        d.rectangle((ax, ay, bx, by),
                                    fill=self.annot_color + "55"
                                    if len(self.annot_color) == 7 else self.annot_color)
                    elif self.annot_mode == "arrow":
                        d.line((ax, ay, bx, by), fill=self.annot_color, width=5)
                        # arrow head
                        import math
                        ang = math.atan2(by - ay, bx - ax)
                        s = 18
                        d.polygon([
                            (bx, by),
                            (bx - s * math.cos(ang - 0.4), by - s * math.sin(ang - 0.4)),
                            (bx - s * math.cos(ang + 0.4), by - s * math.sin(ang + 0.4)),
                        ], fill=self.annot_color)
                    elif self.annot_mode == "text":
                        txt = simpledialog.askstring("Text", "Enter text:")
                        if txt:
                            try:
                                font = ImageFont.truetype("arial.ttf", 28)
                            except Exception:
                                font = ImageFont.load_default()
                            d.text((ax, ay), txt, fill=self.annot_color, font=font)
                    p.push(img)
                self.refresh_queue()
                self.show_current()
        self._draw_start = None
        self._tmp_shape = None

    # ---------- watermark / signature ----------
    def add_watermark(self):
        p = self.current_page()
        if not p:
            return
        text = simpledialog.askstring("Watermark", "Watermark text:")
        if not text:
            return
        img = p.image.copy().convert("RGBA")
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        size = max(20, img.size[0] // 18)
        try:
            font = ImageFont.truetype("arial.ttf", size)
        except Exception:
            font = ImageFont.load_default()
        bbox = d.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text(((img.size[0] - tw) // 2, (img.size[1] - th) // 2),
               text, fill=(255, 255, 255, 110), font=font)
        out = Image.alpha_composite(img, overlay).convert("RGB")
        p.push(out)
        self.refresh_queue()
        self.show_current()

    def add_signature(self):
        path = filedialog.askopenfilename(
            title="Pick signature PNG (transparent)",
            filetypes=[("PNG", "*.png")])
        if not path:
            return
        p = self.current_page()
        if not p:
            return
        sig = Image.open(path).convert("RGBA")
        sig.thumbnail((p.image.size[0] // 4, p.image.size[1] // 4))
        img = p.image.copy().convert("RGBA")
        img.paste(sig, (img.size[0] - sig.size[0] - 30,
                        img.size[1] - sig.size[1] - 30), sig)
        p.push(img.convert("RGB"))
        self.refresh_queue()
        self.show_current()

    # ---------- OCR / QR ----------
    def run_ocr(self):
        if not OCR_AVAILABLE:
            messagebox.showwarning("OCR", "Install pytesseract + Tesseract OCR engine.")
            return
        p = self.current_page()
        if not p:
            return
        try:
            text = pytesseract.image_to_string(p.image)
            p.ocr_text = text
            self._show_text_dialog("OCR Result", text)
        except Exception as e:
            messagebox.showerror("OCR", str(e))

    def detect_qr(self):
        p = self.current_page()
        if not p:
            return
        results = []
        if ZBAR_AVAILABLE:
            for d in zbar_decode(p.image):
                results.append(f"[{d.type}] {d.data.decode('utf-8', 'ignore')}")
        else:
            det = cv2.QRCodeDetector()
            data, pts, _ = det.detectAndDecode(pil_to_cv(p.image))
            if data:
                results.append(f"[QR] {data}")
        self._show_text_dialog("QR / Barcode",
                               "\n".join(results) if results else "Nothing found.")

    def _show_text_dialog(self, title, text):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=self.theme["bg"])
        win.geometry("600x500")
        t = tk.Text(win, wrap="word", bg=self.theme["panel2"], fg=self.theme["text"])
        t.insert("1.0", text)
        t.pack(fill="both", expand=True, padx=8, pady=8)
        bf = tk.Frame(win, bg=self.theme["bg"])
        bf.pack(fill="x")
        tk.Button(bf, text="Copy",
                  command=lambda: (self.root.clipboard_clear(),
                                   self.root.clipboard_append(text),
                                   self._toast("Copied"))).pack(side="left", padx=6, pady=6)
        tk.Button(bf, text="Save .txt",
                  command=lambda: self._save_text(text)).pack(side="left", padx=6)

    def _save_text(self, text):
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            self._toast("Saved")

    def export_ocr_text(self):
        if not OCR_AVAILABLE:
            messagebox.showwarning("OCR", "Install pytesseract first.")
            return
        if not self.pages:
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text", "*.txt")])
        if not path:
            return
        out = []
        for i, p in enumerate(self.pages):
            try:
                t = pytesseract.image_to_string(p.image)
            except Exception as e:
                t = f"[error: {e}]"
            out.append(f"--- Page {i+1}: {p.name} ---\n{t}\n")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(out))
        self._toast("OCR text exported")

    # ---------- export ----------
    def export_pdf(self):
        if not self.pages:
            messagebox.showinfo("Export", "No pages.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf",
                                            filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        size_name = simpledialog.askstring("Page size",
                                           "A4 / A5 / Letter / Legal:",
                                           initialvalue="A4") or "A4"
        page_size = PAGE_SIZES.get(size_name, A4)
        c = pdf_canvas.Canvas(path, pagesize=page_size)
        pw, ph = page_size
        tmp = "_tmp_export.jpg"
        for p in self.pages:
            img = p.image.copy()
            img.thumbnail((2480, 3508))  # cap to ~A4@300dpi
            img.save(tmp, "JPEG", quality=88)
            iw, ih = img.size
            ratio = min(pw / iw, ph / ih)
            w, h = iw * ratio, ih * ratio
            c.drawImage(tmp, (pw - w) / 2, (ph - h) / 2, width=w, height=h)
            c.showPage()
        c.save()
        if os.path.exists(tmp):
            os.remove(tmp)
        self._toast("PDF exported")

    def export_zip(self):
        if not self.pages:
            return
        path = filedialog.asksaveasfilename(defaultextension=".zip",
                                            filetypes=[("ZIP", "*.zip")])
        if not path:
            return
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for i, p in enumerate(self.pages):
                buf = io.BytesIO()
                p.image.save(buf, "JPEG", quality=90)
                z.writestr(f"page_{i+1:03d}.jpg", buf.getvalue())
        self._toast("ZIP exported")

    # ---------- project ----------
    def save_project(self):
        if not self.pages:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csproj",
                                            filetypes=[("CamScanner Project", "*.csproj")])
        if not path:
            return
        data = {"app": APP_NAME, "version": APP_VERSION, "pages": []}
        for p in self.pages:
            buf = io.BytesIO()
            p.image.save(buf, "PNG")
            data["pages"].append({
                "name": p.name,
                "img": base64.b64encode(buf.getvalue()).decode("ascii"),
                "ocr": p.ocr_text,
            })
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        self._toast("Project saved")

    def load_project(self):
        path = filedialog.askopenfilename(filetypes=[("CamScanner Project", "*.csproj")])
        if not path:
            return
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.pages.clear()
        for item in data.get("pages", []):
            raw = base64.b64decode(item["img"])
            img = Image.open(io.BytesIO(raw)).convert("RGB")
            page = Page(img, item.get("name", "Page"))
            page.ocr_text = item.get("ocr", "")
            self.pages.append(page)
        self.current_index = 0 if self.pages else -1
        self.refresh_queue()
        self.show_current()
        self._toast("Project loaded")

    # ---------- undo/redo ----------
    def undo(self):
        p = self.current_page()
        if p:
            p.undo()
            self.refresh_queue()
            self.show_current()

    def redo(self):
        p = self.current_page()
        if p:
            p.redo()
            self.refresh_queue()
            self.show_current()

    # ---------- theme / lang ----------
    def set_theme(self, name):
        self.theme_name = name
        self.theme = THEMES[name]
        self.settings["theme"] = name
        self._save_settings()
        # rebuild UI for clean restyle
        for w in self.root.winfo_children():
            w.destroy()
        self._build_ui()
        self.refresh_queue()
        self.show_current()

    def set_lang(self, lang):
        self.lang = lang
        self.settings["lang"] = lang
        self._save_settings()
        self._toast(f"Language: {lang}")

    # ---------- misc ----------
    def show_shortcuts(self):
        text = (
            "Ctrl+O    Open images\n"
            "Ctrl+V    Paste from clipboard\n"
            "Ctrl+S    Save project\n"
            "Ctrl+Z    Undo\n"
            "Ctrl+Y    Redo\n"
            "Delete    Remove current page\n"
            "R / L     Rotate CW / CCW\n"
            "+ / -     Zoom in / out\n"
        )
        messagebox.showinfo("Shortcuts", text)

    def show_about(self):
        messagebox.showinfo(
            "About",
            f"{APP_NAME} v{APP_VERSION}\n"
            "Built for Ahmed Abou Elazm\n\n"
            "OCR, QR/Barcode, Auto-crop, Auto-deskew,\n"
            "Annotations, Multi-page PDF, Project save/load.")

    def _toast(self, msg):
        self.status.config(text=msg)
        self.root.after(4000,
                        lambda: self.status.config(text="Ready"))


# ============================================================
#  MAIN
# ============================================================
if __name__ == "__main__":
    if DND_AVAILABLE:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()
    app = CamScannerProV3(root)
    root.mainloop()
