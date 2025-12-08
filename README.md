# Video Frame Denoise & Background Extractor

A powerful desktop tool to extract clean, high-resolution backgrounds from video frames. It uses computer vision algorithms to stabilize camera movement (even with zoom!) and remove moving objects (like snow, rain, or people), resulting in a pristine static image.

## Features

*   **Advanced Stabilization**: Uses **SIFT** features + **RANSAC** + **Homography** to perfectly align frames, even with complex camera zooms and rotations.
*   **Smart Zoom Handling**:
    *   **Zoom In Mode**: Preserves maximum resolution by anchoring to the last frame.
    *   **Zoom Out Mode**: Anchors to the first frame.
*   **Object Removal**: Applies **Temporal Median Filtering** to remove moving elements (particles, pedestrians, cars), leaving only the static background.
*   **High-Quality Output**: Uses **Lanczos-4 Interpolation** for professional-grade sharpness.
*   **Modern GUI**:
    *   Built with **CustomTkinter** for a premium "Glass" look (Windows 11 style).
    *   Dark Mode interface.
    *   Real-time progress logging.
    *   Threaded processing (doesn't freeze the app).

## Tech Stack

*   **Python 3.10+**
*   **OpenCV Connect**: Computer Vision Core (Scale-Invariant Feature Transform, Warping).
*   **NumPy**: Matrix operations for high-performance pixel stacking.
*   **CustomTkinter**: Modern UI wrapper for Tcl/Tk.

## Installation

1. **Clone the repository**:
    ```bash
    git clone https://github.com/HyCrisXXI/video-denoise.git
    cd video-denoise
    ```

2. **Create and activate the virtual environment**

    If the `.venv` folder doesn't exist, create it:

    * **Windows:**
        ```powershell
        python -m venv .venv
        ```
    * **macOS / Linux:**
        ```bash
        python3 -m venv .venv
        ```

    Then, activate the virtual environment:

    * **Windows (PowerShell):**
        ```powershell
        .\.venv\Scripts\Activate.ps1
        ```
    * **macOS / Linux:**
        ```bash
        source .venv/bin/activate
        ```

3. **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Extract Frames**: First, convert your video into a sequence of images (frames). You can use FFMPEG or any online tool.
2.  **Run the App**:
    ```bash
    python gui.py
    ```
3.  **In the App**:
    *   **Select Input**: Choose the folder containing your extracted frames.
        > **Note**: Ensure your files are named sequentially (e.g., `frame_001.png`, `frame_002.png`) so the tool processes them in the correct order.
    *   **Zoom Mode**: Toggle "Zoom In" if the camera gets closer, or "Zoom Out" if it pulls back.
    *   **Process**: Click "PROCESAR". The AI will align and clean the images.
    *   **Save**: When finished, a dialog will appear to save your clean PNG.

## Troubleshooting

*   **Windows Security**: If saving to "Documents" fails, try saving to a non-protected folder like "Desktop" or your Project folder, or allow `python.exe` in Windows Ransomware Protection.
