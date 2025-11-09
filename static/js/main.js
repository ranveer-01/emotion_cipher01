// Cyber-enhanced Emotion Cipher frontend logic

async function postJSON(url, data) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
  });
  return res.json();
}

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

document.getElementById("btn-encrypt").addEventListener("click", async () => {
  const msg = document.getElementById("message").value.trim();
  if (!msg) return alert("Please enter a message!");

  const res = await postJSON("/api/encrypt", { text: msg });
  document.getElementById("encrypted").value = res.encrypted || "";
  renderEmotions(res.emotion);
  document.getElementById("decrypted").value = "";
});

document.getElementById("btn-decrypt").addEventListener("click", async () => {
  const enc = document.getElementById("encrypted").value.trim();
  if (!enc) return alert("No encrypted text found.");

  const res = await postJSON("/api/decrypt", { encrypted: enc });
  document.getElementById("decrypted").value = res.text || "";
  renderEmotions(res.emotion);
});
