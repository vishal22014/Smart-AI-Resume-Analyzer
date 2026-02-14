
from PIL import Image

def process_logo(input_path, output_path, target_color):
    img = Image.open(input_path)
    img = img.convert("RGBA")
    datas = img.getdata()

    new_data = []
    for item in datas:
        # Check if pixel is black (background)
        # Using a slightly higher threshold to catch compression artifacts if any
        if item[0] < 50 and item[1] < 50 and item[2] < 50:
            # Make background transparent
            new_data.append((255, 255, 255, 0))
        else:
            # It's part of the logo -> Recolor it to target color
            # We apply the target color with full opacity
            new_data.append((target_color[0], target_color[1], target_color[2], 255))

    img.putdata(new_data)
    img.save(output_path, "PNG")
    print(f"Saved processed logo to {output_path}")

if __name__ == "__main__":
    # Target color: Electric Blue #2E86DE -> (46, 134, 222)
    process_logo("logo.png.jpeg", "logo_colored.png", (46, 134, 222))
