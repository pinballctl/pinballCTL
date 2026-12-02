(() => {
  const definitions = window.pinballDefinitions;
  const get = key => document.getElementById(`definition-${key}`);
  const status = get("status");
  const tabKey = "pinballctl.definitions.activeTab.v1";
  let entries = [];
  let origin = "custom";
  let selectedUsage = null;
  let usageOpener = null;
  const customTypes = ["event", "flag", "counter", "timer", "godot_action", "media_token"];

  function element(tag, text, className = "") {
    const node = document.createElement(tag);
    node.className = className;
    node.textContent = text;
    return node;
  }

  function iconButton(label, icon, action, {disabled = false, danger = false, onError = status} = {}) {
    const style = danger ? "danger" : "secondary";
    const control = element("button", "", `btn btn-sm btn-outline-${style}`);
    control.type = "button";
    control.disabled = disabled;
    control.title = label;
    control.setAttribute("aria-label", label);
    control.append(element("i", "", `fa fa-${icon}`));
    control.firstChild.setAttribute("aria-hidden", "true");
    control.onclick = async () => {
      try {
        await action(control);
      } catch (error) {
        onError.textContent = error.message;
      }
    };
    return control;
  }

  function savedItems(uses) {
    const items = new Map();
    for (const use of uses) {
      const key = use.href || `${use.module} · ${use.itemId || use.item}`;
      if (!items.has(key)) items.set(key, {...use, roles: new Set()});
      items.get(key).roles.add(use.role);
    }
    return Array.from(items.values());
  }

  function savedItemRow(item) {
    const row = element("li", "");
    const link = element(item.href ? "a" : "div", "", "definition-reference-link");
    if (item.href) link.href = item.href;
    const details = element("span", "");
    const title = element("span", item.item, "fw-semibold");
    const meta = element("span", [item.module, ...item.roles].join(" · "), "d-block small text-secondary");
    details.append(title, meta);
    if (!item.enabled) meta.append(element("span", "Disabled", "badge text-bg-secondary ms-2"));
    const linkIcon = element("i", "", "fa fa-link small text-secondary");
    linkIcon.setAttribute("aria-hidden", "true");
    link.append(details);
    if (item.href) link.append(linkIcon);
    row.append(link);
    return row;
  }

  function useItem(use) {
    const li = element("li", "");
    const link = element(use.href ? "a" : "span", `${use.module} · ${use.item}`);
    if (use.href) link.href = use.href;
    li.append(`${use.role}: `, link, use.enabled ? "" : " (disabled)");
    return li;
  }

  function replace(item) {
    const dialog = get("replace");
    const select = dialog.querySelector("select");
    select.dataset.definitionKind = item.kind;
    const apply = dialog.querySelector("[data-apply]");
    const check = dialog.querySelector("[data-check]");
    const preview = dialog.querySelector("[data-preview]");
    const error = dialog.querySelector("[role=alert]");
    let revision;
    dialog.querySelector("[data-source]").textContent = `Replace uses of ${item.code}.`;
    select.replaceChildren(new Option("Choose a replacement", ""));
    const options = definitions.choices(item.kind, "").filter(row => row.value !== item.code);
    for (const option of options) select.add(new Option(option.label, option.value));
    select.onchange = () => { revision = undefined; apply.disabled = true; preview.replaceChildren(); error.textContent = ""; };
    select.onchange();
    dialog.querySelector("[data-cancel]").onclick = () => dialog.close();
    async function submit(confirm) {
      check.disabled = apply.disabled = select.disabled = true;
      try {
        const result = await definitions.request("replace", {
          method: "POST", headers: {"Content-Type": "application/json"},
          body: JSON.stringify({kind: item.kind, code: item.code, replacement: select.value, confirm, revision}),
        });
        if (confirm) {
          dialog.close();
          await load();
          status.textContent = result.syncRequired ? "References replaced. Use Rules → Sync Rules to deploy." : "References replaced.";
        } else {
          revision = result.revision;
          preview.replaceChildren(...result.uses.map(useItem));
        }
      } catch (failure) {
        revision = undefined;
        error.textContent = failure.message;
      } finally {
        check.disabled = select.disabled = false;
        apply.disabled = !revision;
      }
    }
    check.onclick = () => submit(false);
    apply.onclick = () => submit(true);
    dialog.showModal();
  }

  function renderUsage(item) {
    const usageError = get("usage-error");
    usageError.textContent = "";
    get("usage-title").textContent = item.title;
    const token = get("usage-code");
    token.textContent = item.token || item.code.toUpperCase();
    token.title = item.code;
    get("usage-description").textContent = item.description;
    get("usage-description").hidden = !item.description;
    const scopes = {global: "Global", game: "Per game", player: "Per player"};
    get("usage-meta").textContent = [
      definitions.kinds[item.kind] || item.kind, item.owner, scopes[item.config?.scope],
      item.discovered ? "Discovered" : "", item.external ? "External declaration" : "",
    ].filter(Boolean).join(" · ");
    const uses = get("usage-list");
    uses.replaceChildren(...savedItems(item.uses).map(savedItemRow));
    get("usage-empty").hidden = item.uses.length > 0;
    const replaceButton = get("usage-replace");
    replaceButton.hidden = item.origin !== "custom" || !item.uses.length || Boolean(item.external);
    replaceButton.onclick = replaceButton.hidden ? null : () => replace(item);
  }

  function openUsage(item, opener) {
    selectedUsage = {kind: item.kind, code: item.code};
    usageOpener = opener;
    renderUsage(item);
    bootstrap.Offcanvas.getOrCreateInstance(get("usage")).show(opener);
  }

  function refreshTypes() {
    const filter = get("type-filter");
    const selected = filter.value;
    const kinds = new Set(entries.filter(item => item.origin === origin).map(item => item.kind));
    const options = Array.from(kinds, kind => new Option(definitions.kinds[kind] || kind, kind));
    options.sort((left, right) => left.text.localeCompare(right.text));
    filter.replaceChildren(new Option("All types", ""), ...options);
    filter.value = kinds.has(selected) ? selected : "";
  }

  function render() {
    const query = get("search").value.trim().toLowerCase();
    const kind = get("type-filter").value;
    const list = get(`list-${origin}`);
    list.replaceChildren();
    for (const item of entries) {
      if (origin !== item.origin || (kind && kind !== item.kind)
          || ![item.title, item.code, item.token, item.description, item.owner].join(" ").toLowerCase().includes(query)) continue;
      const row = list.insertRow();
      const name = row.insertCell();
      name.append(element("strong", item.title));
      const token = element("code", item.token || item.code.toUpperCase());
      token.title = item.code;
      row.insertCell().append(token);
      const type = row.insertCell();
      type.textContent = definitions.kinds[item.kind] || item.kind;
      const cell = row.insertCell();
      const actions = element("div", "", "d-flex justify-content-end gap-1");
      cell.append(actions);
      const useCount = savedItems(item.uses).length;
      const usage = iconButton(`Where used (${useCount})`, "link", opener => openUsage(item, opener));
      usage.setAttribute("aria-controls", "definition-usage");
      if (useCount) usage.append(element("span", String(useCount), "ms-1"));
      actions.append(usage);
      if (item.origin === "custom" && customTypes.includes(item.kind)) {
        actions.append(iconButton("Edit definition", "pen", async () => {
          if (await definitions.edit(item.kind, item)) await load();
        }));
        actions.append(iconButton("Delete definition", "trash", async () => {
          if (!window.confirm(`Delete ${item.title} (${item.code})?`)) return;
          await definitions.request(`${item.kind}/${encodeURIComponent(item.code)}`, {method: "DELETE"});
          await load();
        }, {disabled: Boolean(useCount || item.external), danger: true}));
      }
    }
    if (!list.rows.length) {
      const cell = list.insertRow().insertCell();
      cell.colSpan = 4;
      cell.className = "text-secondary";
      cell.textContent = "No matching definitions.";
    }
  }

  async function load() {
    const result = await definitions.load(true);
    entries = result.definitions;
    refreshTypes();
    render();
    if (selectedUsage) {
      const item = entries.find(row => row.kind === selectedUsage.kind && row.code === selectedUsage.code);
      if (item) renderUsage(item);
      else bootstrap.Offcanvas.getInstance(get("usage"))?.hide();
    }
  }

  get("create").onclick = async () => {
    try {
      if (await definitions.edit()) await load();
    } catch (error) {
      status.textContent = error.message;
    }
  };
  for (const source of ["custom", "system"]) {
    get(`tab-${source}`).addEventListener("shown.bs.tab", () => {
      origin = source;
      try { localStorage.setItem(tabKey, source); } catch (_) {}
      get("create").classList.toggle("invisible", source === "system");
      refreshTypes();
      render();
    });
  }
  get("usage").addEventListener("hidden.bs.offcanvas", () => {
    selectedUsage = null;
    if (usageOpener?.isConnected) usageOpener.focus();
    else get(`tab-${origin}`).focus();
    usageOpener = null;
  });
  get("search").addEventListener("input", render);
  get("type-filter").addEventListener("change", render);
  let savedTab;
  try { savedTab = localStorage.getItem(tabKey); } catch (_) {}
  if (savedTab === "system") bootstrap.Tab.getOrCreateInstance(get("tab-system")).show();
  load().catch(error => { status.textContent = error.message; });
})();
