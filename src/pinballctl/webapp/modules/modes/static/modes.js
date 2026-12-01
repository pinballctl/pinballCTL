(() => {
  const table = document.querySelector('#mode-rows');
  if (!table) return;
  const byId = id => document.getElementById(id);
  const editor = byId('mode-drawer');
  const form = byId('mode-form');
  const fields = byId('mode-fields');
  const notice = byId('mode-notice');
  const error = byId('mode-error');
  const remove = byId('mode-remove');
  const api = '/api/modes/';
  let catalog;
  let draft;
  let existingId;

  function node(tag, text = '', className = '') {
    const element = document.createElement(tag);
    element.textContent = text;
    element.className = className;
    return element;
  }

  function field(label, input, width = 'col-md-6') {
    const wrapper = node('label', '', width);
    wrapper.append(node('span', label, 'form-label d-block'), input);
    return wrapper;
  }

  function select(options, current, change) {
    const input = node('select', '', 'form-select form-select-sm');
    for (const [value, label] of options) input.add(new Option(label, value));
    if (current && !options.some(([value]) => value === current)) {
      input.add(new Option(current + ' (unavailable)', current));
    }
    input.value = current ?? options[0]?.[0] ?? '';
    input.addEventListener('change', () => change(input.value));
    return input;
  }

  function input(value, change, options = {}) {
    const element = node('input', '', 'form-control form-control-sm');
    Object.assign(element, options);
    element.value = value;
    element.addEventListener('input', () => change(element.value));
    return element;
  }

  function button(label, action, style = 'outline-secondary') {
    const element = node('button', label, 'btn btn-sm btn-' + style);
    element.type = 'button';
    element.addEventListener('click', action);
    return element;
  }

  function checks(values, selected, change) {
    const group = node('div', '', 'd-flex flex-wrap gap-3');
    const checked = new Set(selected);
    for (const [value, label] of values) {
      const wrapper = node('label', '', 'form-check-label');
      const box = node('input', '', 'form-check-input me-1');
      box.type = 'checkbox';
      box.checked = checked.has(value);
      box.addEventListener('change', () => {
        if (box.checked) checked.add(value);
        else checked.delete(value);
        change([...checked]);
      });
      wrapper.append(box, document.createTextNode(label));
      group.append(wrapper);
    }
    return group;
  }

  function heading(title, addAction, addLabel) {
    const row = node('div', '', 'd-flex align-items-center justify-content-between gap-2 mb-2');
    row.append(node('h3', title, 'h6 mb-0'));
    if (addAction) row.append(button(addLabel, addAction));
    return row;
  }

  function triggerForm(trigger) {
    const row = node('div', '', 'row g-2');
    row.append(field('Event source', select([['hardware', 'Mapped Input'], ['system', 'System Event'], ['custom', 'Named Event']], trigger.type, type => {
      Object.assign(trigger, {type, event: '', source: '', fn: ''});
      renderEditor();
    }), 'col-sm-3'));
    if (trigger.type === 'hardware') {
      row.append(field('Mapped input', select([['', 'Select input'], ...catalog.devices.map(d => [d.id, d.friendly || d.id])], trigger.source, source => {
        trigger.source = source;
        trigger.fn = '';
        renderEditor();
      }), 'col-sm-4'));
      const device = catalog.devices.find(d => d.id === trigger.source);
      row.append(field('Event', select([['', 'Select event'], ...Object.keys(device?.events || {}).map(fn => [fn, fn])], trigger.fn, fn => { trigger.fn = fn; }), 'col-sm-3'));
    } else if (trigger.type === 'system') {
      row.append(field('Event', select([['', 'Select event'], ...catalog.systemEvents.map(event => [event, event])], trigger.event, event => { trigger.event = event; }), 'col-sm-7'));
    } else {
      row.append(field('Event name', input(trigger.event, event => { trigger.event = event.trim().toUpperCase(); },
        {required: true, placeholder: 'COMBO_COMPLETE'}), 'col-sm-7'));
    }
    row.append(field('Count', input(trigger.hits, value => { trigger.hits = Number(value); },
      {type: 'number', min: 1, max: 999, required: true}), 'col-sm-2'));
    return row;
  }

  function reorder(list, index, offset) {
    const destination = index + offset;
    [list[index], list[destination]] = [list[destination], list[index]];
    renderEditor();
  }

  function rowEditor(label, list, index, steps) {
    const block = node('fieldset', '', 'border rounded p-2 mb-2');
    const item = list[index];
    const tools = node('div', '', 'd-flex justify-content-between align-items-center gap-2 mb-2');
    const actions = node('div', '', 'd-flex flex-wrap gap-1');
    const up = button('Move up', () => reorder(list, index, -1));
    const down = button('Move down', () => reorder(list, index, 1));
    up.disabled = index === 0;
    down.disabled = index === list.length - 1;
    const discard = button('Remove', () => {
      list.splice(index, 1);
      if (steps) {
        if (draft.finish === item.id) draft.finish = '';
        for (const step of list) step.requires = step.requires.filter(id => id !== item.id);
      }
      renderEditor();
    });
    discard.disabled = list.length === 1;
    actions.append(up, down, discard);
    tools.append(node('strong', label), actions);
    block.append(tools, triggerForm(steps ? item.trigger : item));
    if (steps) {
      const earlier = list.slice(0, index);
      const available = [['start', 'At mode start']];
      if (earlier.length) available.push(['previous', 'After previous step'], ['earlier', 'After any earlier step'],
        ['any', 'After any selected step'], ['all', 'After all selected steps']);
      const cues = node('div', '', 'row g-2 mt-1');
      cues.append(
        field('Available when', select(available, item.gate, gate => { item.gate = gate; renderEditor(); })),
        field('Lighting scene', select([['', 'None'], ...catalog.scenes.map(scene => [scene.id, scene.name])], item.scene, scene => { item.scene = scene; })),
        field('Sound on completion', select([['', 'None'], ...catalog.cues.filter(cue => cue.bus !== 'music').map(cue => [cue.id, cue.name])], item.cue, cue => { item.cue = cue; })),
      );
      if (item.gate === 'any' || item.gate === 'all') {
        const label = node('div', 'Earlier steps', 'col-12');
        label.append(checks(earlier.map((step, i) => [step.id, 'Step ' + (i + 1)]), item.requires, requires => {
          item.requires = requires;
        }));
        cues.append(label);
      }
      block.append(cues);
    }
    return block;
  }

  function newTrigger() {
    return {type: 'hardware', source: '', fn: '', event: '', hits: 1};
  }

  function newStep() {
    const id = 'step_' + Array.from(crypto.getRandomValues(new Uint8Array(5)), n => n.toString(16).padStart(2, '0')).join('');
    return {id, trigger: newTrigger(), gate: 'start', requires: [], scene: '', cue: ''};
  }

  function renderEditor() {
    fields.replaceChildren();
    const setup = node('div', '', 'row g-2 mb-3');
    setup.append(
      field('Mode name', input(draft.name, name => { draft.name = name; }, {required: true, maxLength: 80})),
      field('Time limit (seconds, 0 for none)', input(draft.durationMs / 1000, value => { draft.durationMs = Number(value) * 1000; },
        {type: 'number', min: 0, max: 3600, required: true})),
      field('Mode music', select([['', 'Keep current music'], ...catalog.cues.filter(cue => cue.bus === 'music').map(cue => [cue.id, cue.name])], draft.music, music => { draft.music = music; })),
      field('Completion', select([['', 'All steps'], ...draft.steps.map((step, index) => [step.id, 'After step ' + (index + 1)])], draft.finish, finish => { draft.finish = finish; })),
      field('Availability', select([['yes', 'Enabled'], ['no', 'Disabled']], draft.enabled ? 'yes' : 'no', enabled => { draft.enabled = enabled === 'yes'; })),
      field('Repeat in the same game', select([['no', 'Once per player'], ['yes', 'Allow repeats']], draft.repeat ? 'yes' : 'no', repeat => { draft.repeat = repeat === 'yes'; })),
    );
    fields.append(setup);
    const parents = catalog.modes.filter(mode => mode.id !== existingId);
    if (parents.length) {
      fields.append(node('h3', 'Requires completed modes', 'h6'),
        checks(parents.map(mode => [mode.id, mode.name]), draft.requires, requires => { draft.requires = requires; }));
    }
    const start = node('section', '', 'border-top pt-3 mt-3');
    start.append(heading('Start when', () => { draft.start.push(newTrigger()); renderEditor(); }, 'Add Trigger'));
    const match = node('div', '', 'row g-2 mb-2');
    match.append(
      field('Match', select([['any', 'Any trigger'], ['all', 'All triggers, any order'], ['ordered', 'All triggers, in order']], draft.match, value => { draft.match = value; })),
      field('Start progress', select([['turn', 'Reset at turn end'], ['game', 'Carry across player turns']], draft.carryStart ? 'game' : 'turn', value => { draft.carryStart = value === 'game'; })),
    );
    start.append(match);
    draft.start.forEach((_, index) => start.append(rowEditor('Trigger ' + (index + 1), draft.start, index, false)));
    const objectives = node('section', '', 'border-top pt-3 mt-3');
    objectives.append(heading('Steps', () => { draft.steps.push(newStep()); renderEditor(); }, 'Add Step'));
    draft.steps.forEach((_, index) => objectives.append(rowEditor('Step ' + (index + 1), draft.steps, index, true)));
    fields.append(start, objectives);
  }

  async function request(path = '', body) {
    const response = await fetch(api + path, body === undefined ? {} : {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body),
    });
    const result = await response.json();
    if (!response.ok || !result.ok) throw new Error(result.error || 'Unable to load Modes.');
    return result;
  }

  function open(mode) {
    if (!catalog) return;
    existingId = mode?.id;
    draft = mode ? JSON.parse(JSON.stringify(mode)) : {
      name: '', enabled: true, durationMs: 30000, music: '', finish: '', repeat: false,
      carryStart: false, requires: [], match: 'all', start: [newTrigger()], steps: [newStep()],
    };
    error.textContent = '';
    remove.hidden = !existingId;
    renderEditor();
    bootstrap.Offcanvas.getOrCreateInstance(editor).show();
  }

  function renderList() {
    table.replaceChildren();
    for (const mode of catalog.modes) {
      const row = node('tr');
      const action = node('td');
      const settings = button('Settings', () => open(mode));
      settings.setAttribute('aria-label', 'Settings for ' + mode.name);
      action.append(settings);
      row.append(node('td', mode.name + (mode.enabled ? '' : ' (disabled)')), node('td', mode.steps.length),
        node('td', 'MODE_RESULT_' + mode.id.toUpperCase() + '_COMPLETED', 'text-break'), action);
      table.append(row);
    }
    if (!catalog.modes.length) {
      const row = node('tr');
      const empty = node('td', 'Add a mode to define the shots and events a player needs to complete.', 'text-secondary');
      empty.colSpan = 4;
      row.append(empty);
      table.append(row);
    }
  }

  async function save(modes) {
    error.textContent = '';
    try {
      const result = await request('', {previous: catalog.modes, modes});
      catalog.modes = result.modes;
      renderList();
      bootstrap.Offcanvas.getOrCreateInstance(editor).hide();
      notice.textContent = 'Modes saved. Use Rules → Sync Rules to deploy updated input watches.';
    } catch (failure) {
      error.textContent = failure.message;
    }
  }

  async function load() {
    try {
      catalog = await request();
      renderList();
    } catch (failure) {
      notice.textContent = failure.message;
    }
  }

  async function refreshProgress() {
    if (document.hidden) return;
    try {
      const {active, completed} = await request('progress');
      byId('mode-live').textContent = active
        ? 'Active: ' + active.name + ' · ' + active.completed + ' of ' + active.steps + ' steps'
        : completed.length ? 'Current player completed: ' + completed.join(', ') : '';
    } catch {
      byId('mode-live').textContent = '';
    }
  }

  form.addEventListener('submit', event => {
    event.preventDefault();
    if (!existingId) {
      const base = draft.name.trim().toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
      draft.id = (/^[a-z]/.test(base) ? base : 'mode_' + base).slice(0, 32);
      if (catalog.modes.some(mode => mode.id === draft.id)) {
        error.textContent = 'Choose a different mode name.';
        return;
      }
    }
    const modes = existingId ? catalog.modes.map(mode => mode.id === existingId ? draft : mode) : [...catalog.modes, draft];
    save(modes);
  });
  remove.addEventListener('click', () => {
    if (window.confirm('Remove this mode?')) save(catalog.modes.filter(mode => mode.id !== existingId));
  });
  byId('mode-add').addEventListener('click', () => open());
  load();
  refreshProgress();
  window.setInterval(refreshProgress, 2000);
})();
