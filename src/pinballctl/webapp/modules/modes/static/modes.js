(() => {
  const table = document.querySelector('#mode-rows');
  if (!table) return;
  const byId = id => document.getElementById(id);
  const editor = byId('mode-drawer');
  const form = byId('mode-form');
  const body = editor.querySelector('.offcanvas-body');
  const settings = byId('mode-fields-settings');
  const start = byId('mode-fields-start');
  const steps = byId('mode-fields-steps');
  const completion = byId('mode-fields-completion');
  const notice = byId('mode-notice');
  const error = byId('mode-error');
  const add = byId('mode-add');
  const saveButton = byId('mode-save');
  const api = '/api/modes/';
  let catalog;
  let draft;
  let existingId;
  let opener;
  let fieldNumber = 0;
  const definitions = window.pinballDefinitions;

  function node(tag, text = '', className = '') {
    const element = document.createElement(tag);
    element.textContent = text;
    element.className = className;
    return element;
  }

  function field(label, input, className = '', help = '') {
    const wrapper = node('div', '', className);
    const caption = node('label', label, 'form-label d-block');
    input.id = 'mode-field-' + ++fieldNumber;
    caption.htmlFor = input.id;
    wrapper.append(caption, input);
    if (help) {
      const description = node('div', help, 'form-text');
      description.id = input.id + '-help';
      input.setAttribute('aria-describedby', description.id);
      wrapper.append(description);
    }
    return wrapper;
  }

  function select(options, current, change, required = false) {
    const input = node('select', '', 'form-select');
    input.required = required;
    for (const [value, label] of options) input.add(new Option(label, value));
    if (current && !options.some(([value]) => value === current)) {
      input.add(new Option(current + ' (unavailable)', current));
    }
    input.value = current ?? options[0]?.[0] ?? '';
    input.addEventListener('change', () => change(input.value));
    return input;
  }

  function input(value, change, options = {}) {
    const element = node('input', '', 'form-control');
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

  function buttonIcon(element, name) {
    const icon = node('i', '', 'fa fa-' + name);
    icon.setAttribute('aria-hidden', 'true');
    const label = element.textContent;
    element.replaceChildren(icon);
    if (label) element.append(node('span', label));
    return element;
  }

  function iconButton(label, icon, action, style) {
    const control = buttonIcon(button('', action, style), icon);
    control.title = label;
    control.setAttribute('aria-label', label);
    return control;
  }

  function namedEventFields(trigger) {
    return [field('Event', definitions.select('event', trigger.event, '', 'Select event…', event => {
      trigger.event = event;
    }), 'mode-field-wide')];
  }

  function triggerForm(trigger, render) {
    const row = node('div', '', 'mode-field-grid');
    row.append(field('Event source', select([['hardware', 'Mapped input'], ['system', 'Game event'], ['custom', 'Named event']], trigger.type, type => {
      Object.assign(trigger, {type, event: '', source: '', fn: ''});
      render();
    })));
    const count = field('Count', input(trigger.hits, value => { trigger.hits = Number(value); },
      {type: 'number', min: 1, max: 999, required: true}));
    if (trigger.type === 'hardware') {
      row.append(field('Mapped input', select([['', 'Select input'], ...catalog.devices.map(device => [device.id, device.friendly || device.id])], trigger.source, source => {
        trigger.source = source;
        trigger.fn = '';
        render();
      }, true)));
      const device = catalog.devices.find(candidate => candidate.id === trigger.source);
      row.append(field('Event', select([['', 'Select event'], ...Object.keys(device?.events || {}).map(event => [event, definitions.friendlyLabel(event)])], trigger.fn,
        event => { trigger.fn = event; }, true)), count);
    } else {
      row.append(count);
      if (trigger.type === 'system') {
        const events = [['', 'Select event'], ...catalog.systemEvents.map(event => [event, definitions.choiceLabel("event", event)])];
        const input = select(events, trigger.event, event => { trigger.event = event; }, true);
        input.dataset.definitionKind = 'event';
        row.append(field('Event', input, 'mode-field-wide'));
      } else {
        row.append(...namedEventFields(trigger, render));
      }
    }
    return row;
  }

  function rowEditor(label, list, index, isStep, render) {
    const block = node('fieldset', '', 'mode-card border rounded mb-3');
    block.append(node('legend', label, 'visually-hidden'));
    const item = list[index];
    if (isStep) block.dataset.modeStep = item.id;
    const tools = node('div', '', 'd-flex justify-content-between align-items-center gap-2 mb-3');
    const actions = node('div', '', 'd-flex flex-wrap gap-1');
    const reorder = offset => {
      const destination = index + offset;
      [list[index], list[destination]] = [list[destination], list[index]];
      render();
    };
    const up = iconButton('Move up', 'chevron-up', () => reorder(-1));
    const down = iconButton('Move down', 'chevron-down', () => reorder(1));
    up.disabled = index === 0;
    down.disabled = index === list.length - 1;
    const discard = iconButton('Remove', 'trash', () => {
      list.splice(index, 1);
      if (isStep) {
        if (draft.finish === item.id) draft.finish = '';
        for (const step of list) step.requires = step.requires.filter(id => id !== item.id);
      }
      render();
    }, 'outline-danger');
    discard.disabled = list.length === 1;
    actions.append(up, down, discard);
    const title = node('strong', label);
    title.setAttribute('aria-hidden', 'true');
    tools.append(title, actions);
    block.append(tools, triggerForm(isStep ? item.trigger : item, render));
    if (isStep) {
      const earlier = list.slice(0, index);
      const available = [['start', 'At mode start']];
      if (earlier.length) available.push(['previous', 'After previous step'], ['earlier', 'After any earlier step'],
        ['any', 'After any selected step'], ['all', 'After all selected steps']);
      const cues = node('div', '', 'mode-field-grid mt-3 pt-3 border-top');
      cues.append(field('Available when', select(available, item.gate, gate => { item.gate = gate; render(); }), 'mode-field-wide'));
      if (item.gate === 'any' || item.gate === 'all') {
        const label = node('div', 'Earlier steps', 'mode-field-wide');
        label.append(checks(earlier.map((step, i) => [step.id, 'Step ' + (i + 1)]), item.requires, requires => {
          item.requires = requires;
        }));
        cues.append(label);
      }
      cues.append(field('Lighting scene', select(sceneOptions(), item.scene, scene => { item.scene = scene; })));
      if (item.id !== finishingStep()?.id) {
        cues.append(field('Step sound', select(soundOptions(), item.cue, cue => { item.cue = cue; })));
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

  function sceneOptions() {
    return [['', 'None'], ...catalog.scenes.map(scene => [scene.id, scene.name])];
  }

  function soundOptions() {
    return [['', 'None'], ...catalog.cues.filter(cue => cue.bus !== 'music').map(cue => [cue.id, cue.name])];
  }

  function finishingStep() {
    if (draft.finish) return draft.steps.find(step => step.id === draft.finish);
    const last = draft.steps.at(-1);
    const required = new Set();
    const depend = step => {
      if (!step || required.has(step.id)) return;
      required.add(step.id);
      if (step.gate === 'previous') {
        depend(draft.steps[draft.steps.indexOf(step) - 1]);
      } else if (step.gate === 'all' || (step.gate === 'any' && step.requires.length === 1)) {
        for (const id of step.requires) depend(draft.steps.find(candidate => candidate.id === id));
      }
    };
    depend(last);
    return required.size === draft.steps.length ? last : undefined;
  }

  function completionEvent(id) {
    return 'MODE_RESULT_' + id.toUpperCase() + '_COMPLETED';
  }

  function renderCompletion() {
    const finish = select([['', 'All steps'], ...draft.steps.map((step, index) => [step.id, 'After step ' + (index + 1)])],
      draft.finish, value => { draft.finish = value; renderSteps(); });
    const cues = node('div', '', 'mode-card mode-field-grid border rounded mb-3');
    cues.append(
      field('Finish when', finish, 'mode-field-wide'),
      field('Completion Scene', select(sceneOptions(), draft.completionScene, scene => { draft.completionScene = scene; })),
      field('Completion sound', select(soundOptions(), draft.completionCue, cue => { draft.completionCue = cue; })),
    );
    completion.replaceChildren(cues);
    if (existingId) {
      const link = node('a', 'Configure points in Scoring', 'btn btn-sm btn-outline-secondary');
      link.href = form.dataset.scoringUrl + '?' + new URLSearchParams({mode: existingId});
      link.target = '_blank';
      link.rel = 'noopener';
      const technical = node('details', '', 'small text-secondary mt-2');
      technical.append(node('summary', 'Advanced event details'), node('code', completionEvent(existingId)));
      completion.append(link, technical);
    } else {
      completion.append(node('p', 'Save this mode to configure its points award in Scoring.', 'form-text mb-0'));
    }
  }

  function renderSettings() {
    const setup = node('div', '', 'mode-card mode-field-grid border rounded');
    setup.append(
      field('Mode name', input(draft.name, name => { draft.name = name; }, {required: true, maxLength: 80}), 'mode-field-wide'),
      field('Time limit (seconds)', input(draft.durationMs / 1000, value => { draft.durationMs = Number(value) * 1000; },
        {type: 'number', min: 0, max: 3600, required: true}), '', 'Use 0 for an untimed mode.'),
      field('Availability', select([['yes', 'Enabled'], ['no', 'Disabled']], draft.enabled ? 'yes' : 'no', enabled => { draft.enabled = enabled === 'yes'; })),
      field('Repeat in the same game', select([['no', 'Once per player'], ['yes', 'Allow repeats']], draft.repeat ? 'yes' : 'no', repeat => { draft.repeat = repeat === 'yes'; })),
      field('Mode music', select([['', 'Keep current music'], ...catalog.cues.filter(cue => cue.bus === 'music').map(cue => [cue.id, cue.name])], draft.music, music => { draft.music = music; })),
    );
    settings.replaceChildren(setup);
  }

  function renderStart() {
    const match = node('div', '', 'mode-card mode-field-grid border rounded mb-3');
    match.append(
      field('Match', select([['any', 'Any trigger'], ['all', 'All triggers, any order'], ['ordered', 'All triggers, in order']], draft.match, value => { draft.match = value; })),
      field('Start progress', select([['turn', 'Reset at turn end'], ['game', 'Carry across player turns']], draft.carryStart ? 'game' : 'turn', value => { draft.carryStart = value === 'game'; })),
    );
    const parents = catalog.modes.filter(mode => mode.id !== existingId);
    if (parents.length) {
      const requirements = node('fieldset', '', 'mode-field-wide');
      requirements.append(node('legend', 'Requires completed modes', 'h6'),
        checks(parents.map(mode => [mode.id, mode.name]), draft.requires, requires => { draft.requires = requires; }));
      match.append(requirements);
    }
    start.replaceChildren(match, node('h3', 'Start triggers', 'h6 mb-3'));
    draft.start.forEach((_, index) => start.append(rowEditor('Trigger ' + (index + 1), draft.start, index, false, renderStart)));
    start.append(buttonIcon(button('Add Trigger', () => {
      draft.start.push(newTrigger());
      renderStart();
      start.querySelector('fieldset:last-of-type select').focus();
    }, 'outline-primary'), 'plus'));
  }

  function renderSteps() {
    steps.replaceChildren(...draft.steps.map((_, index) => rowEditor('Step ' + (index + 1), draft.steps, index, true, () => {
      renderSteps();
      renderCompletion();
    })));
    steps.append(buttonIcon(button('Add Step', () => {
      draft.steps.push(newStep());
      renderSteps();
      renderCompletion();
      steps.querySelector('fieldset:last-of-type select').focus();
    }, 'outline-primary'), 'plus'));
  }

  function showError(message = '') {
    error.textContent = message;
    error.hidden = !message;
  }

  async function request(path = '', body) {
    const response = await fetch(api + path, body === undefined ? {} : {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body),
    });
    const result = await response.json();
    if (!response.ok || !result.ok) throw new Error(result.error || 'Unable to load Modes.');
    return result;
  }

  function open(mode, trigger, section = "settings", detail = "") {
    if (!catalog || saveButton.disabled) return;
    opener = trigger;
    existingId = mode?.id;
    draft = mode ? JSON.parse(JSON.stringify(mode)) : {
      name: '', enabled: true, durationMs: 30000, music: '', finish: '', repeat: false,
      carryStart: false, requires: [], match: 'all', start: [newTrigger()], steps: [newStep()],
    };
    draft.completionCue ??= finishingStep()?.cue ?? '';
    showError();
    byId('mode-heading').textContent = mode?.name || 'Add Mode';
    renderSettings();
    renderStart();
    renderSteps();
    renderCompletion();
    const tab = ['start', 'steps', 'completion'].includes(section) ? section : 'settings';
    bootstrap.Tab.getOrCreateInstance(byId(`mode-tab-${tab}`)).show();
    body.scrollTop = 0;
    if (tab === 'steps' && detail) {
      const step = [...steps.querySelectorAll('[data-mode-step]')].find(row => row.dataset.modeStep === detail);
      editor.addEventListener('shown.bs.offcanvas', () => step?.scrollIntoView({block: 'nearest'}), {once: true});
    }
    bootstrap.Offcanvas.getOrCreateInstance(editor).show(trigger);
  }

  function renderList() {
    table.replaceChildren();
    for (const mode of catalog.modes) {
      const row = node('tr');
      const action = node('td', '', 'text-end text-nowrap');
      const settings = iconButton('Settings for ' + mode.name, 'sliders', event => open(mode, event.currentTarget));
      settings.setAttribute('aria-haspopup', 'dialog');
      const remove = iconButton('Remove ' + mode.name, 'trash', event => {
        if (saveButton.disabled || !window.confirm('Remove “' + mode.name + '”?')) return;
        save(catalog.modes.filter(candidate => candidate.id !== mode.id), event.currentTarget);
      }, 'outline-danger');
      remove.classList.add('ms-2');
      action.append(settings, remove);
      row.append(node('td', mode.name + (mode.enabled ? '' : ' (disabled)')), node('td', mode.steps.length), action);
      table.append(row);
    }
    if (!catalog.modes.length) {
      const row = node('tr');
      const empty = node('td', 'Add a mode to define the shots and events a player needs to complete.', 'text-secondary');
      empty.colSpan = 3;
      row.append(empty);
      table.append(row);
    }
  }

  async function save(modes, removeButton) {
    if (saveButton.disabled) return;
    saveButton.disabled = true;
    if (removeButton) removeButton.disabled = true;
    notice.textContent = '';
    notice.classList.remove('text-danger');
    showError();
    try {
      const result = await request('', {previous: catalog.modes, modes});
      catalog.modes = result.modes;
      catalog.namedEvents = result.namedEvents;
      await definitions.load(true);
      renderList();
      notice.textContent = (removeButton ? 'Mode removed.' : 'Modes saved.')
        + ' Use Rules → Sync Rules to deploy updated input watches.';
    } catch (failure) {
      if (removeButton) {
        notice.classList.add('text-danger');
        notice.textContent = failure.message;
        removeButton.disabled = false;
        removeButton.focus();
      } else {
        showError(failure.message);
      }
      return;
    } finally {
      saveButton.disabled = false;
    }
    if (removeButton) add.focus();
    else bootstrap.Offcanvas.getOrCreateInstance(editor).hide();
  }

  async function load() {
    try {
      [catalog] = await Promise.all([request(), definitions.load()]);
      renderList();
      const reference = new URLSearchParams(location.search);
      const mode = catalog.modes.find(item => item.id === reference.get("definitionItem"));
      if (mode) open(mode, undefined, reference.get("definitionSection"), reference.get("definitionDetail"));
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
    showError();
    const invalid = form.querySelector('input:invalid, select:invalid');
    if (invalid) {
      const tab = byId(invalid.closest('.tab-pane').getAttribute('aria-labelledby'));
      bootstrap.Tab.getOrCreateInstance(tab).show();
      invalid.reportValidity();
      return;
    }
    if (!existingId) {
      const base = draft.name.trim().toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
      draft.id = (/^[a-z]/.test(base) ? base : 'mode_' + base).slice(0, 32);
      if (catalog.modes.some(mode => mode.id === draft.id)) {
        bootstrap.Tab.getOrCreateInstance(byId('mode-tab-settings')).show();
        showError('Choose a different mode name.');
        return;
      }
    }
    const modes = existingId ? catalog.modes.map(mode => mode.id === existingId ? draft : mode) : [...catalog.modes, draft];
    save(modes);
  });
  editor.addEventListener('shown.bs.tab', () => { body.scrollTop = 0; });
  editor.addEventListener('hide.bs.offcanvas', event => {
    if (saveButton.disabled) event.preventDefault();
  });
  editor.addEventListener('hidden.bs.offcanvas', () => {
    (opener?.isConnected ? opener : add).focus();
  });
  add.addEventListener('click', event => open(undefined, event.currentTarget));
  load();
  refreshProgress();
  window.setInterval(refreshProgress, 2000);
})();
