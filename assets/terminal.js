(() => {
  const demo = document.querySelector('#demo');
  const screen = demo.querySelector('#screen');
  const tabs = [...demo.querySelectorAll('[role=tab]')];
  const scenes = {
    agents: {
      caption:
        'Open Read or Edit to inspect the tool output. The rows below the prompt track each agent separately.',
      activity: 'working',
      count: '2 agents',
      work: ['Coordinating reviews', 'Reviewing cycle detection', 'Checking test coverage'],
    },
    messages: {
      caption:
        'Agents can talk directly, even across sessions on the same host. A queued message isn’t an answer.',
      activity: 'waiting',
      count: '2 agents',
      work: ['Waiting for results', 'Reading graph.rs', 'Awaiting fixture'],
    },
    memory: {
      caption: 'Open the checkpoint and gate to see why a passing test from the last session no longer counts.',
      activity: 'resuming',
      count: '1 stale gate',
      work: [],
    },
    code: {
      caption: 'A Python script scans the full dataset. Only the shortlist goes into the reviewer’s context.',
      activity: 'working',
      count: '1 agent',
      work: ['Sent failure summary', 'Reading top failures'],
    },
    tree: {
      caption:
        'Select a checkpoint to preview it. In Writfold, a new prompt there would fork the session, not rewind the checkout.',
      activity: 'browsing',
      count: '4 checkpoints',
      work: [],
    },
    loops: {
      caption: 'The first passing check ends the loop. A restart won’t reset the five-attempt limit.',
      activity: 'done',
      count: '3/5 attempts',
      work: [],
    },
  };

  function select(tab) {
    const { caption, activity, count, work } = scenes[tab.id];
    for (const item of tabs) {
      item.setAttribute('aria-selected', item === tab);
      item.tabIndex = item === tab ? 0 : -1;
    }
    for (const panel of screen.querySelectorAll('[data-scene]')) panel.hidden = panel.dataset.scene !== tab.id;
    screen.setAttribute('aria-labelledby', tab.id);
    demo.querySelector('.caption').textContent = caption;
    screen.querySelector('#activity').textContent = `» ${activity}`;
    screen.querySelector('#count').textContent = count;
    screen.querySelector('.gate').textContent = tab.id === 'loops' ? ' :: tests passed' : ' :: unit stale';
    screen.querySelectorAll('#fleet > div').forEach((row, i) => {
      row.hidden = !work[i];
      if (work[i]) row.querySelector('span').textContent = work[i];
    });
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
