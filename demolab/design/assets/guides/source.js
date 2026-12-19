for (const opener of document.querySelectorAll('[data-dialog]')) {
  const panel = document.getElementById(opener.dataset.dialog);
  opener.addEventListener('click', () => panel.showModal());
  panel.addEventListener('keydown', event => event.stopPropagation());
}
for (const button of document.querySelectorAll('[data-copy]')) {
  button.addEventListener('click', async () => {
    const code = button.closest('dialog, details').querySelector('code');
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = 'Copied';
    } catch {
      window.getSelection().selectAllChildren(code);
      button.textContent = 'Selected · copy manually';
    }
    setTimeout(() => { button.textContent = 'Copy'; }, 2200);
  });
}
