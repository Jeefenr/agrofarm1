const form = document.querySelector("#operation-form");
const operationIdInput = document.querySelector("#operation-id");
const operationTypeInput = document.querySelector("#operation-type");
const submitButton = document.querySelector("#submit-button");
const cancelButton = document.querySelector("#cancel-button");
const refreshButton = document.querySelector("#refresh-button");
const operationsBody = document.querySelector("#operations-body");
const message = document.querySelector("#message");

let editingOperationId = null;

function showMessage(text, kind) {
  message.textContent = text;
  message.className = `message ${kind}`;
}

async function responseMessage(response) {
  const body = await response.json();
  return body.message;
}

function addCell(row, value) {
  const cell = document.createElement("td");
  cell.textContent = value;
  row.append(cell);
}

function showEmptyState() {
  const row = document.createElement("tr");
  const cell = document.createElement("td");
  cell.colSpan = 5;
  cell.textContent = "Технічних операцій поки немає.";
  row.append(cell);
  operationsBody.replaceChildren(row);
}

function renderOperations(operations) {
  if (operations.length === 0) {
    showEmptyState();
    return;
  }

  const rows = operations.map((operation) => {
    const row = document.createElement("tr");
    addCell(row, operation.operationId);
    addCell(row, operation.operationType);
    addCell(row, operation.status);
    addCell(row, operation.fieldId);

    const actions = document.createElement("td");
    actions.className = "actions";
    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.className = "secondary";
    editButton.textContent = "Змінити";
    editButton.addEventListener("click", () => beginEdit(operation));

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "delete-button";
    deleteButton.textContent = "Видалити";
    deleteButton.addEventListener("click", () => deleteOperation(operation.operationId));
    actions.append(editButton, deleteButton);
    row.append(actions);
    return row;
  });
  operationsBody.replaceChildren(...rows);
}

async function loadOperations() {
  try {
    const response = await fetch("/api/agrofarm");
    if (!response.ok) {
      showMessage(await responseMessage(response), "error");
      return;
    }
    renderOperations(await response.json());
  } catch {
    showMessage("Не вдалося зв’язатися із сервером.", "error");
  }
}

function beginEdit(operation) {
  editingOperationId = operation.operationId;
  operationIdInput.value = operation.operationId;
  operationIdInput.readOnly = true;
  operationTypeInput.value = operation.operationType;
  submitButton.textContent = "Зберегти зміни";
  cancelButton.hidden = false;
  document.querySelector("#form-title").textContent = "Змінити тип операції";
  operationTypeInput.focus();
}

function resetForm() {
  form.reset();
  editingOperationId = null;
  operationIdInput.readOnly = false;
  submitButton.textContent = "Додати";
  cancelButton.hidden = true;
  document.querySelector("#form-title").textContent = "Додати операцію";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const operation = {
    operationId: operationIdInput.value,
    operationType: operationTypeInput.value,
  };
  const editing = editingOperationId !== null;

  try {
    const response = await fetch(
      editing ? `/api/agrofarm/${encodeURIComponent(editingOperationId)}` : "/api/agrofarm",
      {
        method: editing ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(operation),
      },
    );
    const text = await responseMessage(response);
    showMessage(text, response.ok ? "success" : "error");
    if (response.ok) {
      resetForm();
      await loadOperations();
    }
  } catch {
    showMessage("Не вдалося зв’язатися із сервером.", "error");
  }
});

async function deleteOperation(operationId) {
  if (!window.confirm(`Видалити операцію «${operationId}»?`)) {
    return;
  }

  try {
    const response = await fetch(`/api/agrofarm/${encodeURIComponent(operationId)}`, {
      method: "DELETE",
    });
    const text = await responseMessage(response);
    showMessage(text, response.ok ? "success" : "error");
    if (response.ok) {
      await loadOperations();
    }
  } catch {
    showMessage("Не вдалося зв’язатися із сервером.", "error");
  }
}

cancelButton.addEventListener("click", resetForm);
refreshButton.addEventListener("click", () => {
  showMessage("", "");
  loadOperations();
});
loadOperations();
