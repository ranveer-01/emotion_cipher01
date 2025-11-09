// POST helper with error handling
async function postJSON(url, data) {
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    });

    if (!res.ok) {
      const errorText = await res.text();
      throw new Error(`Server error (${res.status}): ${errorText}`);
    }

    return await res.json();
  } catch (err) {
    console.error("❌ Fetch error:", err);
    alert("⚠️ Failed to contact the server.\n\n" + err.message);
    return null;
  }
}

// Emotion renderer
function renderEmotions(emotions) {
  const container = document.getElementById("emotion");
  container.innerHTML = "";

  if (!emotions || emotions.length === 0) {
    container.textContent = "—";
    return;
  }

  emotions.forEach(([emotion, score]) => {
    const chip = document.createElement("div");
    chip.className = "emotion-chip";
    chip.textContent = `${emotion.toUpperCase()} (${Math.round(score * 100)}%)`;
    container.appendChild(chip);
  });
}

// Encrypt button handler
document.getElementById("btn-encrypt").addEventListener("click", async () => {
  const text = document.getElementById("message").value.trim();
  if (!text) {
    alert("Please enter a message!");
    return;
  }

  const res = await postJSON("/api/encrypt", { text });
  if (!res) return;

  if (res.error) {
    alert("Error: " + res.error);
    return;
  }

  console.log("✅ Encrypt API response:", res);

  document.getElementById("encrypted").value = res.encrypted || "";
  renderEmotions(res.emotion);
  document.getElementById("decrypted").value = "";
});

// Decrypt button handler
document.getElementById("btn-decrypt").addEventListener("click", async () => {
  const encrypted = document.getElementById("encrypted").value.trim();
  if (!encrypted) {
    alert("No encrypted text to decrypt!");
    return;
  }

  const res = await postJSON("/api/decrypt", { encrypted });
  if (!res) return;

  if (res.error) {
    alert("Error: " + res.error);
    return;
  }

  console.log("✅ Decrypt API response:", res);

  document.getElementById("decrypted").value = res.text || "";
  renderEmotions(res.emotion);
});
