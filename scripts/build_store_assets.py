import os
import sys
from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtGui import QColor, QGuiApplication, QImage, QPainter


def generate_assets(source_path="billtracker.png", output_dir="Assets"):
    """Generates the required Microsoft Store image assets using PyQt6."""
    if not os.path.exists(source_path):
        print(f"Error: Source image '{source_path}' not found.")
        sys.exit(1)

    print(f"Loading source image: {source_path}")
    source_image = QImage(source_path)
    if source_image.isNull():
        print("Error: Failed to load source image. Ensure it is a valid PNG.")
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)
    print(f"Target directory: {output_dir}")

    # App theme background color
    bg_color = QColor("#0f172a")

    # Define asset specifications: (filename, canvas_width, canvas_height, icon_fit_size, use_background)
    specs = [
        ("StoreLogo.png", 50, 50, 40, False),
        ("Square44x44Logo.png", 44, 44, 36, False),
        ("Square150x150Logo.png", 150, 150, 120, False),
        ("Wide310x150Logo.png", 310, 150, 100, True),
        ("SplashScreen.png", 620, 300, 150, True),
    ]

    for filename, w, h, fit_size, use_bg in specs:
        # Create target image canvas
        canvas = QImage(w, h, QImage.Format.Format_ARGB32)
        if use_bg:
            canvas.fill(bg_color)
        else:
            canvas.fill(Qt.GlobalColor.transparent)

        # Scale source image to fit the spec size
        scaled_icon = source_image.scaled(
            fit_size,
            fit_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        # Draw the scaled icon onto the center of the canvas
        painter = QPainter(canvas)
        x = (w - scaled_icon.width()) // 2
        y = (h - scaled_icon.height()) // 2
        painter.drawImage(QPoint(x, y), scaled_icon)
        painter.end()

        # Save to file
        target_path = os.path.join(output_dir, filename)
        if canvas.save(target_path):
            print(f"  Generated: {target_path} ({w}x{h})")
        else:
            print(f"  Error saving: {target_path}")

    print("Store assets generation complete!")


if __name__ == "__main__":
    # QGuiApplication is required to perform QPainter operations correctly
    # Use sys.argv, but make sure to disable any actual GUI window creation (headless operations)
    app = QGuiApplication(sys.argv)
    
    # Get current directory and project root directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    source = os.path.join(project_root, "billtracker.png")
    output = os.path.join(project_root, "Assets")
    
    generate_assets(source, output)
