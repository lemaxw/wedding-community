import os
from PIL import Image

def resize_image(image_path, max_pixels):
    img = Image.open(image_path)
    width, height = img.size
    aspect_ratio = width / height

    if width + height > max_pixels:
        if aspect_ratio > 1:
            new_width = int(max_pixels / (1 + (1 / aspect_ratio)))
            new_height = int(new_width / aspect_ratio)
        else:
            new_height = int(max_pixels / (1 + aspect_ratio))
            new_width = int(new_height * aspect_ratio)

        img = img.resize((new_width, new_height))
        img.save(image_path)
        print(f"Image saved: {image_path}, {width}x{height} to {new_width}x{new_height}")



def list_files(source_dir, max_pixels=5000):
    # List all files in the source directory
    files = os.listdir(source_dir)

    for file in files:
        # Check if the file is an image (basic check for common extensions)
        if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            try:
                # Open the image file
                image_path = os.path.join(source_dir, file)
                resize_image(image_path, max_pixels)
            except Exception as e:
                print(f"Error processing {file}: {e}")

# Example usage
source_directory = "./s3/new"       # Directory with original images

list_files(source_directory)
