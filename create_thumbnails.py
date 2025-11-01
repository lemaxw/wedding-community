import os
from PIL import Image

def create_thumbnails(source_dir, thumbnail_dir, size=(150, 150)):
    # Create the thumbnails directory if it doesn't exist
    os.makedirs(thumbnail_dir, exist_ok=True)

    # List all files in the source directory
    files = os.listdir(source_dir)

    for file in files:
        # Check if the file is an image (basic check for common extensions)
        if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            try:
                # Open the image file
                image_path = os.path.join(source_dir, file)
                img = Image.open(image_path)

                # Create the thumbnail
                img.thumbnail(size)

                # Save the thumbnail to the specified directory
                thumbnail_path = os.path.join(thumbnail_dir, file)
                img.save(thumbnail_path)

                print(f"Thumbnail created: {thumbnail_path}")
            except Exception as e:
                print(f"Error processing {file}: {e}")

# Example usage
source_directory = "./s3/new"       # Directory with original images
thumbnail_directory = "./s3/thumbnails"  # Directory to save thumbnails
thumbnail_size = (250, 250)         # Size of the thumbnails (width, height)

create_thumbnails(source_directory, thumbnail_directory, thumbnail_size)
