(() => {
  const shouldRecordWebcam = document.body.dataset.recordWebcam === "1";
  const carousel = document.getElementById("movieCarousel");
  const prevBtn = document.getElementById("carouselPrev");
  const nextBtn = document.getElementById("carouselNext");
  const cards = document.querySelectorAll(".movie-card");
  const movieDetailModal = document.getElementById("movieDetailModal");
  const closeMovieDetailModal = document.getElementById("closeMovieDetailModal");
  const movieDetailTitle = document.getElementById("movieDetailTitle");
  const movieDetailMeta = document.getElementById("movieDetailMeta");
  const movieDetailDescription = document.getElementById("movieDetailDescription");
  const movieDetailReviewsList = document.getElementById("movieDetailReviewsList");

  const csrfToken = document.cookie
    .split(";")
    .map((value) => value.trim())
    .find((entry) => entry.startsWith("csrftoken="))
    ?.split("=")[1];

  cards.forEach((card) => {
    card.addEventListener("click", async () => {
      const id = card.dataset.movieId;

      if (movieDetailTitle) {
        movieDetailTitle.textContent = card.dataset.title;
      }
      if (movieDetailMeta) {
        movieDetailMeta.textContent = `${card.dataset.year} • ${card.dataset.genre}`;
      }
      if (movieDetailDescription) {
        movieDetailDescription.textContent = card.dataset.description;
      }

      try {
        await fetch(`/api/movies/${id}/select/`, {
          method: "POST",
          headers: {
            "X-CSRFToken": csrfToken,
          },
        });
      } catch (err) {
        console.error("Could not log movie selection", err);
      }

      try {
        const response = await fetch(`/api/movies/${id}/reviews/`);
        const data = await response.json();
        if (movieDetailReviewsList) {
          movieDetailReviewsList.innerHTML = "";
        }
        const reviews = data.reviews || [];
        reviews.forEach((review) => {
          const item = document.createElement("li");
          const pill = document.createElement("span");
          pill.className = `pill ${String(review.sentiment || "neutral").toLowerCase()}`;
          pill.textContent = review.sentiment || "neutral";
          item.appendChild(pill);
          item.append(` ${review.text || ""}`);
          if (movieDetailReviewsList) {
            movieDetailReviewsList.appendChild(item);
          }
        });
        if (reviews.length === 0) {
          const item = document.createElement("li");
          item.textContent = "No reviews available.";
          if (movieDetailReviewsList) {
            movieDetailReviewsList.appendChild(item);
          }
        }
      } catch (err) {
        console.error("Could not load reviews", err);
      }

      if (movieDetailModal) {
        movieDetailModal.hidden = false;
        movieDetailModal.setAttribute("aria-hidden", "false");
      }
    });
  });

  if (closeMovieDetailModal && movieDetailModal) {
    closeMovieDetailModal.addEventListener("click", () => {
      movieDetailModal.hidden = true;
      movieDetailModal.setAttribute("aria-hidden", "true");
    });
    movieDetailModal.addEventListener("click", (event) => {
      if (event.target === movieDetailModal) {
        movieDetailModal.hidden = true;
        movieDetailModal.setAttribute("aria-hidden", "true");
      }
    });
  }

  if (carousel && prevBtn && nextBtn) {
    const scrollByCards = (direction) => {
      const cardWidth = cards[0]?.getBoundingClientRect().width || 220;
      const offset = (cardWidth + 13) * 2;
      const maxScrollLeft = carousel.scrollWidth - carousel.clientWidth;
      const tolerance = 4;

      if (direction > 0 && carousel.scrollLeft >= maxScrollLeft - tolerance) {
        carousel.scrollTo({ left: 0, behavior: "smooth" });
        return;
      }
      if (direction < 0 && carousel.scrollLeft <= tolerance) {
        carousel.scrollTo({ left: maxScrollLeft, behavior: "smooth" });
        return;
      }

      carousel.scrollBy({ left: direction * offset, behavior: "smooth" });
    };
    prevBtn.addEventListener("click", () => scrollByCards(-1));
    nextBtn.addEventListener("click", () => scrollByCards(1));
  }

  if (shouldRecordWebcam) {
    const sessionStamp = Date.now();
    const activeRecorders = [];
    const uploadClipChunk = async (blob, endpoint, filenamePrefix) => {
      const formData = new FormData();
      formData.append("clip", blob, `${filenamePrefix}-${sessionStamp}.webm`);
      formData.append("session_stamp", String(sessionStamp));
      formData.append("csrfmiddlewaretoken", csrfToken || "");
      try {
        await fetch(endpoint, {
          method: "POST",
          body: formData,
          headers: {
            "X-CSRFToken": csrfToken,
          },
        });
      } catch (err) {
        console.error(`Failed to upload clip chunk to ${endpoint}`, err);
      }
    };

    const finalizeClip = (endpoint) => {
      const formData = new FormData();
      formData.append("session_stamp", String(sessionStamp));
      formData.append("csrfmiddlewaretoken", csrfToken || "");

      let sent = false;
      try {
        if (navigator.sendBeacon) {
          sent = navigator.sendBeacon(endpoint, formData);
        }
      } catch (err) {
        sent = false;
      }

      if (!sent) {
        fetch(endpoint, {
          method: "POST",
          body: formData,
          headers: {
            "X-CSRFToken": csrfToken,
          },
          keepalive: true,
        }).catch(() => {
          console.warn(`Could not finalize recording at ${endpoint}`);
        });
      }
    };

    const startRecorder = (stream, endpoint, finalizeEndpoint, filenamePrefix) => {
      if (typeof MediaRecorder === "undefined") {
        console.warn("MediaRecorder not supported in this browser.");
        return null;
      }

      let recorder;
      try {
        recorder = new MediaRecorder(stream, { mimeType: "video/webm" });
      } catch (err) {
        try {
          recorder = new MediaRecorder(stream);
        } catch (innerErr) {
          console.error(`Could not start MediaRecorder for ${endpoint}`, innerErr);
          return null;
        }
      }

      recorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          uploadClipChunk(event.data, endpoint, filenamePrefix);
        }
      };
      recorder.onerror = (event) => {
        console.error(`Recorder error on ${endpoint}`, event);
      };
      recorder.onstop = () => {
        finalizeClip(finalizeEndpoint);
      };
      // Chunk uploads for reliability; server appends into one file per session.
      recorder.start(3000);
      activeRecorders.push(recorder);
      return recorder;
    };

    let stoppedAll = false;
    const stopAllRecorders = () => {
      if (stoppedAll) {
        return;
      }
      stoppedAll = true;
      activeRecorders.forEach((recorder) => {
        if (recorder && recorder.state !== "inactive") {
          try {
            recorder.requestData();
          } catch (err) {}
          recorder.stop();
        }
      });
    };

    let screenCaptureStarted = false;
    const startScreenCapture = () => {
      if (screenCaptureStarted) {
        return;
      }
      navigator.mediaDevices
        .getDisplayMedia({ video: true, audio: false })
        .then((stream) => {
          screenCaptureStarted = true;
          const hiddenScreenPreview = document.createElement("video");
          hiddenScreenPreview.autoplay = true;
          hiddenScreenPreview.muted = true;
          hiddenScreenPreview.playsInline = true;
          hiddenScreenPreview.style.display = "none";
          hiddenScreenPreview.srcObject = stream;
          document.body.appendChild(hiddenScreenPreview);

          const recorder = startRecorder(
            stream,
            "/api/screen/upload/",
            "/api/screen/finalize/",
            "screen-clip",
          );
          stream.getVideoTracks().forEach((track) => {
            track.addEventListener("ended", () => {
              screenCaptureStarted = false;
              if (recorder && recorder.state !== "inactive") {
                recorder.stop();
              }
            });
          });
        })
        .catch(() => {
          console.warn("Screen recording permission denied or blocked.");
        });
    };

    const startScreenCaptureOnUserGesture = () => {
      const once = () => {
        startScreenCapture();
      };
      document.addEventListener("click", once, { once: true });
      document.addEventListener("keydown", once, { once: true });
    };

    navigator.mediaDevices
      .getUserMedia({ video: true, audio: false })
      .then((stream) => {
        const hiddenPreview = document.createElement("video");
        hiddenPreview.autoplay = true;
        hiddenPreview.muted = true;
        hiddenPreview.playsInline = true;
        hiddenPreview.style.display = "none";
        hiddenPreview.srcObject = stream;
        document.body.appendChild(hiddenPreview);
        startRecorder(
          stream,
          "/api/webcam/upload/",
          "/api/webcam/finalize/",
          "webcam-clip",
        );
      })
      .catch(() => {
        console.warn("Camera permission denied or unavailable.");
      });

    window.addEventListener("pagehide", stopAllRecorders);
    window.addEventListener("beforeunload", stopAllRecorders);

    startScreenCapture();
    startScreenCaptureOnUserGesture();
  }
})();
