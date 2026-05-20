(() => {
  if (!API.requireAuth()) return;

  const tableBody = document.getElementById("admins-body");
  const addButton = document.getElementById("add-admin");
  const saveButton = document.getElementById("save-admins");
  const resetButton = document.getElementById("reset-admins");

  if (!tableBody) {
    return;
  }

  tableBody.addEventListener("click", (event) => {
    const target = event.target;
    if (!(target instanceof HTMLElement)) {
      return;
    }

    if (target.classList.contains("js-delete-admin")) {
      const row = target.closest("tr");
      if (row) {
        row.remove();
      }
      return;
    }

    if (target.classList.contains("js-toggle-password")) {
      const cell = target.closest(".password-cell");
      if (!cell) {
        return;
      }
      const input = cell.querySelector(".js-password-input");
      if (!(input instanceof HTMLInputElement)) {
        return;
      }
      const showPassword = input.type === "password";
      input.type = showPassword ? "text" : "password";
      target.textContent = showPassword ? "🙈" : "👁";
      target.setAttribute("aria-label", showPassword ? "Скрыть пароль" : "Показать пароль");
    }
  });

  if (addButton) {
    addButton.addEventListener("click", () => {
      const row = document.createElement("tr");
      row.innerHTML = `
        <td><input class="table-control" type="text" value=""></td>
        <td>
          <div class="password-cell">
            <input class="table-control js-password-input" type="password" value="">
            <button class="icon-button js-toggle-password" type="button" aria-label="Показать пароль">\u{1F441}</button>
          </div>
        </td>
        <td class="action-col"><button class="icon-button js-delete-admin" type="button" aria-label="Удалить администратора">\u{1F5D1}</button></td>
      `;
      tableBody.prepend(row);
    });
  }

  if (saveButton) {
    saveButton.addEventListener("click", () => {
      alert("Сохранено");
    });
  }

  if (resetButton) {
    resetButton.addEventListener("click", () => {
      window.location.reload();
    });
  }
})();
