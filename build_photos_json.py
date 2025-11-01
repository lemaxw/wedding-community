#!/usr/bin/env python3
import os
import json
from datetime import datetime
from pathlib import Path
from PIL import Image, ExifTags

# ==== CONFIGURATION ====
IMAGE_DIR = "images"
VIDEO_DIR = "videos"
THUMB_DIR = "thumbnails"
OUTPUT_FILE = "data/photos.json"
THUMB_SIZE = (150, 150)
MAX_DIMENSION = 5000  # longest side limit in pixels

# Create directories if missing
os.makedirs(THUMB_DIR, exist_ok=True)
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

def get_exif_date(image_path):
    """Try to extract the original photo date from EXIF metadata."""
    try:
        img = Image.open(image_path)
        exif = img._getexif()
        if exif:
            for k, v in exif.items():
                tag = ExifTags.TAGS.get(k)
                if tag == "DateTimeOriginal":
                    return datetime.strptime(v, "%Y:%m:%d %H:%M:%S").strftime("%Y-%m-%d")
    except Exception:
        pass
    return None

def get_file_date(path):
    """Fallback: use filesystem modification date."""
    ts = os.path.getmtime(path)
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d")

def resize_image_if_needed(image_path):
    """Resize image if longer side > MAX_DIMENSION, maintaining aspect ratio."""
    try:
        img = Image.open(image_path)
        width, height = img.size
        if max(width, height) > MAX_DIMENSION:
            if width > height:
                new_width = MAX_DIMENSION
                new_height = int((MAX_DIMENSION / width) * height)
            else:
                new_height = MAX_DIMENSION
                new_width = int((MAX_DIMENSION / height) * width)

            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            img.save(image_path)
            print(f"📏 Resized: {os.path.basename(image_path)} -> {new_width}x{new_height}")
        else:
            print(f"✅ No resize needed: {os.path.basename(image_path)}")
    except Exception as e:
        print(f"⚠️ Error resizing {image_path}: {e}")

def make_thumbnail(image_path, thumb_path):
    """Create thumbnail image."""
    try:
        img = Image.open(image_path)
        img.thumbnail(THUMB_SIZE)
        img.save(thumb_path)
        print(f"🖼️ Thumbnail created: {thumb_path}")
    except Exception as e:
        print(f"⚠️ Error creating thumbnail for {image_path}: {e}")

def process_images():
    entries = []
    for file in os.listdir(IMAGE_DIR):
        if file.lower().endswith((".jpg", ".jpeg", ".png", ".bmp")):
            full_path = os.path.join(IMAGE_DIR, file)
            thumb_path = os.path.join(THUMB_DIR, file)
            date_str = get_exif_date(full_path) or get_file_date(full_path)
            resize_image_if_needed(full_path)
            make_thumbnail(full_path, thumb_path)
            entries.append({
                "file": file,
                "date": date_str,
                "type": "image",
                "datetime": datetime.strptime(date_str, "%Y-%m-%d")
            })
    return entries

def process_videos():
    entries = []
    for file in os.listdir(VIDEO_DIR):
        if file.lower().endswith((".mp4", ".mov", ".avi", ".mkv")):
            full_path = os.path.join(VIDEO_DIR, file)
            date_str = get_file_date(full_path)
            entries.append({
                "file": file,
                "date": date_str,
                "type": "video",
                "datetime": datetime.strptime(date_str, "%Y-%m-%d")
            })
    return entries

def main():
    all_entries = process_images() + process_videos()

    # --- Sort: first by date DESC, then by filename ASC ---
    all_entries.sort(key=lambda e: (e["datetime"], e["file"].lower()), reverse=False)
    all_entries.sort(key=lambda e: e["datetime"], reverse=True)  # Ensure correct precedence

    # --- Group by year ---
    data = {}
    for e in all_entries:
        year = e["date"].split("-")[0]
        entry = {"file": e["file"], "date": e["date"]}
        if e["type"] == "video":
            entry["type"] = "video"
        data.setdefault(year, []).append(entry)

    # Sort years descending
    sorted_data = dict(sorted(data.items(), key=lambda x: x[0], reverse=True))

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted_data, f, indent=2, ensure_ascii=False)

    print(f"\n✅ JSON created and sorted: {OUTPUT_FILE}")
    print(json.dumps(sorted_data, indent=2))

if __name__ == "__main__":
    main()
