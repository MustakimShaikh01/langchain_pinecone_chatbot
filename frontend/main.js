const chatWindow = document.getElementById("chatWindow");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const backendUrlInput = document.getElementById("backendUrl");
const sessionIdInput = document.getElementById("sessionId");
const newSessionBtn = document.getElementById("newSessionBtn");

let sessionId = null;

function appendMessage(role, text) {
  const div = document.createElement("div");
  div.className = "message " + (role === "user" ? "user" : "bot");
  const meta = document.createElement("div");
  meta.className = "meta";
  meta.textContent = role === "user" ? "You" : "Bot";
  const body = document.createElement("div");
  body.textContent = text;
  div.appendChild(meta);
  div.appendChild(body);
  chatWindow.appendChild(div);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

newSessionBtn.addEventListener("click", () => {
  sessionId = null;
  sessionIdInput.value = "";
  chatWindow.innerHTML = "";
});

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = messageInput.value.trim();
  if (!text) return;

  appendMessage("user", text);
  messageInput.value = "";

  const backendUrl = backendUrlInput.value.replace(/\/$/, "");
  const payload = {
    message: text,
    session_id: sessionIdInput.value || sessionId,
  };

  appendMessage("bot", "Thinking...");

  try {
    const res = await fetch(backendUrl + "/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json();

    sessionId = data.session_id;
    sessionIdInput.value = sessionId;

    const msgs = chatWindow.querySelectorAll(".message.bot");
    msgs[msgs.length - 1].remove();

    appendMessage("bot", data.reply);
  } catch (err) {
    console.error(err);
    appendMessage("bot", "Error calling backend. Check console.");
  }
});
