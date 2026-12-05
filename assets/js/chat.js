/* ==========================================================================
   Zar AI Assistant Widget
   Integrates with:
     - POST /api/chat/          (max 1000 chars, 20 req/min)
     - GET  /api/chat/history/  (session hydration)
     - POST /api/chat/clear/    (session reset)
   ========================================================================== */

(() => {
  "use strict";

  const widget = document.querySelector("[data-chat-widget]");
  if (!widget) return;

  const chatUrl = widget.dataset.chatUrl;
  const historyUrl = widget.dataset.historyUrl;
  const clearUrl = widget.dataset.clearUrl;

  const launcher = widget.querySelector("[data-chat-toggle]");
  const closeBtn = widget.querySelector("[data-chat-close]");
  const clearBtn = widget.querySelector("[data-chat-clear]");
  const messagesEl = widget.querySelector("[data-chat-messages]");
  const errorEl = widget.querySelector("[data-chat-error]");
  const form = widget.querySelector("[data-chat-form]");
  const input = widget.querySelector("[data-chat-input]");
  const sendBtn = widget.querySelector("[data-chat-send]");

  const WELCOME_MESSAGE =
    "سلام! من دستیار هوشمند گروه صنعتی و پژوهشی زر هستم. درباره محصولات، شرکت‌های زیرمجموعه یا پشتیبانی چه کمکی از دستم برمی‌آید؟";

  let isHydrated = false;
  let isBusy = false;

  function getCsrfToken() {
    const formToken = form.querySelector('input[name="csrfmiddlewaretoken"]');
    if (formToken && formToken.value) return formToken.value;

    const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
  }

  function showError(msg) {
    if (!errorEl) return;
    errorEl.textContent = msg;
    errorEl.hidden = false;
  }

  function clearError() {
    if (!errorEl) return;
    errorEl.textContent = "";
    errorEl.hidden = true;
  }

  function resizeInput() {
    input.style.height = "auto";
    input.style.height = `${Math.min(input.scrollHeight, 110)}px`;
  }

  function appendMessage(role, text) {
    const bubble = document.createElement("div");
    bubble.className = `chat-msg ${role === "user" ? "chat-msg--user" : "chat-msg--bot"}`;
    bubble.textContent = text;
    messagesEl.appendChild(bubble);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return bubble;
  }

  function renderWelcome() {
    messagesEl.innerHTML = "";
    appendMessage("model", WELCOME_MESSAGE);
  }

  async function hydrateHistory() {
    if (isHydrated || !historyUrl) return;
    isHydrated = true;

    try {
      const res = await fetch(historyUrl, {
        method: "GET",
        headers: { Accept: "application/json" },
        credentials: "same-origin",
      });
      if (!res.ok) {
        renderWelcome();
        return;
      }
      const data = await res.json();
      messagesEl.innerHTML = "";
      if (Array.isArray(data.history) && data.history.length > 0) {
        data.history.forEach((turn) => {
          if (turn && typeof turn.text === "string" && turn.text.trim()) {
            appendMessage(turn.role, turn.text);
          }
        });
      } else {
        renderWelcome();
      }
    } catch {
      renderWelcome();
    }
  }

  function setOpen(open) {
    widget.classList.toggle("is-open", open);
    launcher.setAttribute("aria-expanded", String(open));
    if (open) {
      hydrateHistory();
      window.setTimeout(() => input.focus(), 120);
    }
  }

  launcher.addEventListener("click", () => {
    setOpen(!widget.classList.contains("is-open"));
  });

  if (closeBtn) {
    closeBtn.addEventListener("click", () => setOpen(false));
  }

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && widget.classList.contains("is-open")) {
      setOpen(false);
    }
  });

  if (clearBtn) {
    clearBtn.addEventListener("click", async () => {
      if (isBusy || !clearUrl) return;
      clearError();
      try {
        await fetch(clearUrl, {
          method: "POST",
          headers: {
            "X-CSRFToken": getCsrfToken(),
            Accept: "application/json",
          },
          credentials: "same-origin",
        });
        renderWelcome();
      } catch {
        showError("امکان پاک‌سازی تاریخچه در این لحظه وجود ندارد.");
      }
    });
  }

  // Enter sends, Shift+Enter adds newline
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      form.requestSubmit();
    }
  });

  input.addEventListener("input", resizeInput);

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (isBusy) return;

    const text = input.value.trim();
    if (!text) return;

    if (text.length > 1000) {
      showError("طول پیام نمی‌تواند بیش از ۱۰۰۰ کاراکتر باشد.");
      return;
    }

    clearError();
    const userBubble = appendMessage("user", text);
    input.value = "";
    input.style.height = "auto";

    isBusy = true;
    sendBtn.disabled = true;

    const typingNode = document.createElement("div");
    typingNode.className = "chat-msg chat-msg--bot chat-msg--typing";
    typingNode.textContent = "در حال نوشتن پاسخ...";
    messagesEl.appendChild(typingNode);
    messagesEl.scrollTop = messagesEl.scrollHeight;

    try {
      const res = await fetch(chatUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(),
          Accept: "application/json",
        },
        credentials: "same-origin",
        body: JSON.stringify({ message: text }),
      });

      const data = await res.json().catch(() => ({}));
      typingNode.remove();

      if (!res.ok) {
        userBubble.remove();
        input.value = text;
        resizeInput();
        showError(data.error || "خطا در ارتباط با دستیار هوشمند. لطفاً دوباره تلاش کنید.");
      } else if (data.reply) {
        appendMessage("model", data.reply);
      } else {
        userBubble.remove();
        input.value = text;
        resizeInput();
        showError("پاسخ معتبری از سرور دریافت نشد.");
      }
    } catch {
      typingNode.remove();
      userBubble.remove();
      input.value = text;
      resizeInput();
      showError("عدم برقراری ارتباط با سرور. لطفاً اتصال اینترنت خود را بررسی کنید.");
    } finally {
      isBusy = false;
      sendBtn.disabled = false;
      input.focus();
    }
  });
})();