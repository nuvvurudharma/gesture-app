const videoElement = document.querySelector(".input_video");
const canvasElement = document.querySelector(".output_canvas");
const canvasCtx = canvasElement.getContext("2d");
const gestureText = document.getElementById("gesture");

// ---------- Distance ----------
function distance(a, b) {
  return Math.hypot(a.x - b.x, a.y - b.y);
}

// ---------- Fingers ----------
function fingersUp(lm) {
  let fingers = [];

  // Thumb (simple check)
  fingers.push(lm[4].x > lm[3].x ? 1 : 0);

  // Other fingers
  for (let i of [8, 12, 16, 20]) {
    fingers.push(lm[i].y < lm[i - 2].y ? 1 : 0);
  }

  return fingers;
}

// ---------- Gesture ----------
function detectGesture(lm) {
  let f = fingersUp(lm);
  let pinch = distance(lm[4], lm[8]) < 0.05;

  if (JSON.stringify(f) === "[0,0,0,0,0]") return "FIST";
  if (JSON.stringify(f) === "[1,1,1,1,1]") return "OPEN PALM";
  if (JSON.stringify(f) === "[0,1,0,0,0]") return "ONE";
  if (JSON.stringify(f) === "[0,1,1,0,0]") return "PEACE";
  if (JSON.stringify(f) === "[0,1,1,1,0]") return "THREE";
  if (JSON.stringify(f) === "[0,1,1,1,1]") return "FOUR";
  if (pinch) return "PINCH";
  if (JSON.stringify(f) === "[1,0,0,0,0]") return "THUMBS UP";
  if (JSON.stringify(f) === "[1,0,0,0,1]") return "CALL ME";
  if (JSON.stringify(f) === "[1,1,0,0,1]") return "ROCK";

  return "UNKNOWN";
}

// ---------- Results ----------
function onResults(results) {
  canvasCtx.save();
  canvasCtx.clearRect(0, 0, canvasElement.width, canvasElement.height);

  canvasCtx.drawImage(
    results.image,
    0,
    0,
    canvasElement.width,
    canvasElement.height
  );

  if (results.multiHandLandmarks) {
    for (const landmarks of results.multiHandLandmarks) {

      drawConnectors(canvasCtx, landmarks, HAND_CONNECTIONS);
      drawLandmarks(canvasCtx, landmarks);

      let gesture = detectGesture(landmarks);
      gestureText.innerText = gesture;
    }
  }

  canvasCtx.restore();
}

// ---------- MediaPipe Setup ----------
const hands = new Hands({
  locateFile: (file) => {
    return `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`;
  },
});

hands.setOptions({
  maxNumHands: 1,
  modelComplexity: 1,
  minDetectionConfidence: 0.7,
  minTrackingConfidence: 0.7,
});

hands.onResults(onResults);

// ---------- Camera ----------
const camera = new Camera(videoElement, {
  onFrame: async () => {
    await hands.send({ image: videoElement });
  },
  width: 1280,
  height: 720,
});

camera.start();