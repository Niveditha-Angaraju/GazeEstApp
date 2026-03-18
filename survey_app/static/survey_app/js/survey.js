(() => {
<<<<<<< HEAD
  const carousel = document.getElementById("movieCarousel");
  const carouselViewport = document.getElementById("carouselViewport");
  const starRating = document.getElementById("starRating");
  const ratingValue = document.getElementById("ratingValue");
  const ratingChoiceInput = document.getElementById("ratingChoiceInput");
  const endStudyBtn = document.querySelector(".end-study-btn");
  const thankYouUrl = "/thank-you/";
  const searchParams = new URLSearchParams(window.location.search);
  const shouldStartCapture = searchParams.get("start_capture") === "1";
  const controlChannel = "BroadcastChannel" in window ? new BroadcastChannel("survey-capture-control") : null;
  let autoScrollTimer = null;
  let isAnimating = false;
  let selectedRating = Number.parseFloat(ratingChoiceInput?.value || "0") || 0;

  const activateCenterCard = () => {
    if (!carousel) {
      return;
    }
    const all = Array.from(carousel.querySelectorAll(".movie-card"));
    if (all.length === 0) {
      return;
    }

    const viewportRect = (carouselViewport || carousel).getBoundingClientRect();
    const viewportCenterX = viewportRect.left + viewportRect.width / 2;

    let bestCard = all[0];
    let bestDistance = Number.POSITIVE_INFINITY;

    all.forEach((card) => {
      const rect = card.getBoundingClientRect();
      const cardCenterX = rect.left + rect.width / 2;
      const distance = Math.abs(cardCenterX - viewportCenterX);
      if (distance < bestDistance) {
        bestDistance = distance;
        bestCard = card;
      }
    });

    all.forEach((card) => card.classList.remove("active-card"));
    bestCard.classList.add("active-card");
  };

  const startAutoCarousel = () => {
    if (!carousel || carousel.children.length === 0) {
      return;
    }

    const styles = window.getComputedStyle(carousel);
    const parsedGap = parseFloat(styles.columnGap || styles.gap || "0");
    const gap = Number.isFinite(parsedGap) ? parsedGap : 0;

    const getStepPx = () => {
      const first = carousel.firstElementChild;
      if (!first) {
        return 0;
      }
      return first.getBoundingClientRect().width + gap;
    };

    activateCenterCard();
    autoScrollTimer = window.setInterval(() => {
      if (isAnimating) {
        return;
      }
      const first = carousel.firstElementChild;
      const stepPx = getStepPx();
      if (!first || stepPx <= 0) {
        return;
      }

      isAnimating = true;
      carousel.style.transition = "transform 0.65s ease";
      carousel.style.transform = `translate3d(-${stepPx}px, 0, 0)`;

      window.setTimeout(() => {
        carousel.appendChild(first);
        carousel.style.transition = "none";
        carousel.style.transform = "translate3d(0, 0, 0)";
        void carousel.offsetHeight;
        activateCenterCard();
        isAnimating = false;
      }, 650);
    }, 1700);

    window.addEventListener("resize", activateCenterCard);
=======
  const shouldRecordWebcam = document.body.dataset.recordWebcam === "1";
  const carousel = document.getElementById("movieCarousel");
  const cards = document.querySelectorAll(".movie-card");
  const movieDetailModal = document.getElementById("movieDetailModal");
  const closeMovieDetailModal = document.getElementById("closeMovieDetailModal");
  const movieDetailTitle = document.getElementById("movieDetailTitle");
  const movieDetailMeta = document.getElementById("movieDetailMeta");
  const movieDetailDescription = document.getElementById("movieDetailDescription");
  const movieReviewText = document.getElementById("movieReviewText");
  const sentimentOptions = document.getElementById("sentimentOptions");
  const starRating = document.getElementById("starRating");
  const ratingValue = document.getElementById("ratingValue");
  const submitResponseBtn = document.getElementById("submitResponseBtn");
  const responseStatus = document.getElementById("responseStatus");

  let selectedMovieId = null;
  let selectedSentiment = "";
  let selectedRating = 0;
  let activeReview = null;
  let autoScrollTimer = null;
  const carouselCards = Array.from(cards);

  const csrfToken = document.cookie
    .split(";")
    .map((value) => value.trim())
    .find((entry) => entry.startsWith("csrftoken="))
    ?.split("=")[1];

  const syncStatus = (message, isError = false) => {
    if (!responseStatus) {
      return;
    }
    responseStatus.textContent = message;
    responseStatus.style.color = isError ? "#b42318" : "#0e7a58";
  };

  const clearSelections = () => {
    selectedSentiment = "";
    selectedRating = 0;
    activeReview = null;

    if (sentimentOptions) {
      sentimentOptions.querySelectorAll("input[name='sentiment']").forEach((input) => {
        input.checked = false;
      });
    }

    if (starRating) {
      starRating.querySelectorAll(".star").forEach((star) => {
        star.classList.remove("half", "full");
      });
    }

    if (ratingValue) {
      ratingValue.textContent = "0.0 / 5.0";
    }

    updateStarHighlight();
    syncStatus("");
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
  };

  const updateStarHighlight = () => {
    if (!starRating) {
      return;
    }
<<<<<<< HEAD
    starRating.querySelectorAll(".star").forEach((star, idx) => {
=======
    const stars = starRating.querySelectorAll(".star");
    stars.forEach((star, idx) => {
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
      const starValue = idx + 1;
      star.classList.remove("half", "full");
      if (selectedRating >= starValue) {
        star.classList.add("full");
      } else if (selectedRating >= starValue - 0.5) {
        star.classList.add("half");
      }
    });
    if (ratingValue) {
      ratingValue.textContent = `${selectedRating.toFixed(1)} / 5.0`;
    }
<<<<<<< HEAD
    if (ratingChoiceInput) {
      ratingChoiceInput.value = selectedRating > 0 ? selectedRating.toFixed(1) : "";
    }
=======
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
  };

  const buildStarRating = () => {
    if (!starRating) {
      return;
    }
    starRating.innerHTML = "";
    for (let i = 1; i <= 5; i += 1) {
      const star = document.createElement("div");
      star.className = "star";

      const icon = document.createElement("span");
      icon.className = "star-icon";
      icon.textContent = "★";
      star.appendChild(icon);

      const leftHalf = document.createElement("button");
      leftHalf.type = "button";
      leftHalf.className = "star-hit left";
      leftHalf.title = `${(i - 0.5).toFixed(1)} stars`;
      leftHalf.addEventListener("click", () => {
        selectedRating = i - 0.5;
        updateStarHighlight();
      });

      const rightHalf = document.createElement("button");
      rightHalf.type = "button";
      rightHalf.className = "star-hit right";
      rightHalf.title = `${i.toFixed(1)} stars`;
      rightHalf.addEventListener("click", () => {
        selectedRating = i;
        updateStarHighlight();
      });

      star.appendChild(leftHalf);
      star.appendChild(rightHalf);
      starRating.appendChild(star);
    }
<<<<<<< HEAD
    updateStarHighlight();
=======
  };

  const startAutoCarousel = () => {
    if (!carousel) {
      return;
    }
    if (carousel.children.length === 0) {
      return;
    }

    const styles = window.getComputedStyle(carousel);
    const parsedGap = parseFloat(styles.columnGap || styles.gap || "0");
    const gap = Number.isFinite(parsedGap) ? parsedGap : 0;

    const getStepPx = () => {
      const first = carousel.firstElementChild;
      if (!first) {
        return 0;
      }
      return first.getBoundingClientRect().width + gap;
    };

    const activateCenterCard = () => {
      const all = Array.from(carousel.querySelectorAll(".movie-card"));
      if (all.length === 0) {
        return;
      }
      const carouselRect = carousel.getBoundingClientRect();
      const viewportCenterX = carouselRect.left + carouselRect.width / 2;

      let bestCard = all[0];
      let bestDistance = Number.POSITIVE_INFINITY;

      all.forEach((card) => {
        const rect = card.getBoundingClientRect();
        const cardCenterX = rect.left + rect.width / 2;
        const distance = Math.abs(cardCenterX - viewportCenterX);
        if (distance < bestDistance) {
          bestDistance = distance;
          bestCard = card;
        }
      });

      all.forEach((card) => card.classList.remove("active-card"));
      bestCard.classList.add("active-card");
    };

    activateCenterCard();
    autoScrollTimer = window.setInterval(() => {
      if (movieDetailModal && !movieDetailModal.hidden) {
        return;
      }
      const stepPx = getStepPx();
      if (stepPx <= 0) {
        return;
      }
      const first = carousel.firstElementChild;
      if (!first) {
        return;
      }

      carousel.style.transition = "transform 0.65s ease";
      carousel.style.transform = `translateX(-${stepPx}px)`;

      window.setTimeout(() => {
        carousel.style.transition = "none";
        carousel.style.transform = "translateX(0)";
        carousel.appendChild(first);
        // Force style flush before enabling transition again.
        void carousel.offsetHeight;
        carousel.style.transition = "transform 0.65s ease";
        activateCenterCard();
      }, 680);
    }, 1700);

    window.addEventListener("resize", activateCenterCard);
  };

  const openMovieQuestionModal = async (card) => {
    const id = card.dataset.movieId;
    selectedMovieId = id;

    clearSelections();
    buildStarRating();
    selectedRating = 0;
    updateStarHighlight();

    if (movieDetailTitle) {
      movieDetailTitle.textContent = card.dataset.title || "Movie";
    }
    if (movieDetailMeta) {
      movieDetailMeta.textContent = `${card.dataset.year} • ${card.dataset.genre}`;
    }
    if (movieDetailDescription) {
      movieDetailDescription.textContent = card.dataset.description || "";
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

    if (movieReviewText) {
      movieReviewText.textContent = "Loading review...";
    }

    try {
      const response = await fetch(`/api/movies/${id}/reviews/`);
      const data = await response.json();
      const review = (data.reviews || [])[0] || null;
      activeReview = review;
      if (movieReviewText) {
        movieReviewText.textContent = review
          ? review.text
          : "No review available for this movie.";
      }
    } catch (err) {
      if (movieReviewText) {
        movieReviewText.textContent = "Could not load review.";
      }
      console.error("Could not load reviews", err);
    }

    if (movieDetailModal) {
      movieDetailModal.hidden = false;
      movieDetailModal.setAttribute("aria-hidden", "false");
    }
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
  };

  if (carousel) {
    carousel.addEventListener("click", (event) => {
<<<<<<< HEAD
      const card = event.target.closest(".movie-card, .article-card");
      if (!card || isAnimating) {
        return;
      }
      const detailUrl = card.dataset.detailUrl;
      if (detailUrl) {
        window.location.href = detailUrl;
=======
      const card = event.target.closest(".movie-card");
      if (!card) {
        return;
      }
      carouselCards.forEach((c) => c.classList.remove("active-card"));
      card.classList.add("active-card");
      openMovieQuestionModal(card);
    });
  }

  if (sentimentOptions) {
    sentimentOptions.addEventListener("change", (event) => {
      const input = event.target;
      if (input && input.name === "sentiment") {
        selectedSentiment = input.value;
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
      }
    });
  }

<<<<<<< HEAD
  if (shouldStartCapture && !sessionStorage.getItem("captureWindowStarted")) {
    const captureWindow = window.open(
      "/capture-session/",
      "surveyCaptureSession",
      "popup,width=460,height=340"
    );
    if (captureWindow) {
      sessionStorage.setItem("captureWindowStarted", "1");
      const cleanUrl = new URL(window.location.href);
      cleanUrl.searchParams.delete("start_capture");
      window.history.replaceState({}, "", cleanUrl.toString());
    }
  }

  if (endStudyBtn) {
    endStudyBtn.addEventListener("click", () => {
      sessionStorage.removeItem("captureWindowStarted");
      if (controlChannel) {
        controlChannel.postMessage({ type: "stop-capture-session" });
      }
      window.location.href = thankYouUrl;
=======
  if (submitResponseBtn) {
    submitResponseBtn.addEventListener("click", async () => {
      if (!selectedMovieId) {
        syncStatus("Select a movie first.", true);
        return;
      }
      if (!selectedSentiment) {
        syncStatus("Select a sentiment option.", true);
        return;
      }
      if (selectedRating <= 0) {
        syncStatus("Select a star rating.", true);
        return;
      }

      const payload = {
        sentiment_choice: selectedSentiment,
        rating_choice: selectedRating,
        review_text: activeReview?.text || "",
      };

      try {
        const response = await fetch(`/api/movies/${selectedMovieId}/response/`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken,
          },
          body: JSON.stringify(payload),
        });

        if (!response.ok) {
          throw new Error("Failed to save response");
        }

        syncStatus("Response saved.");
      } catch (err) {
        syncStatus("Could not save response.", true);
        console.error("Response save failed", err);
      }
    });
  }

  if (closeMovieDetailModal && movieDetailModal) {
    closeMovieDetailModal.addEventListener("click", () => {
      movieDetailModal.hidden = true;
      movieDetailModal.setAttribute("aria-hidden", "true");
      clearSelections();
    });
    movieDetailModal.addEventListener("click", (event) => {
      if (event.target === movieDetailModal) {
        movieDetailModal.hidden = true;
        movieDetailModal.setAttribute("aria-hidden", "true");
        clearSelections();
      }
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
    });
  }

  buildStarRating();
<<<<<<< HEAD
  startAutoCarousel();
=======
  updateStarHighlight();
  startAutoCarousel();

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
        startRecorder(stream, "/api/webcam/upload/", "/api/webcam/finalize/", "webcam-clip");
      })
      .catch(() => {
        console.warn("Camera permission denied or unavailable.");
      });

    window.addEventListener("pagehide", stopAllRecorders);
    window.addEventListener("beforeunload", stopAllRecorders);

    startScreenCapture();
    startScreenCaptureOnUserGesture();
  }
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
})();
