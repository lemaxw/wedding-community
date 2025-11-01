document.addEventListener('DOMContentLoaded', async () => {
    const galleryContainer = document.getElementById('gallery-container');
    const popup = document.getElementById('popup');
    const popupImg = document.getElementById('popup-img');
    const popupVideo = document.getElementById('popup-video');
    const closeBtn = document.querySelector('.close');
    const leftArrow = document.querySelector('.left-arrow');
    const rightArrow = document.querySelector('.right-arrow');

    let mediaElements = [];
    let currentIndex = -1;

    // --- Load photos from JSON ---
    const response = await fetch('data/photos.json');
    const data = await response.json();

    for (const year of Object.keys(data).sort((a, b) => b - a)) {
        const section = document.createElement('div');
        section.classList.add('year-section');

        const title = document.createElement('h2');
        title.textContent = year;
        title.classList.add('year-title');
        section.appendChild(title);

        const gallery = document.createElement('div');
        gallery.classList.add('gallery');

        data[year].forEach(item => {
            // --- wrapper for each media item ---
            const wrapper = document.createElement('div');
            wrapper.classList.add('gallery-item');

            let media;
            if (item.type === 'video') {
                media = document.createElement('video');
                media.src = `videos/${item.file}`;
                media.dataset.full = `videos/${item.file}`;
                media.classList.add('video-thumb');
                media.alt = item.date;
                media.addEventListener('loadeddata', () => {
                    media.currentTime = 0;
                    media.pause();
                });
            } else {
                media = document.createElement('img');
                media.src = `thumbnails/${item.file}`;
                media.dataset.full = `images/${item.file}`;
                media.alt = item.date;
            }

            // --- date overlay ---
            const dateOverlay = document.createElement('div');
            dateOverlay.classList.add('date-overlay');
            dateOverlay.textContent = item.date;

            wrapper.appendChild(media);
            wrapper.appendChild(dateOverlay);
            gallery.appendChild(wrapper);
            mediaElements.push(media);
        });

        section.appendChild(gallery);
        galleryContainer.appendChild(section);
    }

    // === Popup & navigation (rest of your existing logic) ===
    function showMedia(index) {
        const media = mediaElements[index];
        const fullSrc = media.getAttribute('data-full');

        if (media.tagName === 'IMG') {
            popupImg.src = fullSrc;
            popupImg.alt = media.alt;
            popupImg.style.display = 'block';
            popupVideo.style.display = 'none';
        } else {
            popupVideo.src = fullSrc;
            popupVideo.style.display = 'block';
            popupImg.style.display = 'none';
        }

        popup.style.display = 'flex';
        currentIndex = index;
    }

    function nextMedia() {
        currentIndex = (currentIndex + 1) % mediaElements.length;
        showMedia(currentIndex);
    }

    function previousMedia() {
        currentIndex = (currentIndex - 1 + mediaElements.length) % mediaElements.length;
        showMedia(currentIndex);
    }

    mediaElements.forEach((media, index) => {
        media.addEventListener('click', () => showMedia(index));
    });

    closeBtn.addEventListener('click', () => {
        popup.style.display = 'none';
        popupImg.style.display = 'none';
        popupVideo.style.display = 'none';
        popupVideo.pause();
    });

    popup.addEventListener('click', (e) => {
        if (e.target === popup) {
            popup.style.display = 'none';
            popupImg.style.display = 'none';
            popupVideo.style.display = 'none';
            popupVideo.pause();
        }
    });

    leftArrow.addEventListener('click', previousMedia);
    rightArrow.addEventListener('click', nextMedia);

    document.addEventListener('keydown', (e) => {
        if (popup.style.display === 'flex') {
            if (e.key === 'ArrowRight') nextMedia();
            if (e.key === 'ArrowLeft') previousMedia();
            if (e.key === 'Escape') {
                popup.style.display = 'none';
                popupVideo.pause();
            }
        }
    });
});
