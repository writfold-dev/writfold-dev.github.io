// Copy buttons: each <button data-copy="…"> stays hidden unless the clipboard is usable,
// so without JavaScript the command beside it is plain selectable text.
document.addEventListener("DOMContentLoaded", () => {
  if (!navigator.clipboard) return;
  const status = document.createElement("p");
  status.className = "visually-hidden";
  status.setAttribute("role", "status");
  document.body.append(status);
  for (const button of document.querySelectorAll("button[data-copy]")) {
    const command = button.previousElementSibling;
    let timer;
    button.hidden = false;
    button.addEventListener("click", async () => {
      let said = "Copied";
      try {
        await navigator.clipboard.writeText(button.dataset.copy);
        button.dataset.done = "";
      } catch {
        // The command is selected instead: one key copies it.
        getSelection().selectAllChildren(command);
        said = "Not copied. The command is selected.";
      }
      button.title = status.textContent = said;
      clearTimeout(timer);
      timer = setTimeout(() => {
        delete button.dataset.done;
        button.title = "Copy";
        status.textContent = "";
      }, 2000);
    });
  }
});
