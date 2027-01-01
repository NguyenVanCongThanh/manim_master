(() => {
  "use strict";

  const state = {
    kind: "project",
    localVideos: [],
    localSeries: [],
    remote: { projects: [], series: [], bundles: [] },
    storageStatus: { configured: false, ok: false },
    selectedKey: null,
    activePanel: "b2",
    loopA: null,
    loopB: null,
    loopEnabled: false,
    pollTimer: null,
    lastJobStates: new Map(),
  };

  const el = (id) => document.getElementById(id);

  const refs = {
    b2Badge: el("b2-badge"),
    refreshBtn: el("refresh-btn"),
    tabProjects: el("tab-projects"),
    tabSeries: el("tab-series"),
    searchInput: el("search-input"),
    profileFilter: el("profile-filter"),
    syncFilter: el("sync-filter"),
    catalogSummary: el("catalog-summary"),
    catalogList: el("catalog-list"),
    emptyState: el("empty-state"),
    detailView: el("detail-view"),
    itemTitle: el("item-title"),
    itemProfile: el("item-profile"),
    itemSync: el("item-sync"),
    itemMeta: el("item-meta"),
    headerActions: el("header-actions"),
    playerCard: el("player-card"),
    videoPlayer: el("video-player"),
    loopABtn: el("loop-a-btn"),
    loopBBtn: el("loop-b-btn"),
    loopToggleBtn: el("loop-toggle-btn"),
    loopClearBtn: el("loop-clear-btn"),
    loopReadout: el("loop-readout"),
    cloudOnlyCard: el("cloud-only-card"),
    cloudPullBtn: el("cloud-pull-btn"),
    optBundleRow: el("opt-bundle-row"),
    optFramesRow: el("opt-frames-row"),
    optPullFramesRow: el("opt-pull-frames-row"),
    optBundle: el("opt-bundle"),
    optFrames: el("opt-frames"),
    optPushForce: el("opt-push-force"),
    optPullFrames: el("opt-pull-frames"),
    optPullForce: el("opt-pull-force"),
    pushBtn: el("push-btn"),
    pullBtn: el("pull-btn"),
    shareFile: el("share-file"),
    shareExpiry: el("share-expiry"),
    shareBtn: el("share-btn"),
    shareOutput: el("share-output"),
    shareUrl: el("share-url"),
    copyShareBtn: el("copy-share-btn"),
    shareError: el("share-error"),
    bundlesBox: el("bundles-box"),
    bundlesList: el("bundles-list"),
    sheetsGrid: el("sheets-grid"),
    metaJson: el("meta-json"),
    jobsStatus: el("jobs-status"),
    jobsList: el("jobs-list"),
    toast: el("toast"),
  };

  let toastTimer = null;

  function showToast(message, kind = "ok") {
    refs.toast.textContent = message;
    refs.toast.className = `toast ${kind}`;
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      refs.toast.classList.add("hidden");
    }, 3500);
  }

  function formatBytes(bytes) {
    if (!Number.isFinite(bytes) || bytes <= 0) return "0 B";
    const units = ["B", "KB", "MB", "GB"];
    let val = bytes;
    let idx = 0;
    while (val >= 1024 && idx < units.length - 1) {
      val /= 1024;
      idx += 1;
    }
    return `${val.toFixed(idx === 0 ? 0 : 1)} ${units[idx]}`;
  }

  function formatTime(seconds) {
    if (!Number.isFinite(seconds)) return "--";
    return `${seconds.toFixed(2)}s`;
  }

  async function apiGet(url) {
    const resp = await fetch(url, { headers: { Accept: "application/json" } });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      throw new Error(data.error || `HTTP ${resp.status}`);
    }
    return data;
  }

  async function apiPost(url, payload) {
    const resp = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Viz-Request": "1",
      },
      body: JSON.stringify(payload),
    });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      throw new Error(data.error || `HTTP ${resp.status}`);
    }
    return data;
  }

  function makeBadge(label, variant) {
    const span = document.createElement("span");
    span.className = `badge ${variant}`;
    span.textContent = label;
    return span;
  }

  function syncBadgeMeta(sync) {
    if (sync === "synced") return ["Synced", "badge-ok"];
    if (sync === "cloud") return ["Cloud only", "badge-info"];
    return ["Local only", "badge-warn"];
  }

  function itemKey(kind, id, profile) {
    return `${kind}:${id}:${profile}`;
  }

  function buildMergedCatalog(kind) {
    const map = new Map();
    const idField = kind === "series" ? "series" : "project";
    const localItems = kind === "series" ? state.localSeries : state.localVideos;
    const remoteItems = kind === "series" ? state.remote.series : state.remote.projects;

    for (const item of localItems) {
      const id = item[idField];
      const key = itemKey(kind, id, item.profile);
      map.set(key, {
        key,
        kind,
        id,
        profile: item.profile,
        local: item,
        remote: null,
        sync: "local",
      });
    }

    for (const item of remoteItems || []) {
      const id = item[idField];
      const key = itemKey(kind, id, item.profile);
      const existing = map.get(key);
      if (existing) {
        existing.remote = item;
        existing.sync = "synced";
      } else {
        map.set(key, {
          key,
          kind,
          id,
          profile: item.profile,
          local: null,
          remote: item,
          sync: "cloud",
        });
      }
    }

    const order = { final: 0, mid: 1, review: 2, preview: 3, smoke: 4 };
    return Array.from(map.values()).sort((a, b) => {
      if (a.id !== b.id) return a.id.localeCompare(b.id);
      return (order[a.profile] ?? 99) - (order[b.profile] ?? 99);
    });
  }

  function getSelectedItem() {
    if (!state.selectedKey) return null;
    return buildMergedCatalog(state.kind).find((item) => item.key === state.selectedKey) || null;
  }

  function renderStorageBadge() {
    const st = state.storageStatus;
    if (st.ok) {
      refs.b2Badge.className = "badge badge-ok";
      refs.b2Badge.textContent = `Connected: ${st.bucket}`;
    } else if (st.configured) {
      refs.b2Badge.className = "badge badge-err";
      refs.b2Badge.textContent = "B2 Error";
      refs.b2Badge.title = st.error || "Storage check failed";
    } else {
      refs.b2Badge.className = "badge badge-muted";
      refs.b2Badge.textContent = "B2 Offline";
      refs.b2Badge.title = st.error || "Storage is not configured";
    }
  }

  function renderCatalog() {
    const query = refs.searchInput.value.trim().toLowerCase();
    const profFilter = refs.profileFilter.value;
    const syncFilter = refs.syncFilter.value;

    const all = buildMergedCatalog(state.kind);
    const filtered = all.filter((item) => {
      if (query && !item.id.toLowerCase().includes(query)) return false;
      if (profFilter !== "all" && item.profile !== profFilter) return false;
      if (syncFilter !== "all" && item.sync !== syncFilter) return false;
      return true;
    });

    refs.catalogSummary.textContent = `${filtered.length} of ${all.length} ${state.kind === "series" ? "series" : "project"} profiles`;
    refs.catalogList.replaceChildren();

    if (filtered.length === 0) {
      const li = document.createElement("li");
      li.className = "muted";
      li.textContent = "No matching items.";
      refs.catalogList.appendChild(li);
      return;
    }

    for (const item of filtered) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "catalog-item";
      if (item.key === state.selectedKey) btn.classList.add("active");

      const top = document.createElement("div");
      top.className = "catalog-item-top";
      const name = document.createElement("span");
      name.className = "catalog-item-name";
      name.textContent = item.id;
      const [badgeLabel, badgeClass] = syncBadgeMeta(item.sync);
      top.append(name, makeBadge(badgeLabel, badgeClass));

      const bottom = document.createElement("div");
      bottom.className = "catalog-item-bottom";
      const left = document.createElement("span");
      left.textContent = item.profile;
      const right = document.createElement("span");
      if (item.local && Number.isFinite(item.local.duration)) {
        right.textContent = `${item.local.duration.toFixed(1)}s`;
      } else if (item.remote) {
        right.textContent = formatBytes(item.remote.total_bytes);
      } else {
        right.textContent = "";
      }
      bottom.append(left, right);

      btn.append(top, bottom);
      btn.addEventListener("click", () => selectItem(item.key));
      li.appendChild(btn);
      refs.catalogList.appendChild(li);
    }
  }

  function mediaBase(item) {
    if (item.kind === "series") {
      return `/media/series/${encodeURIComponent(item.id)}/${encodeURIComponent(item.profile)}`;
    }
    return `/media/${encodeURIComponent(item.id)}/${encodeURIComponent(item.profile)}`;
  }

  function resetLoop() {
    state.loopA = null;
    state.loopB = null;
    state.loopEnabled = false;
    updateLoopUI();
  }

  function updateLoopUI() {
    refs.loopToggleBtn.classList.toggle("active", state.loopEnabled);
    if (state.loopA === null && state.loopB === null) {
      refs.loopReadout.textContent = "";
    } else {
      refs.loopReadout.textContent = `A: ${formatTime(state.loopA)} / B: ${formatTime(state.loopB)}`;
    }
  }

  function renderSheets(item) {
    refs.sheetsGrid.replaceChildren();
    const sheets = item.local && Array.isArray(item.local.sheets) ? item.local.sheets : [];
    if (!sheets.length) {
      const p = document.createElement("p");
      p.className = "muted";
      p.textContent = item.kind === "series"
        ? "Series outputs do not generate contact sheets."
        : "No contact sheets found for this local profile.";
      refs.sheetsGrid.appendChild(p);
      return;
    }
    const base = mediaBase(item);
    for (const sheet of sheets) {
      const fig = document.createElement("figure");
      fig.className = "sheet-figure";
      const img = document.createElement("img");
      img.src = `${base}/${encodeURIComponent(sheet)}`;
      img.alt = `${item.id} ${sheet}`;
      img.loading = "lazy";
      const cap = document.createElement("figcaption");
      cap.textContent = sheet;
      fig.append(img, cap);
      refs.sheetsGrid.appendChild(fig);
    }
  }

  function renderBundles(item) {
    refs.bundlesList.replaceChildren();
    if (item.kind !== "project") {
      refs.bundlesBox.classList.add("hidden");
      return;
    }
    const matches = (state.remote.bundles || []).filter((b) => b.project === item.id);
    if (!matches.length) {
      refs.bundlesBox.classList.add("hidden");
      return;
    }
    refs.bundlesBox.classList.remove("hidden");
    for (const b of matches) {
      const li = document.createElement("li");
      li.className = "bundle-item";
      const name = document.createElement("span");
      name.className = "mono";
      name.textContent = b.filename;
      const meta = document.createElement("span");
      meta.className = "muted";
      meta.textContent = formatBytes(b.size);
      li.append(name, meta);
      refs.bundlesList.appendChild(li);
    }
  }

  function renderDetail() {
    const item = getSelectedItem();
    if (!item) {
      refs.emptyState.classList.remove("hidden");
      refs.detailView.classList.add("hidden");
      refs.videoPlayer.removeAttribute("src");
      refs.videoPlayer.replaceChildren();
      refs.videoPlayer.load();
      return;
    }

    refs.emptyState.classList.add("hidden");
    refs.detailView.classList.remove("hidden");
    refs.itemTitle.textContent = item.id;
    refs.itemProfile.textContent = item.profile;
    const [badgeLabel, badgeClass] = syncBadgeMeta(item.sync);
    refs.itemSync.className = `badge ${badgeClass}`;
    refs.itemSync.textContent = badgeLabel;

    const metaParts = [];
    if (item.local) {
      if (item.local.width && item.local.height) {
        metaParts.push(`${item.local.width}×${item.local.height}`);
      }
      if (item.local.fps) metaParts.push(`${item.local.fps} fps`);
      if (Number.isFinite(item.local.duration)) metaParts.push(`${item.local.duration.toFixed(2)}s`);
      if (item.local.sha256) metaParts.push(`sha256:${String(item.local.sha256).slice(0, 12)}`);
    }
    if (item.remote) {
      metaParts.push(`B2: ${item.remote.files} files (${formatBytes(item.remote.total_bytes)})`);
    }
    refs.itemMeta.textContent = metaParts.join(" · ");

    const b2Ready = Boolean(state.storageStatus.ok);
    const isProject = item.kind === "project";
    refs.optBundleRow.classList.toggle("hidden", !isProject);
    refs.optFramesRow.classList.toggle("hidden", !isProject);
    refs.optPullFramesRow.classList.toggle("hidden", !isProject);

    refs.pushBtn.disabled = !b2Ready || !item.local;
    refs.pullBtn.disabled = !b2Ready || !item.remote;
    refs.cloudPullBtn.disabled = !b2Ready || !item.remote;
    refs.shareBtn.disabled = !b2Ready || !item.remote;

    if (item.local) {
      refs.playerCard.classList.remove("hidden");
      refs.cloudOnlyCard.classList.add("hidden");
      const base = mediaBase(item);
      const src = `${base}/video.mp4`;
      if (refs.videoPlayer.getAttribute("src") !== src) {
        refs.videoPlayer.setAttribute("src", src);
        refs.videoPlayer.replaceChildren();
        if (item.local.has_subtitles) {
          const track = document.createElement("track");
          track.kind = "subtitles";
          track.label = item.local.language || "en";
          track.srclang = item.local.language || "en";
          track.src = `${base}/subtitles.vtt`;
          refs.videoPlayer.appendChild(track);
        }
        refs.videoPlayer.load();
      }
    } else {
      refs.playerCard.classList.add("hidden");
      refs.cloudOnlyCard.classList.remove("hidden");
      refs.videoPlayer.pause();
      refs.videoPlayer.removeAttribute("src");
      refs.videoPlayer.replaceChildren();
      refs.videoPlayer.load();
    }

    renderSheets(item);
    renderBundles(item);
    refs.metaJson.textContent = JSON.stringify(
      { local: item.local, remote: item.remote },
      null,
      2
    );
  }

  function selectItem(key) {
    if (state.selectedKey !== key) {
      resetLoop();
      refs.shareOutput.classList.add("hidden");
      refs.shareError.classList.add("hidden");
    }
    state.selectedKey = key;
    renderCatalog();
    renderDetail();
  }

  function switchSubPanel(panel) {
    state.activePanel = panel;
    document.querySelectorAll(".sub-tab").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.panel === panel);
    });
    el("panel-b2").classList.toggle("hidden", panel !== "b2");
    el("panel-sheets").classList.toggle("hidden", panel !== "sheets");
    el("panel-meta").classList.toggle("hidden", panel !== "meta");
  }

  function renderJobs(jobs) {
    refs.jobsList.replaceChildren();
    const activeCount = jobs.filter((j) => j.status === "queued" || j.status === "running").length;
    refs.jobsStatus.textContent = activeCount > 0 ? `${activeCount} running` : `${jobs.length} recent`;

    if (!jobs.length) {
      const li = document.createElement("li");
      li.className = "muted";
      li.textContent = "No transfer jobs yet.";
      refs.jobsList.appendChild(li);
      return;
    }

    for (const job of jobs) {
      const li = document.createElement("li");
      li.className = "job-row";

      const main = document.createElement("div");
      main.className = "job-main";
      let badgeVariant = "badge-muted";
      if (job.status === "done") badgeVariant = "badge-ok";
      else if (job.status === "error") badgeVariant = "badge-err";
      else if (job.status === "running") badgeVariant = "badge-info";

      const label = document.createElement("span");
      label.className = "mono";
      label.textContent = `${job.action.toUpperCase()} ${job.target}`;
      main.append(makeBadge(job.status, badgeVariant), label);

      const detail = document.createElement("span");
      detail.className = "job-detail";
      if (job.status === "done" && job.result && job.result.summary) {
        const s = job.result.summary;
        const parts = [];
        if (s.uploaded) parts.push(`${s.uploaded} uploaded`);
        if (s.downloaded) parts.push(`${s.downloaded} downloaded`);
        if (s.skipped) parts.push(`${s.skipped} skipped`);
        parts.push(formatBytes(s.bytes));
        detail.textContent = parts.join(" · ");
      } else if (job.status === "error") {
        detail.textContent = job.error || "Transfer failed";
      } else {
        detail.textContent = job.id;
      }

      li.append(main, detail);
      refs.jobsList.appendChild(li);
    }
  }

  async function pollJobs() {
    try {
      const data = await apiGet("/api/jobs");
      const jobs = data.jobs || [];
      renderJobs(jobs);

      let finishedNow = false;
      for (const job of jobs) {
        const prev = state.lastJobStates.get(job.id);
        if (prev && (prev === "queued" || prev === "running") && (job.status === "done" || job.status === "error")) {
          finishedNow = true;
          if (job.status === "done") {
            showToast(`${job.action.toUpperCase()} completed: ${job.target}`, "ok");
          } else {
            showToast(`${job.action.toUpperCase()} failed: ${job.error}`, "err");
          }
        }
        state.lastJobStates.set(job.id, job.status);
      }

      if (finishedNow) {
        await refreshCatalog();
      }

      const active = jobs.some((j) => j.status === "queued" || j.status === "running");
      if (active && !state.pollTimer) {
        state.pollTimer = setInterval(pollJobs, 1200);
      } else if (!active && state.pollTimer) {
        clearInterval(state.pollTimer);
        state.pollTimer = null;
      }
    } catch (_err) {
      if (state.pollTimer) {
        clearInterval(state.pollTimer);
        state.pollTimer = null;
      }
    }
  }

  async function refreshCatalog(force = false) {
    try {
      const statusUrl = force ? "/api/storage/status?refresh=1" : "/api/storage/status";
      const [videos, series, status] = await Promise.all([
        apiGet("/api/videos"),
        apiGet("/api/series"),
        apiGet(statusUrl),
      ]);
      state.localVideos = Array.isArray(videos) ? videos : [];
      state.localSeries = Array.isArray(series) ? series : [];
      state.storageStatus = status || { configured: false, ok: false };
      renderStorageBadge();

      if (state.storageStatus.ok) {
        try {
          state.remote = await apiGet("/api/storage/remote");
        } catch (_err) {
          state.remote = { projects: [], series: [], bundles: [] };
        }
      } else {
        state.remote = { projects: [], series: [], bundles: [] };
      }

      if (!getSelectedItem()) {
        const first = buildMergedCatalog(state.kind)[0];
        state.selectedKey = first ? first.key : null;
      }
      renderCatalog();
      renderDetail();
    } catch (err) {
      showToast(`Refresh failed: ${err.message}`, "err");
    }
  }

  async function submitPush() {
    const item = getSelectedItem();
    if (!item) return;
    try {
      const job = await apiPost("/api/storage/push", {
        kind: item.kind,
        id: item.id,
        profile: item.profile,
        include_bundle: item.kind === "project" && refs.optBundle.checked,
        include_frames: item.kind === "project" && refs.optFrames.checked,
        force: refs.optPushForce.checked,
      });
      state.lastJobStates.set(job.id, job.status);
      showToast(`Queued push for ${item.id}/${item.profile}`, "ok");
      await pollJobs();
    } catch (err) {
      showToast(`Push failed: ${err.message}`, "err");
    }
  }

  async function submitPull() {
    const item = getSelectedItem();
    if (!item) return;
    try {
      const job = await apiPost("/api/storage/pull", {
        kind: item.kind,
        id: item.id,
        profile: item.profile,
        include_frames: item.kind === "project" && refs.optPullFrames.checked,
        force: refs.optPullForce.checked,
      });
      state.lastJobStates.set(job.id, job.status);
      showToast(`Queued pull for ${item.id}/${item.profile}`, "ok");
      await pollJobs();
    } catch (err) {
      showToast(`Pull failed: ${err.message}`, "err");
    }
  }

  async function submitShare() {
    const item = getSelectedItem();
    if (!item) return;
    refs.shareError.classList.add("hidden");
    try {
      const res = await apiPost("/api/storage/share", {
        kind: item.kind,
        id: item.id,
        profile: item.profile,
        file: refs.shareFile.value,
        expires_in: Number(refs.shareExpiry.value),
      });
      refs.shareUrl.value = res.url || "";
      refs.shareOutput.classList.remove("hidden");
      showToast("Share link generated", "ok");
    } catch (err) {
      refs.shareOutput.classList.add("hidden");
      refs.shareError.textContent = err.message;
      refs.shareError.classList.remove("hidden");
    }
  }

  function wireEvents() {
    refs.refreshBtn.addEventListener("click", () => {
      refreshCatalog(true);
      pollJobs();
    });

    [refs.tabProjects, refs.tabSeries].forEach((tab) => {
      tab.addEventListener("click", () => {
        state.kind = tab.dataset.kind;
        refs.tabProjects.classList.toggle("active", state.kind === "project");
        refs.tabSeries.classList.toggle("active", state.kind === "series");
        const first = buildMergedCatalog(state.kind)[0];
        state.selectedKey = first ? first.key : null;
        resetLoop();
        renderCatalog();
        renderDetail();
      });
    });

    refs.searchInput.addEventListener("input", renderCatalog);
    refs.profileFilter.addEventListener("change", renderCatalog);
    refs.syncFilter.addEventListener("change", renderCatalog);

    document.querySelectorAll(".sub-tab").forEach((btn) => {
      btn.addEventListener("click", () => switchSubPanel(btn.dataset.panel));
    });

    document.querySelectorAll("[data-speed]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const speed = Number(btn.dataset.speed);
        refs.videoPlayer.playbackRate = speed;
        document.querySelectorAll("[data-speed]").forEach((b) => {
          b.classList.toggle("active", b === btn);
        });
      });
    });

    refs.loopABtn.addEventListener("click", () => {
      state.loopA = refs.videoPlayer.currentTime;
      updateLoopUI();
    });
    refs.loopBBtn.addEventListener("click", () => {
      state.loopB = refs.videoPlayer.currentTime;
      updateLoopUI();
    });
    refs.loopToggleBtn.addEventListener("click", () => {
      if (state.loopA === null || state.loopB === null || state.loopB <= state.loopA) {
        showToast("Set A and B with B after A to loop", "err");
        return;
      }
      state.loopEnabled = !state.loopEnabled;
      updateLoopUI();
    });
    refs.loopClearBtn.addEventListener("click", resetLoop);
    refs.videoPlayer.addEventListener("timeupdate", () => {
      if (
        state.loopEnabled &&
        state.loopA !== null &&
        state.loopB !== null &&
        refs.videoPlayer.currentTime >= state.loopB
      ) {
        refs.videoPlayer.currentTime = state.loopA;
      }
    });

    refs.pushBtn.addEventListener("click", submitPush);
    refs.pullBtn.addEventListener("click", submitPull);
    refs.cloudPullBtn.addEventListener("click", submitPull);
    refs.shareBtn.addEventListener("click", submitShare);
    refs.copyShareBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(refs.shareUrl.value);
        showToast("Link copied to clipboard", "ok");
      } catch (_err) {
        refs.shareUrl.select();
        showToast("Select and copy the URL manually", "warn");
      }
    });
  }

  wireEvents();
  refreshCatalog();
  pollJobs();
})();
