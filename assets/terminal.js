(() => {
  const demo = document.querySelector('#demo');
  const screen = demo.querySelector('#screen');
  const tabs = [...demo.querySelectorAll('[role=tab]')];
  const captions = {
    session:
      'Scripted mock output from the harness preview. It runs no model, no project and no real tools. Captured from a pull request, not a release.',
    refusals: 'Both refusals are in the session. The agent keeps going once it has the fix.',
    receipts: 'The trailer is part of the tool result, so the model sees what each read covered.',
    messages: 'Subagent mail is planned. This is an illustration, not the demo.',
    tree: 'Session trees are planned. Select a checkpoint to preview the idea.',
    loops: 'Loops are planned. This is an illustration, not the demo.',
  };

  function select(tab) {
    for (const item of tabs) {
      item.setAttribute('aria-selected', item === tab);
      item.tabIndex = item === tab ? 0 : -1;
    }
    for (const panel of screen.querySelectorAll('[data-scene]')) panel.hidden = panel.dataset.scene !== tab.id;
    screen.setAttribute('aria-labelledby', tab.id);
    demo.querySelector('.caption').textContent = captions[tab.id];
  }
  select(tabs[0]);
  demo.querySelector('.tabs').hidden = false;
  for (const [i, tab] of tabs.entries()) {
    tab.addEventListener('click', () => select(tab));
    tab.addEventListener('keydown', (event) => {
      const next = {
        ArrowRight: (i + 1) % tabs.length,
        ArrowLeft: (i + tabs.length - 1) % tabs.length,
        Home: 0,
        End: tabs.length - 1,
      }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      tabs[next].focus();
      select(tabs[next]);
    });
  }

  demo.addEventListener('keydown', (event) => {
    if (!event.ctrlKey || event.key !== 'o') return;
    const calls = [...screen.querySelectorAll('.scene:not([hidden]) details')];
    if (!calls.length) return;
    event.preventDefault();
    const expand = calls.some((call) => !call.open);
    for (const call of calls) call.open = expand;
  });
  const branches = demo.querySelectorAll('.branches button');
  for (const branch of branches) {
    branch.addEventListener('click', () => {
      for (const choice of branches) choice.setAttribute('aria-pressed', choice === branch);
      demo.querySelector('#checkpoint').textContent = branch.dataset.info;
    });
  }

  // Move, don't clone, the preview so the selected scene and open tools survive Escape.
  const dialog = document.querySelector('dialog');
  const expand = demo.querySelector('#expand');
  const terminal = document.querySelector('#terminal');
  expand.hidden = typeof dialog.showModal !== 'function';
  function setExpandLabel(label) {
    expand.title = label;
    expand.setAttribute('aria-label', label);
  }
  expand.addEventListener('click', () => {
    if (dialog.open) return dialog.close();
    terminal.style.minHeight = `${terminal.offsetHeight}px`;
    dialog.append(demo);
    setExpandLabel('Close preview');
    dialog.showModal();
    expand.focus({ preventScroll: true });
  });
  dialog.addEventListener('close', () => {
    terminal.append(demo);
    terminal.style.minHeight = '';
    setExpandLabel('Expand preview');
    expand.focus({ preventScroll: true });
  });
})();
