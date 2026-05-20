(() => {
  if (!API.requireAuth()) return;

  const saveButton = document.getElementById("save-exceptions");
  const resetButton = document.getElementById("reset-exceptions");
  const addButton = document.getElementById("add-exception");
  const tableBody = document.getElementById("exceptions-body");

  if (!tableBody) {
    return;
  }

  const setRowStatus = (row, statusType, statusText) => {
    const status = row.querySelector(".status-badge");
    if (!status) {
      return;
    }
    status.className = `status-badge ${statusType}`;
    status.textContent = statusText;
  };

  tableBody.addEventListener("click", (event) => {
    const target = event.target;
    if (!(target instanceof HTMLElement)) {
      return;
    }

    if (target.classList.contains("js-delete-row")) {
      const row = target.closest("tr");
      if (row) {
        row.remove();
      }
    }
  });

  tableBody.addEventListener("change", (event) => {
    const target = event.target;
    if (!(target instanceof HTMLInputElement)) {
      return;
    }
    if (!target.classList.contains("js-status-toggle") || target.disabled) {
      return;
    }

    const row = target.closest("tr");
    if (!row) {
      return;
    }

    if (target.checked) {
      setRowStatus(row, "status-badge--active", "Активно");
      return;
    }

    setRowStatus(row, "status-badge--inactive", "Неактивно");
  });

  if (saveButton) {
    saveButton.addEventListener("click", () => {
      alert("Изменения сохранены (демо-режим)");
    });
  }

  if (resetButton) {
    resetButton.addEventListener("click", () => {
      window.location.reload();
    });
  }

  if (addButton) {
    addButton.addEventListener("click", () => {
      const row = document.createElement("tr");
      row.innerHTML = `
        <td>
          <select class="table-control">
            <option>Email отправителя</option>
            <option>Email получателя</option>
            <option>Домен отправителя</option>
            <option>Домен получателя</option>
            <option>Хэш документа</option>
          </select>
        </td>
        <td><input class="table-control" type="text" value=""></td>
        <td>
          <select class="table-control">
            <option>Разрешить</option>
            <option>Заблокировать</option>
          </select>
        </td>
        <td><input class="table-control" type="text" value=""></td>
        <td><span class="status-badge status-badge--active">Активно</span></td>
        <td>2026-04-30 13:00</td>
        <td><input class="table-control" type="datetime-local" value=""></td>
        <td>
          <div class="row-actions">
            <label class="switch" aria-label="Изменить активность исключения">
              <input class="js-status-toggle" type="checkbox" checked>
              <span class="switch-slider"></span>
            </label>
            <button class="icon-button js-delete-row" type="button" aria-label="Удалить исключение">🗑</button>
          </div>
        </td>
      `;
      tableBody.prepend(row);
    });
  }
})();
