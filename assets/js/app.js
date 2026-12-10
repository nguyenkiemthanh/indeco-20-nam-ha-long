(function () {
  "use strict";

  const welcomeOverlay = document.getElementById("welcome-overlay");
  const openMemoryBtn = document.getElementById("open-memory-btn");
  const replayWelcomeBtn = document.getElementById("replay-welcome-btn");

  const galleryGrid = document.getElementById("gallery-grid");
  const filterBtns = document.querySelectorAll(".filter-btn");
  const heroPhotoCount = document.getElementById("hero-photo-count");
  const countAll = document.getElementById("count-all");
  const countTapThe = document.getElementById("count-tap-the");
  const countGala = document.getElementById("count-gala");

  const lightbox = document.getElementById("lightbox");
  const lbBackdrop = document.getElementById("lightbox-backdrop");
  const lbClose = document.getElementById("lb-close");
  const lbPrev = document.getElementById("lb-prev");
  const lbNext = document.getElementById("lb-next");
  const lbImg = document.getElementById("lb-img");
  const lbCaption = document.getElementById("lb-caption");
  const lbCounter = document.getElementById("lb-counter");
  const lbCategory = document.getElementById("lb-category");
  const lbDownload = document.getElementById("lb-download");
  const lbStage = document.getElementById("lightbox-stage");

  const copyLinkBtn = document.getElementById("copy-link-btn");
  const toastEl = document.getElementById("toast");
  const bgMusic = document.getElementById("bg-music");
  const musicToggle = document.getElementById("music-toggle");
  const musicLabel = document.getElementById("music-label");

  let allPhotos = [];
  let visiblePhotos = [];
  let currentIndex = 0;
  let toastTimer = null;
  let touchStartX = 0;

  function showToast(msg) {
    toastEl.textContent = msg;
    toastEl.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toastEl.hidden = true;
    }, 2800);
  }

  function syncMusicUI(isPlaying) {
    if (!musicToggle || !musicLabel) return;
    musicToggle.classList.toggle("is-playing", isPlaying);
    musicToggle.setAttribute("aria-pressed", String(isPlaying));
    musicLabel.textContent = isPlaying ? "Nhạc nền: Đang phát" : "Nhạc nền: Tắt";
  }

  function startMusic() {
    if (!bgMusic) return;
    bgMusic.volume = 0.42;
    const playPromise = bgMusic.play();
    if (playPromise && typeof playPromise.then === "function") {
      playPromise
        .then(() => syncMusicUI(true))
        .catch(() => syncMusicUI(false));
    } else {
      syncMusicUI(true);
    }
  }

  function toggleMusic() {
    if (!bgMusic) return;
    if (bgMusic.paused) {
      startMusic();
    } else {
      bgMusic.pause();
      syncMusicUI(false);
    }
  }

  musicToggle?.addEventListener("click", toggleMusic);

  function closeWelcome() {
    welcomeOverlay.classList.add("is-hidden");
    document.body.classList.remove("modal-open");
    startMusic();
  }

  function openWelcome() {
    welcomeOverlay.classList.remove("is-hidden");
    document.body.classList.add("modal-open");
  }

  if (welcomeOverlay && !welcomeOverlay.classList.contains("is-hidden")) {
    document.body.classList.add("modal-open");
  }

  openMemoryBtn?.addEventListener("click", closeWelcome);
  replayWelcomeBtn?.addEventListener("click", openWelcome);

  function renderGallery(filter) {
    visiblePhotos =
      filter === "all"
        ? allPhotos
        : allPhotos.filter((p) => p.category === filter);

    galleryGrid.innerHTML = "";
    const frag = document.createDocumentFragment();

    visiblePhotos.forEach((photo, idx) => {
      const card = document.createElement("article");
      card.className = "photo-card";
      card.tabIndex = 0;
      card.setAttribute("role", "button");
      card.setAttribute("aria-label", `Xem ảnh: ${photo.title}`);

      const img = document.createElement("img");
      img.src = photo.thumb;
      img.alt = photo.title;
      img.loading = "lazy";
      img.decoding = "async";

      const bar = document.createElement("div");
      bar.className = "photo-card-bar";

      const textWrap = document.createElement("div");
      textWrap.className = "photo-card-text";

      const cat = document.createElement("span");
      cat.className = "photo-card-cat";
      cat.textContent = photo.categoryLabel;

      const title = document.createElement("h3");
      title.className = "photo-card-title";
      title.textContent = photo.title;

      textWrap.appendChild(cat);
      textWrap.appendChild(title);

      const dlLink = document.createElement("a");
      dlLink.className = "card-dl-btn";
      dlLink.href = photo.full;
      dlLink.download = photo.downloadName;
      dlLink.title = "Tải ảnh kỷ niệm";
      dlLink.setAttribute("aria-label", `Tải ảnh ${photo.title}`);
      dlLink.innerHTML =
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>';
      dlLink.addEventListener("click", (e) => {
        e.stopPropagation();
        showToast("Đang tải ảnh kỷ niệm về máy...");
      });

      bar.appendChild(textWrap);
      bar.appendChild(dlLink);

      card.appendChild(img);
      card.appendChild(bar);

      card.addEventListener("click", () => openLightbox(idx));
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openLightbox(idx);
        }
      });

      frag.appendChild(card);
    });

    galleryGrid.appendChild(frag);
  }

  function updateLightbox() {
    const item = visiblePhotos[currentIndex];
    if (!item) return;
    lbImg.src = item.full;
    lbImg.alt = item.title;
    lbCaption.textContent = item.title;
    lbCategory.textContent = item.categoryLabel;
    lbCounter.textContent = `${currentIndex + 1} / ${visiblePhotos.length}`;
    lbDownload.href = item.full;
    lbDownload.download = item.downloadName;
  }

  function openLightbox(index) {
    currentIndex = index;
    updateLightbox();
    lightbox.hidden = false;
    document.body.classList.add("modal-open");
  }

  function closeLightbox() {
    lightbox.hidden = true;
    if (welcomeOverlay.classList.contains("is-hidden")) {
      document.body.classList.remove("modal-open");
    }
  }

  function showPrev() {
    if (!visiblePhotos.length) return;
    currentIndex = (currentIndex - 1 + visiblePhotos.length) % visiblePhotos.length;
    updateLightbox();
  }

  function showNext() {
    if (!visiblePhotos.length) return;
    currentIndex = (currentIndex + 1) % visiblePhotos.length;
    updateLightbox();
  }

  lbClose?.addEventListener("click", closeLightbox);
  lbBackdrop?.addEventListener("click", closeLightbox);
  lbPrev?.addEventListener("click", showPrev);
  lbNext?.addEventListener("click", showNext);
  lbDownload?.addEventListener("click", () => {
    showToast("Đang tải ảnh kỷ niệm chất lượng cao...");
  });

  document.addEventListener("keydown", (e) => {
    if (lightbox.hidden) return;
    if (e.key === "Escape") closeLightbox();
    if (e.key === "ArrowLeft") showPrev();
    if (e.key === "ArrowRight") showNext();
  });

  lbStage?.addEventListener(
    "touchstart",
    (e) => {
      touchStartX = e.changedTouches[0].clientX;
    },
    { passive: true }
  );

  lbStage?.addEventListener(
    "touchend",
    (e) => {
      const diff = e.changedTouches[0].clientX - touchStartX;
      if (Math.abs(diff) > 45) {
        if (diff > 0) showPrev();
        else showNext();
      }
    },
    { passive: true }
  );

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      filterBtns.forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      renderGallery(btn.dataset.filter);
    });
  });

  copyLinkBtn?.addEventListener("click", async () => {
    const shareUrl = window.location.href;
    try {
      await navigator.clipboard.writeText(shareUrl);
      showToast("Đã sao chép đường link để gửi tặng anh chị em INDECO!");
    } catch {
      const input = document.createElement("input");
      input.value = shareUrl;
      document.body.appendChild(input);
      input.select();
      document.execCommand("copy");
      input.remove();
      showToast("Đã sao chép đường link!");
    }
  });

  fetch("assets/data/photos.json")
    .then((res) => res.json())
    .then((data) => {
      allPhotos = data;
      const tapTheCount = allPhotos.filter((p) => p.category === "tap-the-indeco").length;
      const galaCount = allPhotos.filter((p) => p.category === "dem-gala-20-nam").length;

      if (heroPhotoCount) heroPhotoCount.textContent = `${allPhotos.length} Ảnh`;
      if (countAll) countAll.textContent = String(allPhotos.length);
      if (countTapThe) countTapThe.textContent = String(tapTheCount);
      if (countGala) countGala.textContent = String(galaCount);

      renderGallery("all");
    })
    .catch((err) => {
      console.error("Không tải được danh sách ảnh:", err);
      galleryGrid.innerHTML =
        '<p style="text-align:center;color:#526075;">Không thể tải danh sách ảnh. Vui lòng mở qua máy chủ web cục bộ hoặc GitHub Pages.</p>';
    });
})();
