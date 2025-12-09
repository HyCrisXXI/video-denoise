# Frame Denoise Tool Suite

A professional desktop application designed to extract pristine, high-resolution static backgrounds from video sequences. It combines computer vision algorithms for stabilization with state-of-the-art AI upscaling to separate static backgrounds from moving elements (such as snow, rain, or crowds).

![Status](https://img.shields.io/badge/Status-Active-success)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Key Features

*   **Extraction & Denoising**:
    *   **Advanced Stabilization**: Utilizes SIFT features + RANSAC Homography to perfectly align frames, handling complex camera zooms and rotations.
    *   **Artifact Removal**: Applies Temporal Median Filtering to remove moving objects particles, resulting in a clean background.
*   **AI Upscaling**:
    *   **RealESRGAN (NCNN)**: Integrated support for high-fidelity anime and texture upscaling (4x).
    *   **Standard Models**: Includes FSRCNN and EDSR for versatility.
*   **Post-Processing**:
    *   **Smart Sharpening**: Enhanced Unsharp Masking technique.
    *   **Adaptive HDR**: CLAHE-based local contrast enhancement.
*   **Modern Interface**:
    *   Bilingual support (**English / Spanish**).
    *   Sleek Dark Mode GUI using CustomTkinter.
    *   Multi-threaded architecture for smooth performance.

## 🚀 Quick Start

### Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/HyCrisXXI/video-denoise.git
    cd video-denoise
    ```

2.  **Set up the environment**:
    ```bash
    # Windows (PowerShell)
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

### Usage

Run the application:
```bash
python main.py
```

1.  **Tab 1: Extractor**: Select a folder of video frames. The tool will align them (handling zoom in/out) and generate a clean median frame.
2.  **Tab 2: AI Upscale**: Enhance the resolution of your result using specialized AI models.
3.  **Tab 3: Enhance**: Apply final polish with sharpness and HDR filters.

## 🛠️ Tech Stack

*   **Core**: Python 3.10+, NumPy
*   **Computer Vision**: OpenCV (Sift, Homography, Lanczos4)
*   **AI/ML**: RealESRGAN (NCNN Vulkan), OpenCV DNN
*   **UI**: CustomTkinter
