function enablePrompts(control) {
  const tabs = control.querySelectorAll(".tabs button");
  const prompts = control.querySelectorAll(".prompt");
  const toggle = control.querySelector("input");
  const copy = control.querySelector(".copy");
  const status = copy.querySelector("span");
  let active = prompts[0];
  let timer;

  function reset() {
    clearTimeout(timer);
    status.textContent = "Copy prompt";
  }

  function show(index) {
    reset();
    active = prompts[index];
    prompts.forEach(p => p.hidden = p !== active);
    tabs.forEach((tab, i) => tab.setAttribute("aria-pressed", String(i === index)));
    document.querySelector("#note").textContent = tabs[index].dataset.note;
  }

  if (tabs.length) {
    control.querySelector(".tabs").hidden = false;
    tabs.forEach((tab, i) => tab.addEventListener("click", () => show(i)));
    show(0);
  }
  if (toggle) {
    toggle.parentElement.hidden = false;
    function update() {
      reset();
      active.firstElementChild.hidden = !toggle.checked;
    }
    toggle.addEventListener("change", update);
    update();
  }

  copy.hidden = false;
  copy.addEventListener("click", async () => {
    reset();
    const text = active.innerText;
    try {
      await navigator.clipboard.writeText(text);
      if (text === active.innerText) status.textContent = "Copied";
    } catch {
      if (text !== active.innerText) return;
      window.getSelection().selectAllChildren(active);
      status.textContent = "Copy manually";
    }
    timer = setTimeout(reset, 4000);
  });
}

document.querySelectorAll(".control").forEach(enablePrompts);
function revealSetup() {
  if (location.hash === "#setup" && document.querySelector("#requirements")) document.querySelector("#requirements").open = true;
}
window.addEventListener("hashchange", revealSetup);
revealSetup();
