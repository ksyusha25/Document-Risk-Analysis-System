(() => {
  if (!API.requireAuth()) return;

  const copyButtons = document.querySelectorAll(".js-copy-hash");
  if (!copyButtons.length) {
    return;
  }

  const setCopiedState = (button) => {
    const initialText = button.textContent;
    button.textContent = "\u2713";
    button.classList.add("copy-button--done");
    window.setTimeout(() => {
      button.textContent = initialText;
      button.classList.remove("copy-button--done");
    }, 1400);
  };

  copyButtons.forEach((button) => {
    button.addEventListener("click", async () => {
      const fullHash = button.dataset.fullHash || "";
      if (!fullHash) {
        return;
      }

      try {
        await navigator.clipboard.writeText(fullHash);
        setCopiedState(button);
      } catch (error) {
        button.textContent = "!";
        window.setTimeout(() => {
          button.textContent = "\u{1F4CB}";
        }, 1000);
      }
    });
  });

  const reportButtons = document.querySelectorAll(".js-download-report");
  reportButtons.forEach((button) => {
    button.addEventListener("click", () => {
      alert("Скачивание отчёта...");
    });
  });
})();
