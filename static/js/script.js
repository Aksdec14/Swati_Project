document.addEventListener("DOMContentLoaded", function () {
  const sendBtn = document.getElementById("send-btn");
  const userInput = document.getElementById("user-input");
  const chatBox = document.getElementById("chat-box");

  function appendMessage(sender, text) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message", sender);
    const label = sender === "user" ? "You:" : "MindfulBot:";
    messageDiv.innerHTML = "<strong>" + label + "</strong>" + text;
    chatBox.appendChild(messageDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
  }

  function handleSendMessage() {
    var message = userInput.value.trim();
    if (!message) return;

    appendMessage("user", message);
    userInput.value = "";
    appendMessage("bot", "Typing...");

    fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message })
    })
    .then(function(response) { return response.json(); })
    .then(function(data) {
      chatBox.lastChild.remove();
      if (data.reply) {
        appendMessage("bot", data.reply);
      } else {
        appendMessage("bot", "Sorry, something went wrong.");
      }
    })
    .catch(function(error) {
      console.error("Error:", error);
      chatBox.lastChild.remove();
      appendMessage("bot", "Connection error.");
    });
  }

  if (sendBtn) {
    sendBtn.addEventListener("click", handleSendMessage);
  }

  if (userInput) {
    userInput.addEventListener("keypress", function (e) {
      if (e.key === "Enter") {
        handleSendMessage();
      }
    });
  }
});