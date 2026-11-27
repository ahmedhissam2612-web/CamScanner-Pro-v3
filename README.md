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



جهزتلك كل الملفات والنصوص المطلوبة لمشروع **
```
