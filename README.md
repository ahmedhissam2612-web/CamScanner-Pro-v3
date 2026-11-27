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
 https://github.com/ahmedhissam2612-web
                                
 LinkedIn: Ahmed Abou Elazm  
https://www.linkedin.com/in/ahmed-abou-elazm-b24a4235b

<img width="1915" height="975" alt="image" src="https://github.com/user-attachments/assets/55bd0151-99fe-44ec-9dd6-26e4c502796d" />

<img width="1911" height="980" alt="image" src="https://github.com/user-attachments/assets/d6c93517-fae1-45ca-b90d-33f1b65ead0f" />



