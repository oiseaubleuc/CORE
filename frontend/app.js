/* HOHO CORE cinematic core controller
   Public API: setState("idle" | "listening" | "thinking" | "speaking")
*/

(function initCorePresence() {
  const API_URL = "http://127.0.0.1:5050/command";
  const WELCOME_MESSAGE = "Hello. I am HOHO CORE. Voice mode is ready. How can I assist you?";
  const coreVisual = document.getElementById("coreVisual");
  const statusText = document.getElementById("statusText");
  const conversationLog = document.getElementById("conversationLog");
  const particleCanvas = document.getElementById("particleCanvas");
  const clockText = document.getElementById("clockText");
  const micButton = document.getElementById("micButton");
  const continuousMode = document.getElementById("continuousMode");

  const STATES = ["idle", "listening", "thinking", "speaking"];
  const LABELS = {
    idle: "Idle",
    listening: "Listening...",
    thinking: "Thinking...",
    speaking: "Speaking..."
  };

  let currentState = "idle";
  let recognition = null;
  let isListening = false;
  let shouldContinue = false;
  let isSpeaking = false;
  let welcomePlayed = false;
  let cachedSpeechVoice = null;

  function appendMessage(author, text, type = "") {
    const item = document.createElement("article");
    const extraClass = type ? ` ${type}` : "";
    item.className = `message ${author.toLowerCase()}${extraClass}`;
    item.innerHTML = `<p class="message-author">${author}</p><p class="message-text">${text}</p>`;
    conversationLog.appendChild(item);
    while (conversationLog.children.length > 10) {
      conversationLog.removeChild(conversationLog.firstElementChild);
    }
    conversationLog.scrollTop = conversationLog.scrollHeight;
  }

  function setState(nextState) {
    if (!STATES.includes(nextState)) return;
    currentState = nextState;
    coreVisual.className = `core-visual state-${nextState}`;
    statusText.textContent = LABELS[nextState];
  }

  function updateMicButton() {
    if (!micButton) return;
    micButton.setAttribute("aria-pressed", String(isListening));
    micButton.textContent = isListening ? "Stop Listening" : "Start Listening";
  }

  window.setState = setState;

  async function sendCommandToBackend(commandText) {
    setState("thinking");
    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ command: commandText })
      });
      if (!response.ok) {
        throw new Error(`Backend returned ${response.status}`);
      }
      const data = await response.json();
      const reply = typeof data.response === "string" && data.response.trim()
        ? data.response.trim()
        : "I did not receive a valid backend response.";

      appendMessage("CORE", reply);
      speakReply(reply);
    } catch (error) {
      appendMessage("CORE", "Backend is offline or unreachable.", "error");
      setState(isListening ? "listening" : "idle");
      console.error("Backend request failed:", error);
    }
  }

  function getPreferredSpeechVoice() {
    if (!("speechSynthesis" in window)) return null;
    if (cachedSpeechVoice) return cachedSpeechVoice;

    const voices = window.speechSynthesis.getVoices() || [];
    if (!voices.length) return null;

    const preferredNames = [
      "Ava",
      "Samantha",
      "Karen",
      "Moira",
      "Daniel",
      "Google UK English Female",
      "Google US English",
      "Microsoft Aria Online (Natural)",
      "Microsoft Jenny Online (Natural)"
    ];

    for (const name of preferredNames) {
      const match = voices.find((voice) => voice.name === name);
      if (match) {
        cachedSpeechVoice = match;
        return match;
      }
    }

    const englishVoice = voices.find((voice) => voice.lang?.toLowerCase().startsWith("en"));
    cachedSpeechVoice = englishVoice || voices[0];
    return cachedSpeechVoice;
  }

  function speakReply(text, onEnd = null) {
    if (!("speechSynthesis" in window)) {
      appendMessage("CORE", "Speech synthesis is unsupported in this browser.", "error");
      setState(isListening ? "listening" : "idle");
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    const selectedVoice = getPreferredSpeechVoice();
    if (selectedVoice) {
      utterance.voice = selectedVoice;
      utterance.lang = selectedVoice.lang || "en-US";
    } else {
      utterance.lang = "en-US";
    }
    utterance.rate = 0.93;
    utterance.pitch = 1.02;
    utterance.volume = 1;

    utterance.onstart = () => {
      isSpeaking = true;
      setState("speaking");
    };

    utterance.onend = () => {
      isSpeaking = false;
      setState(isListening ? "listening" : "idle");
      if (typeof onEnd === "function") onEnd();
    };

    utterance.onerror = () => {
      isSpeaking = false;
      appendMessage("CORE", "Speech output failed.", "error");
      setState(isListening ? "listening" : "idle");
      if (typeof onEnd === "function") onEnd();
    };

    window.speechSynthesis.speak(utterance);
  }

  function startRecognition() {
    if (!recognition) return;
    shouldContinue = true;
    recognition.continuous = Boolean(continuousMode?.checked);
    try {
      recognition.start();
    } catch (error) {
      appendMessage("CORE", "Microphone is already active.", "error");
    }
  }

  function updateClock() {
    if (!clockText) return;
    const now = new Date();
    clockText.textContent = now.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit"
    });
  }

  function setupSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      appendMessage("CORE", "Speech recognition is unsupported in this browser.", "error");
      if (micButton) {
        micButton.disabled = true;
        micButton.textContent = "Unavailable";
      }
      return;
    }

    recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.continuous = false;

    recognition.onstart = () => {
      isListening = true;
      updateMicButton();
      if (!isSpeaking) setState("listening");
    };

    recognition.onresult = (event) => {
      const transcript = event.results?.[event.results.length - 1]?.[0]?.transcript?.trim();
      if (!transcript) {
        appendMessage("CORE", "No speech detected. Please try again.", "error");
        return;
      }
      appendMessage("USER", transcript);
      sendCommandToBackend(transcript);
    };

    recognition.onerror = (event) => {
      if (event.error === "not-allowed") {
        appendMessage("CORE", "Microphone permission denied.", "error");
      } else if (event.error === "no-speech") {
        appendMessage("CORE", "No speech detected. Please try again.", "error");
      } else {
        appendMessage("CORE", `Speech recognition error: ${event.error}.`, "error");
      }
      if (!isSpeaking) setState("idle");
    };

    recognition.onend = () => {
      isListening = false;
      updateMicButton();
      if (shouldContinue && !isSpeaking) {
        try {
          recognition.continuous = Boolean(continuousMode?.checked);
          recognition.start();
          return;
        } catch (error) {
          appendMessage("CORE", "Unable to restart listening.", "error");
        }
      }
      if (!isSpeaking) setState("idle");
    };
  }

  function setupParticles() {
    const canvas = particleCanvas;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const particles = [];
    const particleCount = 42;
    let width = 0;
    let height = 0;
    let centerX = 0;
    let centerY = 0;

    function resize() {
      width = window.innerWidth;
      height = window.innerHeight;
      centerX = width / 2;
      centerY = height / 2;
      canvas.width = width;
      canvas.height = height;
    }

    function initParticles() {
      particles.length = 0;
      for (let i = 0; i < particleCount; i += 1) {
        const radius = 120 + Math.random() * 330;
        particles.push({
          orbit: radius,
          angle: Math.random() * Math.PI * 2,
          speed: 0.0008 + Math.random() * 0.002,
          size: 0.8 + Math.random() * 2.5,
          alpha: 0.1 + Math.random() * 0.45,
          hueShift: Math.random()
        });
      }
    }

    function stateEnergyMultiplier() {
      if (currentState === "listening") return 1.7;
      if (currentState === "thinking") return 1.28;
      if (currentState === "speaking") return 2;
      return 1;
    }

    function draw() {
      const energy = stateEnergyMultiplier();
      ctx.clearRect(0, 0, width, height);

      for (const particle of particles) {
        particle.angle += particle.speed * energy;
        const x = centerX + Math.cos(particle.angle) * particle.orbit;
        const y =
          centerY + Math.sin(particle.angle * (0.82 + particle.hueShift * 0.35)) * (particle.orbit * 0.62);

        const blue = `rgba(28, 168, 255, ${particle.alpha})`;
        const violet = `rgba(140, 91, 255, ${particle.alpha * 0.9})`;
        const color = particle.hueShift > 0.5 ? blue : violet;

        ctx.beginPath();
        ctx.fillStyle = color;
        ctx.shadowColor = color;
        ctx.shadowBlur = 14 * energy;
        ctx.arc(x, y, particle.size * (0.84 + energy * 0.25), 0, Math.PI * 2);
        ctx.fill();
      }

      window.requestAnimationFrame(draw);
    }

    resize();
    initParticles();
    draw();
    window.addEventListener("resize", () => {
      resize();
      initParticles();
    });
  }

  setupParticles();
  setupSpeechRecognition();
  if ("speechSynthesis" in window) {
    window.speechSynthesis.onvoiceschanged = () => {
      cachedSpeechVoice = null;
      getPreferredSpeechVoice();
    };
    getPreferredSpeechVoice();
  }
  updateClock();
  window.setInterval(updateClock, 1000);
  setState("idle");
  updateMicButton();
  appendMessage("CORE", "Voice mode ready. Click Start Listening.");

  if (micButton) {
    micButton.addEventListener("click", () => {
      if (!recognition) return;

      if (isListening || shouldContinue) {
        shouldContinue = false;
        recognition.stop();
        return;
      }

      if (!welcomePlayed) {
        welcomePlayed = true;
        appendMessage("CORE", WELCOME_MESSAGE);
        speakReply(WELCOME_MESSAGE, startRecognition);
        return;
      }

      startRecognition();
    });
  }
})();
