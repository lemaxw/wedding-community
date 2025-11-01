# 💍 Maya & Max Wedding Photo Album

A simple static web gallery to showcase our wedding photos and videos — built with pure HTML, CSS, and JavaScript, hosted on AWS S3 + CloudFront.

![screenshot](docs/preview.png)

---

## 🌸 Features

- 🖼️ Dynamic photo & video gallery loaded from `data/photos.json`
- 📅 Each photo shows its date on hover
- 🔍 Popup lightbox with left/right navigation and keyboard control
- 🪶 Fully static (no backend), deployable to AWS S3 + CloudFront
- 🧭 Automatically generates thumbnails and metadata with Python

---

## 🧰 Project Structure

```mermaid
graph TD
    A["📁 wedding-album/"]
    A --> AS3["📁 S3/"]    
    AS3 --> B["📄 index.html"]
    AS3 --> C["📁 css/"]
    C --> C1["🎨 style.css"]
    AS3 --> D["📁 js/"]
    D --> D1["🧠 script.js"]
    AS3 --> E["📁 data/"]
    E --> E1["📄 photos.json (generated)"]
    AS3 --> F["📁 images/ (full size)"]
    AS3 --> G["📁 thumbnails/ (150x150)"]
    AS3 --> H["📁 videos/"]
    A --> I["⚙️ build_photos_json.py"]
    A --> J["☁️ sync-s3.sh"]
    A --> K["📄 .gitignore"]
    A --> L["📄 LICENSE"]
    A --> M["📄 README.md"]
```



---

## 🧮 Generating Photos JSON

Use the Python script to scan `images/` and `videos/`, create thumbnails, and generate `data/photos.json`.

```bash
python3 build_photos_json.py
```

This will:

Resize large images (>5000px)

Create 150x150 thumbnails

Write data/photos.json grouped by year and sorted by date

## ☁️ Deployment (AWS S3 + CloudFront)

Set your environment variables:

```bash
export AWS_WEDDING_BUCKET=s3://wedding.lemaxw.xyz
export AWS_WEDDING_DISTRIBUTION_CLOUDFRONT_ID=E123ABC456
export AWS_PROFILE=myawsprofile
```

Then sync your static site:

```bash
./sync-s3.sh
```

---

## 🖋 License
This project is licensed under the MIT License

---

## ❤️ Credits

Created with love by Maya & Max,
Georgia & Israel, 2024 🌿