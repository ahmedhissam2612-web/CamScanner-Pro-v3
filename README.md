# 📄 Cam Scanner Pro v3.0

A full-featured desktop document digitization and image processing suite built with **Python**, **OpenCV**, **Pillow**, **Tkinter**, and **ReportLab**.

---

## ✨ Key Features

- **Smart Document Detection & Correction:**
  - **Auto-Crop:** Automated 4-point contour detection and geometric perspective transformation using Canny edge detection (`cv2.warpPerspective`).
  - **Auto-Deskew:** Text orientation angle detection and automatic rotation correction using Otsu thresholding and `minAreaRect`.
- **Custom & Built-in Image Filters (11 Modes):**
  - *Magic Color, Grayscale, Black & White Thresholding, Histogram Equalization (CDF implemented from scratch), Non-Local Means Denoising, Unsharp Masking, Lighten/Darken.*
- **Fine-Grained Adjustments:** Real-time sliders for Brightness, Contrast, Saturation, Sharpness, and Gamma correction.
- **OCR & Barcode Recognition:** Extract text from scanned pages via **Tesseract OCR** and decode **QR codes / Barcodes**.
- **Multi-Page Workflow & Annotations:**
  - Live webcam capture, clipboard paste, drag-and-drop support, and page reordering.
  - Built-in annotation tools (Freehand Draw, Rectangle, Arrow, Highlight, Text, Watermark, and Transparent PNG Signature).
  - Full **Undo / Redo** state history (up to 30 steps).
- **Multi-Format Export & Serialization:** Export documents to **PDF** (A4, A5, Letter, Legal), **ZIP** archives, plain text (`.txt`), or save/reload editable project files (`.csproj`).
- **5 Built-in UI Themes:** Dark, Light, Sepia, Forest, and Ocean.

---

## 🛠️ Tech Stack

- **Language:** Python 3
- **Computer Vision & Image Processing:** OpenCV (`cv2`), Pillow (`PIL`), NumPy
- **GUI Framework:** Tkinter, `tkinterdnd2`
- **Document & Text Extraction:** ReportLab, PyTesseract, PyZbar

---

## 🚀 Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/ahmedhissam2612-web/CamScanner-Pro-v3.git](https://github.com/ahmedhissam2612-web/CamScanner-Pro-v3.git)
   cd CamScanner-Pro-v3

  Install dependencies:

    pip install -r requirements.txt
(Optional: Install Tesseract OCR on your system to enable text extraction).

Run the application:

    python camSanner.py

👨‍💻 Author
Ahmed Hossam Abou Elazm

GitHub: @ahmedhissam2612-web

LinkedIn: Ahmed Abou Elazm



جهزتلك كل الملفات والنصوص المطلوبة لمشروع **Cam Scanner Pro v3.0** بناءً على الكود الفعلي بتاعك، عشان ترفعه على GitHub بشكل احترافي يبهر أي حد يفتح البروفايل بتاعك.

امشي على الخطوات دي بالترتيب:

---

### الخطوة 1: تجهيز المجلد والملفات على جهازك

افتح المجلد اللي فيه ملف `camSanner.py`، واعمل جواه الملفين دول (تقدر تعملهم في VS Code):

#### 1. ملف `requirements.txt`

اعمل ملف جديد اسمه `requirements.txt` وانسخ جواه المكتبات الأساسية اللي الكود بتاعك بيحتاجها:

```text
numpy
opencv-python
Pillow
reportlab
tkinterdnd2
pytesseract
pyzbar

```

#### 2. ملف `.gitignore`

اعمل ملف جديد اسمه `.gitignore` (نقطة في الأول) وحط فيه السطور دي عشان ما ترفعش ملفات مؤقتة ملهاش لازمة:

```text
__pycache__/
*.pyc
_tmp_export.jpg
.vscode/

```

---

### الخطوة 2: إنشاء المستودع (Repository) على GitHub

