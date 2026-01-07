// static/js/chat.js

async function askAI() {
  const input = document.getElementById("ai-question");
  const output = document.getElementById("ai-answer");

  const question = input.value.trim();
  if (!question) return;

  output.innerText = "Thinking...";

  try {
    const response = await fetch("/ai/chat/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question })
    });

    const data = await response.json();
    output.innerText = data.answer;

  } catch (err) {
    output.innerText = "Something went wrong. Please try again.";
  }
}

document.addEventListener("DOMContentLoaded", function () {
  const toggleBtn = document.getElementById("ai-chat-toggle");
  const chatBox = document.getElementById("ai-chat-box");
  const minimizeBtn = document.getElementById("ai-chat-minimize");
  const sendBtn = document.getElementById("ai-chat-send");
  const input = document.getElementById("ai-chat-question");
  const messages = document.getElementById("ai-chat-messages");

  toggleBtn.onclick = () => {
    chatBox.classList.remove("collapsed");
  };

  minimizeBtn.onclick = () => {
    chatBox.classList.add("collapsed");
  };

  sendBtn.onclick = sendMessage;

  async function sendMessage() {
    const question = input.value.trim();
    if (!question) return;

    appendMessage(question, "user");
    input.value = "";

    appendMessage("Thinking...", "bot");

    const res = await fetch("/ai/chat/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question })
    });

    const data = await res.json();
    messages.lastChild.remove();
    appendMessage(data.answer, "bot");
  }

  function appendMessage(text, sender) {
    const div = document.createElement("div");
    div.className = `ai-message ${sender}`;
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
  }
});

