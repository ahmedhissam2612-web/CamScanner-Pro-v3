

# 📄 Cam Scanner Pro v3.0
**An Intelligent Desktop Document Digitization & Computer Vision Suite**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer_Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)](https://opencv.org/)
[![GUI](https://img.shields.io/badge/GUI-Tkinter_%26_DnD-2E8B57?style=for-the-badge)](https://docs.python.org/3/library/tkinter.html)
[![ReportLab](https://img.shields.io/badge/Export-Multi--Page_PDF-D9381E?style=for-the-badge)](https://www.reportlab.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

*Transform raw camera captures and skewed photos into crisp, searchable, multi-page PDF documents using classical computer vision and custom image processing pipelines.*

[Key Features](#-key-features) • [System Architecture](#-system-architecture) • [Screenshots](#-screenshots) • [Quick Start](#-quick-start) • [Shortcuts](#%EF%B8%8F-keyboard-shortcuts)



---

## 🎯 Overview

**Cam Scanner Pro v3.0** is a standalone desktop application built from the ground up to replicate and expand upon mobile document scanning workflows. Engineered with **OpenCV**, **NumPy**, and **Pillow**, it handles perspective distortion, uneven lighting, noise reduction, Optical Character Recognition (OCR), and multi-page document serialization without relying on cloud APIs.

> [!NOTE]
> **100% Offline Processing:** All computer vision transformations, histogram equalizations, and OCR extractions run locally on your machine, ensuring complete document privacy.

---

## 🧠 System Architecture

The following pipeline illustrates how raw input frames pass through geometric correction, enhancement filters, and multi-format serialization:

```mermaid
flowchart LR
    A[📥 Input Source<br/>File / Webcam / Clipboard / DnD] --> B[📐 Geometric Engine<br/>Canny Edge + 4-Point Warp]
    B --> C[🔄 Orientation Engine<br/>Otsu Threshold + Auto-Deskew]
    C --> D[🎨 Enhancement Pipeline<br/>11 Filters + Custom CDF + Gamma]
    D --> E[✍️ Annotation Layer<br/>Shapes / Text / Watermark / PNG Sign]
    E --> F{📤 Export & Extraction}
    F --> G[📑 Multi-Page PDF<br/>A4 / A5 / Letter / Legal]
    F --> H[🔤 Tesseract OCR & QR Decode]
    F --> I[💾 Editable Project .csproj / ZIP]

```

---

## ✨ Key Features

| Module | Capabilities & Algorithms |
| --- | --- |
| **Smart Geometric Correction** | • **Auto-Crop:** Automated 4-point contour extraction and perspective transformation (`cv2.warpPerspective`).<br>

<br>• **Auto-Deskew:** Skew angle estimation via Otsu binarization and minimum-area bounding rectangles (`cv2.minAreaRect`). |
| **Image Processing Engine** | • **11 Filter Modes:** Magic Color, Grayscale, Adaptive B&W Thresholding, Unsharp Masking, Lighten/Darken.<br>

<br>• **Custom CDF Equalization:** Histogram equalization implemented from scratch using Cumulative Distribution Functions.<br>

<br>• **Denoising:** Non-Local Means Denoising (`fastNlMeansDenoisingColored`) for low-light camera captures. |
| **Real-Time Fine Tuning** | • Interactive non-destructive sliders for **Brightness**, **Contrast**, **Saturation**, **Sharpness**, and **Gamma ($\gamma$)** correction. |
| **OCR & Barcode Suite** | • **Text Extraction:** Integrated **Tesseract OCR** engine to convert scanned images into editable `.txt` files.<br>

<br>• **Code Scanner:** Instant decoding of **QR Codes** and 1D/2D barcodes via `PyZbar`. |
| **Multi-Page & Annotations** | • Page reordering, live webcam capture, drag-and-drop (`tkinterdnd2`), and a **30-step Undo/Redo** state stack.<br>

<br>• Built-in markup tools: Freehand pen, arrows, rectangles, highlights, watermarks, and transparent PNG signatures. |
| **UI & Serialization** | • **5 Built-in Themes:** Dark, Light, Sepia, Forest, and Ocean.<br>

<br>• Save and resume full editing sessions using custom `.csproj` archives. |

---

## 📸 Screenshots

<img width="1915" height="975" alt="image" src="https://github.com/user-attachments/assets/57f65036-784e-4d75-8d3c-fb15146dbb93" />
<img width="1911" height="980" alt="image" src="https://github.com/user-attachments/assets/f6652774-8954-4223-a90f-f61816f4801d" />


| Original & Auto-Crop Detection | Enhanced Document & Multi-Page Workspace |
| --- | --- |
|  |  |

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone [https://github.com/ahmedhissam2612-web/CamScanner-Pro-v3.git](https://github.com/ahmedhissam2612-web/CamScanner-Pro-v3.git)
cd CamScanner-Pro-v3

```

### 2. Install Dependencies

```bash
pip install -r requirements.txt

```

> [!TIP]
> To enable **OCR text extraction**, ensure [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) is installed on your system and added to your environment `PATH`.

### 3. Run the Application

```bash
python camSanner.py

```

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action | Shortcut | Action |
| --- | --- | --- | --- |
| `Ctrl + O` | Open image files | `Ctrl + Z` / `Ctrl + Y` | Undo / Redo (up to 30 states) |
| `Ctrl + V` | Paste image from clipboard | `R` / `L` | Rotate 90° Clockwise / Counter-Clockwise |
| `Ctrl + S` | Save editable project (`.csproj`) | `+` / `-` | Zoom In / Zoom Out canvas |
| `Ctrl + E` | Export document to PDF | `Delete` | Remove selected page |

---

## 📁 Repository Structure

```text
CamScanner-Pro-v3/
├── camSanner.py         # Main application entry point, GUI, and CV processing engine
├── requirements.txt     # Python package dependencies
└── README.md            # Project documentation and architecture

```

---

## 👨‍💻 Author & Connect

**Ahmed Hossam Abou Elazm**
- **LinkedIn:** [Ahmed Abou Elazm](https://www.linkedin.com/in/ahmed-abou-elazm-b24a4235b)
- **GitHub:** [@ahmedhissam2612-web](https://github.com/ahmedhissam2612-web)

*Computer Science & Artificial Intelligence Student — KSIU*