1. ادخل على [github.com/new](https://github.com/new).
2. املأ البيانات دي بالظبط:
* **Repository name:** `CamScanner-Pro-v3`
* **Description:** `Desktop document digitization suite with Auto-Crop, Auto-Deskew, custom image processing filters, OCR, QR decoding, and multi-page PDF export built with Python & OpenCV.`
* **Visibility:** اختر **Public**.
* **لا تعلم** على أي اختيار من اختيارات إضافة README أو gitignore (سيبهم فاضيين عشان هنرفعهم من جهازك).


3. اضغط **Create repository**.

---

### الخطوة 3: أوامر الرفع من VS Code

افتح مجلد المشروع في **VS Code**، افتح الـ Terminal (`Ctrl + ~`)، وانسخ الأوامر دي ونفذها ورا بعض:

```bash
git init
git add .
git commit -m "Initial commit: Cam Scanner Pro v3.0"
git branch -M main
git remote add origin https://github.com/ahmedhissam2612-web/CamScanner-Pro-v3.git
git push -u origin main

```

*(لو طلب منك تسجيل دخول في المتصفح وافق عليه، وهيرفع الملفات فوراً).*

---

### الخطوة 4: إضافة واجهة المشروع (`README.md`) وصور البرنامج

بعد ما الملفات تترفع، ارجع لصفحة المشروع على GitHub:

1. اضغط على زر **Add a README** (أو اعمل ملف `README.md` في VS Code وارفعه).
2. انسخ الكود ده بالكامل وحطه جوه ملف `README.md`:

```markdown
# 📄 Cam Scanner Pro v3.0

A full-featured desktop document digitization and image processing suite built with **Python**, **OpenCV**, **Pillow**, **Tkinter**, and **ReportLab**.

---

## ✨ Key Features

- **Smart Document Detection & Correction:**
  - **Auto-Crop:** Automated 4-point contour detection and geometric perspective transformation using Canny edge detection (`cv2.warpPerspective`).
  - **Auto-Deskew:** Text orientation angle detection and automatic rotation correction using Otsu thresholding and `minAreaRect`.
- **Custom & Built-in Image Filters (11 Modes):**
  - *Magic Color, Grayscale, Black & White Thresholding, Histogram Equalization (CDF implemented from scratch), Non-Local Means Denoising, Unsharp Masking, Lighten/Darken.*
- **Fine-Grained Adjustments:** Real-time sliders for Brightness, Contrast, Saturation, Sharpness, and Gamma correction.
- **OCR & Barcode Recognition:** Extract text from scanned pages via **Tesseract OCR** and decode **QR codes / Barcodes**.
- **Multi-Page Workflow & Annotations:**
  - Live webcam capture, clipboard paste, drag-and-drop support, and page reordering.
  - Built-in annotation tools (Freehand Draw, Rectangle, Arrow, Highlight, Text, Watermark, and Transparent PNG Signature).
  - Full **Undo / Redo** state history (up to 30 steps).
- **Multi-Format Export & Serialization:** Export documents to **PDF** (A4, A5, Letter, Legal), **ZIP** archives, plain text (`.txt`), or save/reload editable project files (`.csproj`).
- **5 Built-in UI Themes:** Dark, Light, Sepia, Forest, and Ocean.

---

## 🛠️ Tech Stack

- **Language:** Python 3
- **Computer Vision & Image Processing:** OpenCV (`cv2`), Pillow (`PIL`), NumPy
- **GUI Framework:** Tkinter, `tkinterdnd2`
- **Document & Text Extraction:** ReportLab, PyTesseract, PyZbar

---

## 🚀 Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/ahmedhissam2612-web/CamScanner-Pro-v3.git](https://github.com/ahmedhissam2612-web/CamScanner-Pro-v3.git)
   cd CamScanner-Pro-v3

```

2. **Install dependencies:**
```bash
pip install -r requirements.txt

```


*(Optional: Install [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) on your system to enable text extraction).*
3. **Run the application:**
```bash
python camSanner.py

```



---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl + O` | Open images |
| `Ctrl + V` | Paste from clipboard |
| `Ctrl + S` | Save project (`.csproj`) |
| `Ctrl + Z` / `Ctrl + Y` | Undo / Redo |
| `R` / `L` | Rotate 90° CW / CCW |
| `+` / `-` | Zoom In / Out |
| `Delete` | Remove current page |

---

## 👨‍💻 Author

**Ahmed Hossam Abou Elazm**

* GitHub: [@ahmedhissam2612-web](https://github.com/ahmedhissam2612-web)
* LinkedIn: [Ahmed Abou Elazm](https://www.google.com/search?q=https://www.linkedin.com/in/ahmed-abou-elazm-b24a4235b)

```

---

### الخطوة 5: اللمسة الأخيرة (إضافة لقطات الشاشة وتثبيت المشروع)
1. **إضافة صور للبرنامج:** شغل البرنامج على جهازك، خد صورتين (Screenshot) وهو شغال (واحدة قبل الفلتر وواحدة بعد Auto-Crop أو Magic Color). افتح تعديل ملف `README.md` على موقع GitHub واسحب الصورتين جواه في أي مكان، GitHub هيرفعهم ويعملهم رابط تلقائي!
2. **تثبيت المشروع في البروفايل:** روح لصفحة بروفايلك الرئيسية `[github.com/ahmedhissam2612-web](https://github.com/ahmedhissam2612-web)`، اضغط **Customize your pins**، وعلم صح على `CamScanner-Pro-v3` عشان يظهر في واجهة حسابك.

ابدأ نفذ الخطوات دي، ولو ظهرلك أي خطأ في الـ Terminal ابعتهولي فوراً!

```
