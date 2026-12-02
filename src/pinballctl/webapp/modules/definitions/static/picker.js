(() => {
  const endpoint = "/api/definitions/";
  const kinds = {
    event: "Event", flag: "Flag", counter: "Counter", timer: "Timer",
    godot_action: "Godot action", media_token: "Media text token",
    game_status: "Game status", ball_confidence: "Ball confidence",
  };
  let entries = [];
  let pending;

  async function request(path = "", options = {}) {
    const response = await fetch(endpoint + path, {cache: "no-store", ...options});
    const result = await response.json();
    if (!response.ok) throw new Error([result.error, ...(result.issues || [])].filter(Boolean).join(" "));
    return result;
  }

  function load(force = false) {
    if (!pending || force) pending = request().then(result => {
      entries = result.definitions;
      return result;
    }).catch(error => { pending = null; throw error; });
    return pending;
  }

  function friendlyLabel(code) {
    const words = String(code ?? "")
      .replace(/([A-Z])([A-Z][a-z])/g, "$1 $2")
      .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
      .replace(/[_-]+/g, " ")
      .trim()
      .toLowerCase();
    return words.charAt(0).toUpperCase() + words.slice(1);
  }

  function label(kind, code, fallback = code) {
    return entries.find(row => row.kind === kind && row.code === code)?.title || fallback;
  }

  function choiceLabel(kind, code) {
    return label(kind, code, friendlyLabel(code));
  }

  function choices(kind, current, mode = "", scene = "") {
    const rows = entries.filter(row => row.kind === kind
      && (!scene || !row.discovered || row.uses.some(use => use.module === "Media" && use.itemId === scene))
      && (mode !== "rule-trigger" || !["Game Management", "Ball Management"].includes(row.owner))
      && (!["game_status", "ball_confidence"].includes(kind) || row.origin === "system")
      && (mode !== "emit" || row.origin === "custom" && row.emit)
      && (mode !== "system" || row.origin === "system")
      && (kind !== "timer" || Object.keys(row.config).length));
    const options = rows.sort((a, b) => a.title.localeCompare(b.title)).map(row => ({
      value: row.code,
      label: row.title,
    }));
    if (current && !options.some(row => row.value === current)) options.push({value: current, label: choiceLabel(kind, current)});
    return options;
  }

  function optionsHTML(kind, current, mode = "", placeholder = "Choose…", scene = "") {
    const options = [{value: "", label: placeholder}, ...choices(kind, current, mode, scene)];
    return options.map(({value, label: text}) => {
      const option = new Option(text, value);
      option.toggleAttribute("selected", value === current);
      return option.outerHTML;
    }).join("");
  }

  function select(kind, current, mode, label, change) {
    const control = document.createElement("select");
    control.className = "form-select form-select-sm";
    control.dataset.definitionKind = kind;
    control.setAttribute("aria-label", label);
    control.innerHTML = optionsHTML(kind, current, mode, label);
    control.addEventListener("change", () => change(control.value));
    return control;
  }

  function edit(kind = "", item = {}) {
    return new Promise(resolve => {
      const editing = Boolean(item.code);
      const panel = document.createElement(editing ? "aside" : "dialog");
      panel.setAttribute("aria-labelledby", "definition-editor-title");
      if (editing) {
        panel.className = "offcanvas offcanvas-end";
        panel.tabIndex = -1;
      } else {
        panel.dataset.definitionDialog = "";
        panel.className = "rounded border p-4 shadow bg-body text-body";
        panel.style.width = "min(34rem, 95vw)";
      }
      panel.innerHTML = `
        ${editing ? `
          <div class="offcanvas-header">
            <h2 id="definition-editor-title" class="h5 mb-0">Edit Definition</h2>
            <button type="button" class="btn-close" data-bs-dismiss="offcanvas" aria-label="Close edit definition"></button>
          </div>` : ""}
        <form class="${editing ? "d-flex flex-column flex-grow-1 overflow-hidden" : "d-grid gap-3"}">
          ${editing ? '<div class="offcanvas-body d-grid gap-3 align-content-start">' : '<h2 id="definition-editor-title" class="h5"></h2>'}
          <label data-kind>Type<select class="form-select" name="kind"></select></label>
          <label>Code<input class="form-control" name="code" required maxlength="96"></label>
          <label>Title<input class="form-control" name="title" required maxlength="120"></label>
          <label>Description<textarea class="form-control" name="description" maxlength="1000"></textarea></label>
          <label data-scope>Scope<select class="form-select" name="scope">
            <option value="global">Global</option><option value="game">Per game</option>
            <option value="player">Per player</option></select></label>
          <label data-timer>Duration (ms)<input class="form-control" name="duration" type="number" min="1" max="86400000"></label>
          <label data-timer>Clock<select class="form-select" name="clock"><option value="wall">Continuous</option>
            <option value="play">Ball in play</option></select></label>
          <label data-external><input class="form-check-input" type="checkbox" name="external"> Supplied by an external integration or Godot script</label>
          <p class="text-danger mb-0" role="alert"></p>
          ${editing ? "</div>" : ""}
          <div class="d-flex justify-content-end gap-2${editing ? " border-top p-3" : ""}">
            <button class="btn btn-outline-secondary" type="button" data-cancel>
              ${editing ? '<i class="fa fa-xmark" aria-hidden="true"></i> Close' : "Cancel"}
            </button>
            <button class="btn ${editing ? "btn-success" : "btn-primary"}" type="submit">
              ${editing ? '<i class="fa fa-floppy-disk" aria-hidden="true"></i> Save Changes' : "Save definition"}
            </button>
          </div>
        </form>`;
      const form = panel.querySelector("form");
      const fields = form.elements;
      const chooseKind = !kind;
      let saved;
      if (!editing) {
        panel.querySelector("h2").textContent = chooseKind ? "Add Definition" : `Create ${kinds[kind].toLowerCase()}`;
      }
      panel.querySelector("[data-kind]").hidden = !chooseKind;
      for (const value of ["event", "flag", "counter", "timer", "godot_action", "media_token"]) {
        fields.kind.add(new Option(kinds[value], value));
      }
      fields.kind.value = kind || "event";
      fields.kind.disabled = !chooseKind;
      fields.code.value = item.code || "";
      fields.code.readOnly = Boolean(item.code);
      fields.title.value = item.title || "";
      fields.description.value = item.description || "";
      fields.external.checked = Boolean(item.external);
      fields.scope.value = item.config?.scope || "global";
      fields.duration.value = item.config?.durationMs || 30000;
      fields.clock.value = item.config?.clock || "wall";
      const externalField = panel.querySelector("[data-external]");
      const selectedKind = () => kind || fields.kind.value;
      const isScoped = value => ["flag", "counter", "timer"].includes(value);
      const isMedia = value => ["godot_action", "media_token"].includes(value);

      function normalizeCode() {
        if (!item.code && !isMedia(selectedKind())) fields.code.value = fields.code.value.toUpperCase();
      }

      function updateFields() {
        const currentKind = selectedKind();
        const scoped = isScoped(currentKind);
        const timer = currentKind === "timer";
        if (!item.code && !isMedia(currentKind)) fields.code.pattern = "[A-Z0-9_]+";
        else fields.code.removeAttribute("pattern");
        fields.code.maxLength = scoped && !item.code ? 32 : 96;
        panel.querySelector("[data-scope]").hidden = !scoped;
        externalField.hidden = currentKind !== "event" && !isMedia(currentKind);
        externalField.lastChild.textContent = currentKind === "event"
          ? " Supplied by an external integration or Godot script"
          : " Declared in a Godot project or external integration";
        panel.querySelectorAll("[data-timer]").forEach(row => { row.hidden = !timer; });
        fields.duration.required = timer;
        normalizeCode();
      }

      fields.kind.addEventListener("change", updateFields);
      fields.code.addEventListener("input", normalizeCode);
      updateFields();
      fields.scope.addEventListener("change", () => {
        if (fields.scope.value === "player") fields.clock.value = "play";
      });
      const opener = document.activeElement;
      document.body.append(panel);
      const sidebar = editing ? bootstrap.Offcanvas.getOrCreateInstance(panel) : null;
      const close = () => sidebar ? sidebar.hide() : panel.close();
      panel.querySelector("[data-cancel]").onclick = close;
      form.onsubmit = async event => {
        event.preventDefault();
        const button = form.querySelector("[type=submit]");
        button.disabled = true;
        const currentKind = selectedKind();
        fields.kind.disabled = true;
        const body = {title: fields.title.value, description: fields.description.value, external: fields.external.checked};
        if (isScoped(currentKind)) body.scope = fields.scope.value;
        if (currentKind === "timer") Object.assign(body, {durationMs: fields.duration.valueAsNumber, clock: fields.clock.value});
        try {
          await request(`${currentKind}/${encodeURIComponent(fields.code.value)}`, {
            method: "PUT", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
          });
          saved = fields.code.value;
          await load(true);
          close();
        } catch (error) {
          form.querySelector("[role=alert]").textContent = error.message;
        } finally {
          button.disabled = false;
          fields.kind.disabled = !chooseKind;
        }
      };
      panel.addEventListener(editing ? "hidden.bs.offcanvas" : "close", () => {
        sidebar?.dispose();
        panel.remove();
        if (editing && opener?.isConnected) opener.focus();
        resolve(saved);
      }, {once: true});
      if (sidebar) sidebar.show(opener);
      else panel.showModal();
    });
  }

  const pickerSelector = "select[data-definition-kind]:not([multiple])";
  const buttons = new WeakMap();
  let active;

  function fieldName(control) {
    const label = control.getAttribute("aria-label") || control.labels[0]?.firstChild?.textContent.trim();
    return label?.replace(/^(Select|Choose) (.+)…$/i, "$2") || kinds[control.dataset.definitionKind];
  }

  function updateButton(control) {
    const button = buttons.get(control);
    if (!button) return;
    button.textContent = control.selectedOptions[0]?.text || "Choose…";
    button.setAttribute("aria-label", `${fieldName(control)}: ${button.textContent}`);
    const description = control.getAttribute("aria-describedby");
    if (description) button.setAttribute("aria-describedby", description);
    else button.removeAttribute("aria-describedby");
    button.disabled = control.matches(":disabled");
  }

  function closePicker(focus = false) {
    if (!active) return;
    const {button, panel} = active;
    active = null;
    panel.remove();
    button.setAttribute("aria-expanded", "false");
    if (focus && button.isConnected) button.focus();
  }

  function positionPicker() {
    if (!active) return;
    const {button, panel, list, input} = active;
    if (!button.getClientRects().length) {
      closePicker();
      return;
    }
    const rect = button.getBoundingClientRect();
    const viewport = window.visualViewport;
    const start = viewport?.offsetTop ?? 0;
    const end = start + (viewport?.height ?? window.innerHeight);
    const below = end - rect.bottom - 8;
    const above = rect.top - start - 8;
    const flip = below < 220 && above > below;
    const width = Math.min(Math.max(rect.width, 192), document.documentElement.clientWidth - 16);
    list.style.maxHeight = `${Math.max(48, Math.min(240, (flip ? above : below) - input.offsetHeight - 16))}px`;
    panel.style.width = `${width}px`;
    panel.style.left = `${Math.max(8, Math.min(rect.left, document.documentElement.clientWidth - width - 8))}px`;
    const top = flip ? rect.top - panel.offsetHeight - 4 : rect.bottom + 4;
    panel.style.top = `${Math.max(start + 4, Math.min(top, end - panel.offsetHeight - 4))}px`;
  }

  function openPicker(control) {
    const button = buttons.get(control);
    if (active?.control === control || control.matches(":disabled")) return;
    closePicker();

    const panel = document.createElement("div");
    panel.className = "definition-picker-menu";
    panel.setAttribute("popover", "manual");
    panel.innerHTML = `
      <input type="search" class="form-control form-control-sm" role="combobox" aria-autocomplete="list"
        aria-expanded="true" aria-controls="definition-picker-options" placeholder="Type to filter">
      <div id="definition-picker-options" class="definition-picker-options" role="listbox"></div>
      <p class="small text-body-secondary mb-0 p-2" role="status" hidden>No matching definitions.</p>`;
    const [input, list, empty] = panel.children;
    input.setAttribute("aria-label", `Filter ${fieldName(control).toLowerCase()}`);
    list.setAttribute("aria-label", fieldName(control));
    const tokens = new Map(entries.filter(row => row.kind === control.dataset.definitionKind)
      .map(row => [row.code, row.token]));
    const options = Array.from(control.options).filter(option =>
      !option.disabled && !option.hidden && !option.closest("optgroup:disabled") && (option.value || !control.required));
    let matches = [];
    let index = -1;

    function highlight(next) {
      list.children[index]?.classList.remove("active");
      index = next;
      const current = list.children[index];
      if (current) {
        current.classList.add("active");
        input.setAttribute("aria-activedescendant", current.id);
        current.scrollIntoView({block: "nearest"});
      } else {
        input.removeAttribute("aria-activedescendant");
      }
    }

    function render() {
      const query = input.value.trim().toLowerCase();
      matches = options.filter(option => !query || option.value && [option.text, option.value, tokens.get(option.value)]
        .some(value => value?.toLowerCase().includes(query)));
      list.replaceChildren(...matches.map((option, i) => {
        const row = document.createElement("div");
        row.id = `definition-picker-option-${i}`;
        row.dataset.index = i;
        row.setAttribute("role", "option");
        row.setAttribute("aria-selected", String(option.selected));
        row.textContent = option.text;
        return row;
      }));
      empty.hidden = matches.length !== 0;
      const selected = matches.findIndex(option => option.selected && option.value);
      index = -1;
      positionPicker();
      highlight(selected >= 0 ? selected : matches.length ? 0 : -1);
    }

    function choose(option) {
      if (!option) return;
      closePicker(true);
      if (option.selected) return;
      control.selectedIndex = option.index;
      updateButton(control);
      control.dispatchEvent(new Event("input", {bubbles: true}));
      if (control.isConnected) control.dispatchEvent(new Event("change", {bubbles: true}));
    }

    input.addEventListener("input", event => {
      event.stopPropagation();
      render();
    });
    input.addEventListener("change", event => event.stopPropagation());
    input.addEventListener("keydown", event => {
      if (event.isComposing) return;
      if (!["ArrowDown", "ArrowUp", "Enter", "Escape"].includes(event.key)) return;
      event.preventDefault();
      event.stopPropagation();
      if (event.key === "Escape") closePicker(true);
      else if (event.key === "Enter") choose(matches[index]);
      else if (matches.length) {
        const delta = event.key === "ArrowDown" ? 1 : -1;
        highlight(Math.max(0, Math.min(index + delta, matches.length - 1)));
      }
    });
    list.addEventListener("mousedown", event => event.preventDefault());
    list.addEventListener("click", event => {
      const row = event.target.closest("[data-index]");
      if (row) choose(matches[Number(row.dataset.index)]);
    });

    button.after(panel);
    active = {control, button, panel, list, input};
    button.setAttribute("aria-expanded", "true");
    panel.showPopover();
    render();
    input.focus({preventScroll: true});
  }

  function enhance(control) {
    if (buttons.has(control)) return;
    const button = document.createElement("button");
    button.type = "button";
    button.className = `${control.className} definition-picker-button`;
    button.style.cssText = control.style.cssText;
    button.setAttribute("aria-haspopup", "listbox");
    button.setAttribute("aria-expanded", "false");
    buttons.set(control, button);
    updateButton(control);
    control.classList.add("visually-hidden");
    control.tabIndex = -1;
    control.setAttribute("aria-hidden", "true");
    control.addEventListener("focus", () => button.focus());
    control.addEventListener("input", () => updateButton(control));
    control.addEventListener("change", () => updateButton(control));
    control.addEventListener("invalid", event => {
      if (!button.getClientRects().length) return;
      event.preventDefault();
      openPicker(control);
    });
    button.addEventListener("click", () => {
      if (active?.control === control) closePicker(true);
      else openPicker(control);
    });
    button.addEventListener("keydown", event => {
      if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
      event.preventDefault();
      openPicker(control);
    });
    control.after(button);
  }

  function enhanceWithin(node) {
    if (!(node instanceof Element)) return;
    if (node.matches(pickerSelector)) enhance(node);
    node.querySelectorAll(pickerSelector).forEach(enhance);
  }

  if (typeof HTMLElement.prototype.showPopover === "function") {
    enhanceWithin(document.body);
    new MutationObserver(changes => {
      if (active && !active.control.isConnected) closePicker();
      for (const change of changes) {
        const control = change.target.closest?.(pickerSelector);
        if (control) updateButton(control);
        if (change.type === "attributes" && change.target.matches(pickerSelector)) enhance(change.target);
        if (!control) change.addedNodes.forEach(enhanceWithin);
      }
    }).observe(document.body, {
      childList: true, subtree: true, attributes: true,
      attributeFilter: ["data-definition-kind", "disabled", "aria-label", "aria-describedby"],
    });
    for (const type of ["pointerdown", "focusin"]) {
      document.addEventListener(type, event => {
        if (active && !active.panel.contains(event.target) && event.target !== active.button) closePicker();
      });
    }
    for (const type of ["hide.bs.modal", "hide.bs.offcanvas"]) {
      document.addEventListener(type, event => {
        if (active && event.target.contains(active.button)) closePicker();
      });
    }
    window.addEventListener("resize", positionPicker);
    window.visualViewport?.addEventListener("resize", positionPicker);
    window.addEventListener("scroll", event => {
      if (active && !(event.target instanceof Node && active.panel.contains(event.target))) positionPicker();
    }, true);
  }

  window.pinballDefinitions = {load, request, choices, label, choiceLabel, friendlyLabel, select, edit, optionsHTML, kinds};
})();
