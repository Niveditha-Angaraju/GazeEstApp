(() => {
  const captureStatus = document.getElementById("captureStatus");
  const csrfToken = document.cookie
    .split(";")
    .map((value) => value.trim())
    .find((entry) => entry.startsWith("csrftoken="))
    ?.split("=")[1];

  const sessionStamp = Date.now();
  const activeRecorders = [];
  let stoppedAll = false;
  const controlChannel = "BroadcastChannel" in window ? new BroadcastChannel("survey-capture-control") : null;
  let openerWatchTimer = null;

  const setStatus = (message, isError = false) => {
    if (!captureStatus) {
      return;
    }
    captureStatus.textContent = message;
    captureStatus.style.color = isError ? "#b42318" : "#0e7a58";
  };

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
    recorder.onstop = () => {
      finalizeClip(finalizeEndpoint);
    };
    recorder.start(3000);
    activeRecorders.push(recorder);
    return recorder;
  };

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

  const handleStopMessage = (payload) => {
    if (payload?.type === "stop-capture-session") {
      stopAllRecorders();
      if (openerWatchTimer) {
        window.clearInterval(openerWatchTimer);
      }
      window.close();
    }
  };

  window.addEventListener("message", (event) => {
    if (event.origin !== window.location.origin) {
      return;
    }
    handleStopMessage(event.data);
  });

  if (controlChannel) {
    controlChannel.addEventListener("message", (event) => {
      handleStopMessage(event.data);
    });
  }

  window.addEventListener("beforeunload", stopAllRecorders);
  window.addEventListener("pagehide", stopAllRecorders);

  if (window.opener) {
    openerWatchTimer = window.setInterval(() => {
      if (window.opener.closed) {
        stopAllRecorders();
        window.close();
      }
    }, 1000);
  }

  Promise.allSettled([
    navigator.mediaDevices.getDisplayMedia({ video: true, audio: false }),
    navigator.mediaDevices.getUserMedia({ video: true, audio: false }),
  ]).then((results) => {
    const [screenResult, webcamResult] = results;

    if (screenResult.status === "fulfilled") {
      const screenRecorder = startRecorder(
        screenResult.value,
        "/api/screen/upload/",
        "/api/screen/finalize/",
        "screen-clip",
      );
      screenResult.value.getVideoTracks().forEach((track) => {
        track.addEventListener("ended", () => {
          if (screenRecorder && screenRecorder.state !== "inactive") {
            screenRecorder.stop();
          }
        });
      });
    }

    if (webcamResult.status === "fulfilled") {
      startRecorder(
        webcamResult.value,
        "/api/webcam/upload/",
        "/api/webcam/finalize/",
        "webcam-clip",
      );
    }

    if (screenResult.status === "fulfilled" || webcamResult.status === "fulfilled") {
      setStatus("Recording is active for this survey session.");
    } else {
      setStatus("Recording permission was not granted.", true);
    }
  });
})();
