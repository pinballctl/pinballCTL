// Firmware versions viewer (vanilla JS)
(function () {
  const root = document.getElementById("firmware-root");
  if (!root) return;

  const rowsEl = root.querySelector('[data-field="rows"]');
  const latestEl = root.querySelector('[data-field="latest"]');
  const countEl = root.querySelector('[data-field="count"]');
  const sourceEl = root.querySelector('[data-field="source"]');
  const sourceSelect = root.querySelector('[data-field="source-select"]');
  const remoteRow = root.querySelector('[data-field="remote-row"]');
  const remoteUrlInput = root.querySelector('[data-field="remote-url"]');
  const remoteLoadBtn = root.querySelector('[data-action="remote-load"]');
  const deleteAllBtn = root.querySelector('[data-action="delete-all"]');

  const remoteDefaultUrl = root.dataset.remoteDefault || "";
  const state = {
    local: null,
    remoteDefault: null,
    remoteCustom: null,
    remotePublished: null,
    errors: {},
    loading: new Set(),
    source: "default",
  };

  function versionKey(entry) {
    const version = entry.version || entry.filename;
    return version ? `${version}:${entry.target || "esp32s3"}` : "";
  }

  function versionsSet(list) {
    const set = new Set();
    (list || []).forEach((v) => { if (v.version) set.add(versionKey(v)); });
    return set;
  }

  function formatSize(bytes) {
    if (!bytes && bytes !== 0) return "—";
    const num = Number(bytes);
    if (Number.isNaN(num)) return "—";
    if (num < 1024) return `${num} B`;
    if (num < 1024 * 1024) return `${(num / 1024).toFixed(1)} KB`;
    return `${(num / (1024 * 1024)).toFixed(1)} MB`;
  }

  function formatDate(dateStr) {
    if (!dateStr) return "—";
    const d = new Date(dateStr);
    if (Number.isNaN(d.getTime())) return "—";
    const parts = new Intl.DateTimeFormat("en-GB", {
      day: "numeric",
      month: "long",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    }).formatToParts(d);
    const lookup = (type) => parts.find((p) => p.type === type)?.value || "";
    const day = lookup("day");
    const month = lookup("month");
    const year = lookup("year");
    const hour = lookup("hour");
    const minute = lookup("minute");
    if (!(day && month && year && hour && minute)) return "—";
    return `${day} ${month} ${year} ${hour}:${minute}`;
  }

  function remoteKey(source) {
    return { default: "remoteDefault", published: "remotePublished", custom: "remoteCustom" }[source];
  }

  function mergedVersions(remoteList) {
    const map = new Map();
    for (const entry of [...remoteList, ...(state.local?.versions || [])]) {
      const key = versionKey(entry);
      if (key) map.set(key, entry);
    }
    return Array.from(map.values());
  }

  function latestByDate(list) {
    if (!list || !list.length) return null;
    let latest = null;
    let latestTs = -Infinity;
    list.forEach((v) => {
      const ts = Date.parse(v.date || "") || -Infinity;
      if (ts > latestTs) {
        latestTs = ts;
        latest = v.version || v.filename || null;
      }
    });
    if (latest) return latest;
    return list[0]?.version || list[0]?.filename || null;
  }

  function sortVersions(list) {
    return [...list].sort((a, b) => {
      const ta = Date.parse(a.date || "") || 0;
      const tb = Date.parse(b.date || "") || 0;
      if (ta !== tb) return tb - ta; // newest first
      const va = String(a.version || a.filename || "");
      const vb = String(b.version || b.filename || "");
      return vb.localeCompare(va, undefined, { numeric: true, sensitivity: "base" });
    });
  }

  function render() {
    const source = state.source;
    const active = state[remoteKey(source)];
    const remote = active?.versions || [];
    const versions = source === "custom" && !active ? [] : sortVersions(mergedVersions(remote));
    const localSet = versionsSet(state.local?.versions || []);
    const hasLocal = (state.local?.versions || []).length > 0;

    rowsEl.innerHTML = "";
    if (!versions.length) {
      const row = rowsEl.insertRow();
      const cell = row.insertCell();
      cell.colSpan = 6;
      const error = state.errors[source] || state.errors.local;
      cell.className = `text-center py-3 ${error ? "text-danger" : "text-secondary"}`;
      cell.textContent = error || (state.loading.has(source) || !state.local
        ? "Loading firmware versions…" : "No firmware versions found.");

    } else {
      versions.forEach((v) => {
        const isLocal = localSet.has(versionKey(v));
        const tr = document.createElement("tr");

        const tdVer = document.createElement("td");
        tdVer.className = "fw-semibold";
        tdVer.textContent = `${v.version || "—"} · ${v.target_label || v.target || "ESP32-S3"}`;
        const tdDate = document.createElement("td"); tdDate.textContent = formatDate(v.date);
        const tdNotes = document.createElement("td"); tdNotes.textContent = v.notes || "";
        const tdSize = document.createElement("td"); tdSize.textContent = formatSize(v.size);
        const tdStatus = document.createElement("td");
        tdStatus.innerHTML = isLocal
          ? '<span class="badge bg-success-subtle text-success-emphasis">Downloaded</span>'
          : '<span class="badge bg-secondary-subtle text-secondary-emphasis">Remote</span>';
        const tdAction = document.createElement("td"); tdAction.className = "text-end";
        if (isLocal) {
          const btn = document.createElement("button");
          btn.className = "btn btn-sm btn-outline-danger d-inline-flex align-items-center gap-1";
          btn.setAttribute("data-confirm", "Remove this version?");
          btn.innerHTML = '<i class="fa fa-trash" aria-hidden="true"></i>';
          btn.setAttribute("aria-label", "Remove");
          btn.title = "Remove";
          btn.addEventListener("click", () => deleteVersion(v));
          tdAction.appendChild(btn);
        } else {
          const btn = document.createElement("button");
          btn.className = "btn btn-sm btn-outline-primary";
          window.pinballctlActions.setLabel(btn, "Download", "download");
          btn.addEventListener("click", () => downloadVersion(v));
          tdAction.appendChild(btn);
        }

        tr.appendChild(tdVer); tr.appendChild(tdDate); tr.appendChild(tdNotes);
        tr.appendChild(tdSize); tr.appendChild(tdStatus); tr.appendChild(tdAction);
        rowsEl.appendChild(tr);
      });
    }
    const latest = latestByDate(versions);
    if (latestEl) latestEl.textContent = `Latest: ${latest || "—"}`;
    if (countEl) {
      countEl.textContent = state.loading.has(source) ? "Loading…" :
        versions.length ? `${versions.length} version${versions.length === 1 ? "" : "s"}` : "";
    }
    if (sourceEl) {
      sourceEl.textContent = state.errors[source] ||
        (source === "default" && hasLocal ? "Local" : active?.source ||
          ({ default: "Default", published: "Published", custom: "Custom" }[source]));
    }
    if (deleteAllBtn) deleteAllBtn.disabled = !hasLocal;
  }

  async function loadLocal() {
    try {
      const res = await fetch("/api/firmware/versions", { cache: "no-store" });
      if (!res.ok) throw new Error("HTTP " + res.status);
      state.local = await res.json();
      delete state.errors.local;
    } catch (e) {
      state.local = { versions: [] };
      state.errors.local = "Could not load local firmware versions.";
    }
    render();
  }

  async function loadRemote(url, kind) {
    const target = (url || "").trim();
    if (!target || state.loading.has(kind)) return;
    state.loading.add(kind);
    delete state.errors[kind];
    render();
    try {
      const apiUrl = kind === "custom"
        ? `/esplink/api/versions?source=remote&remote_url=${encodeURIComponent(target)}` : target;
      const res = await fetch(apiUrl, { cache: "no-store" });
      const data = await res.json();
      if (!res.ok || data.error) throw new Error(data.error || `HTTP ${res.status}`);
      state[remoteKey(kind)] = { ...data, source: data.source || "Custom" };
    } catch (e) {
      state[remoteKey(kind)] = null;
      state.errors[kind] = e.message || "Could not load the firmware catalog.";
    } finally {
      state.loading.delete(kind);
      render();
    }
  }

  async function refreshLocal() {
    await loadLocal();
    if (state.local.versions.length) {
      state.remoteDefault = null;
      delete state.errors.default;
    } else if (state.source === "default" && !state.remoteDefault) {
      await loadRemote(remoteDefaultUrl, "default");
    }
  }

  function entryForDownload(entry) {
    if (!entry) return null;
    const payload = { ...entry };
    if (entry.download_url) payload.filename = entry.download_url;
    else if (entry.filename && /^https?:\/\//i.test(entry.filename)) payload.filename = entry.filename;
    return payload;
  }

  async function downloadVersion(entry) {
    const payload = entryForDownload(entry);
    if (!payload || !payload.filename || !payload.version) {
      alert("Invalid entry for download");
      return;
    }
    try {
      const resp = await fetch("/esplink/api/versions/download", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ entry: payload }),
      });
      const j = await resp.json();
      if (!j.ok) throw new Error(j.error || "Download failed");
      await refreshLocal();
    } catch (e) {
      alert(e.message || "Download failed");
    }
  }

  async function deleteVersion(entry) {
    if (!entry || !entry.version) return;
    try {
      const resp = await fetch("/api/firmware/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ version: entry.version, target: entry.target }),
      });
      const j = await resp.json();
      if (!j.ok && j.ok !== undefined) throw new Error(j.error || "Delete failed");
      await refreshLocal();
    } catch (e) {
      alert(e.message || "Delete failed");
    }
  }

  function wire() {
    sourceSelect?.addEventListener("change", () => {
      state.source = sourceSelect.value || "default";
      remoteRow?.classList.toggle("d-none", state.source !== "custom");
      if (state.source === "default" && !state.local?.versions.length && !state.remoteDefault) {
        loadRemote(remoteDefaultUrl, "default");
      }
      if (state.source === "published" && !state.remotePublished) {
        loadRemote(`${remoteDefaultUrl}?published=1`, "published");
      }
      render();
    });
    remoteLoadBtn?.addEventListener("click", () => {
      const url = remoteUrlInput?.value || "";
      state.source = "custom";
      if (sourceSelect) sourceSelect.value = "custom";
      remoteRow?.classList.remove("d-none");
      loadRemote(url, "custom");
    });
    deleteAllBtn?.addEventListener("click", async () => {
      try {
        const resp = await fetch("/api/firmware/delete/all", { method: "POST" });
        const j = await resp.json();
        if (!j.ok && j.ok !== undefined) throw new Error(j.error || "Delete failed");
        await refreshLocal();
      } catch (e) {
        alert(e.message || "Delete failed");
      }
    });
  }

  wire();
  refreshLocal();
})();
