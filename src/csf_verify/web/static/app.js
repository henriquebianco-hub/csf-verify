// The page: collects the files, hands them to the worker, shows and offers the reports.
"use strict";

const $ = (sel) => document.querySelector(sel);
const status = $("#status");
const runButton = $("#run");
const exampleButton = $("#example");
const SINGLE = ["analysis", "register", "risk_register", "community_profile", "org_config", "ai_register", "assumptions"];
const MULTI = ["sources", "records"];
const LABEL = {
  "report.html": "Report (HTML)",
  "report.md": "Report (Markdown)",
  "findings.json": "Findings (JSON)",
  "findings.sarif": "Findings (SARIF)",
};
let urls = [];
let bugUrl = null;
let busy = false;
let ready = false;

const worker = new Worker("worker.js", { type: "module" });

function setStatus(text, kind) {
  status.textContent = text;
  status.className = "status" + (kind ? " " + kind : "");
}

function useCase() {
  return document.querySelector('input[name="use_case"]:checked').value;
}

function showRelevant() {
  const uc = useCase();
  for (const el of document.querySelectorAll("[data-uc]")) {
    el.hidden = !el.dataset.uc.split(" ").includes(uc);
  }
  if (uc.startsWith("uc")) exampleButton.textContent = `Fill in example files for Use Case ${uc.slice(2)}`;
  updateReady();
}

function setFiles(input, files) {
  const transfer = new DataTransfer();
  for (const f of files) transfer.items.add(f);
  input.files = transfer.files;
  showChosen(input);
}

function showChosen(input) {
  // The names of the chosen files under each box, each with a button that takes it out again.
  const list = document.getElementById(input.id + "-chosen");
  const box = input.closest(".drop");
  if (box) box.classList.toggle("has-file", input.files.length > 0);
  if (list) {
    list.replaceChildren();
    [...input.files].forEach((f, i) => {
      const li = document.createElement("li");
      const name = document.createElement("span");
      name.textContent = f.name;
      const remove = document.createElement("button");
      remove.type = "button";
      remove.textContent = "\u2715";
      remove.setAttribute("aria-label", `Remove ${f.name}`);
      remove.addEventListener("click", () => {
        setFiles(input, [...input.files].filter((_, j) => j !== i));
        input.focus();
      });
      li.append(name, remove);
      list.append(li);
    });
  }
  updateReady();
}

function updateReady() {
  const note = $("#ready");
  if (!ready) {
    note.textContent = "Loading the checker…";
    return;
  }
  const analysis = $("#analysis").files[0];
  if (!analysis) {
    note.textContent = useCase() === "ids"
      ? "Add the file to check in step 2 to run the checks."
      : "Add the AI-generated analysis in step 2 to run the checks.";
    return;
  }
  let extra = 0;
  for (const role of [...SINGLE, ...MULTI]) {
    const input = document.getElementById(role);
    if (role !== "analysis" && input && !input.closest("[hidden]")) extra += input.files.length;
  }
  if (useCase() === "ids") {
    note.textContent = `Ready to check the CSF identifiers in ${analysis.name}.`;
    return;
  }
  note.textContent = `Ready to check ${analysis.name}` +
    (extra ? ` with ${plural(extra, "more file")}.` : " on its own (add more files for more checks).");
}

async function readFiles() {
  const files = {};
  for (const role of [...SINGLE, ...MULTI]) {
    const input = document.getElementById(role);
    if (!input || input.closest("[hidden]") || !input.files.length) continue;
    const chosen = SINGLE.includes(role) ? [input.files[0]] : [...input.files];
    files[role] = await Promise.all(
      chosen.map(async (f) => ({ name: f.name, data: await f.arrayBuffer() })),
    );
  }
  return files;
}

function setBusy(on) {
  busy = on;
  runButton.disabled = on;
  exampleButton.disabled = on;
  runButton.setAttribute("aria-busy", String(on));
}

function offerBugReport(bug) {
  // The redacted bug-report.json: rule IDs, cells and the shape of the files, no text from them.
  if (bugUrl) URL.revokeObjectURL(bugUrl);
  bugUrl = null;
  $("#bug").hidden = !bug;
  if (!bug) return;
  bugUrl = URL.createObjectURL(new Blob([bug.data], { type: bug.mime }));
  $("#bug-link").href = bugUrl;
  $("#bug-link").download = bug.name;
}

function plural(n, word) {
  return `${n} ${word}${n === 1 ? "" : "s"}`;
}

function showResult(result, files) {
  for (const u of urls) URL.revokeObjectURL(u);
  urls = [];
  const s = result.summary;
  const sev = s.by_severity;
  const parts = [
    `${s.analysis}: ${plural(s.total, "finding")}`,
    `(${plural(sev.error, "error")}, ${plural(sev.warning, "warning")}, ${sev.info} info).`,
  ];
  if (s.not_run) parts.push(`${plural(s.not_run, "check")} could not run for lack of an input; the report says which.`);
  $("#summary").textContent = parts.join(" ");
  const list = $("#downloads");
  list.replaceChildren();
  let html = null;
  for (const f of files) {
    const url = URL.createObjectURL(new Blob([f.data], { type: f.mime }));
    urls.push(url);
    if (f.name === "report.html") html = url;
    const a = document.createElement("a");
    a.href = url;
    a.download = f.name;
    a.textContent = `Download ${LABEL[f.name] || "annotated workbook (" + f.name + ")"}`;
    const li = document.createElement("li");
    li.append(a);
    list.append(li);
  }
  const htmlItem = [...list.children].find((li) => li.firstChild.href === html);
  if (htmlItem) list.prepend(htmlItem); // the HTML report first: it is the one to read
  // The report fills the Report tab; "Open in a new tab" gives it a browser tab of its own,
  // which prints like any page.
  $("#report").src = html || "about:blank";
  $("#open-report").href = html || "#";
  $("#open-report").hidden = !html;
  $("#tab-report").disabled = false;
  showTab("report");
  $("#results-h").focus({ preventScroll: true });
}

function showTab(name) {
  // Two tabs: the form ("check") and the results ("report"). Each has the page to itself.
  for (const tab of document.querySelectorAll('[role="tab"]')) {
    const on = tab.id === `tab-${name}`;
    tab.setAttribute("aria-selected", String(on));
    tab.tabIndex = on ? 0 : -1;
    document.getElementById(tab.getAttribute("aria-controls")).hidden = !on;
  }
  const bar = $(".tabs");
  if (bar.getBoundingClientRect().top < 0) bar.scrollIntoView();
}

for (const tab of document.querySelectorAll('[role="tab"]')) {
  tab.addEventListener("click", () => showTab(tab.id.slice(4)));
  tab.addEventListener("keydown", (e) => {
    // Arrow keys move between the tabs, as in any tab list.
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    const tabs = [...document.querySelectorAll('[role="tab"]:not(:disabled)')];
    const next = tabs[(tabs.indexOf(tab) + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
    e.preventDefault();
    next.focus();
    showTab(next.id.slice(4));
  });
}

worker.onmessage = (event) => {
  const msg = event.data;
  if (msg.type === "status") setStatus(msg.text);
  else if (msg.type === "ready") {
    $("#version").textContent = msg.version;
    setStatus("Ready. Your files stay in this browser tab.", "ok");
    ready = true;
    setBusy(false);
    updateReady();
  } else if (msg.type === "result") {
    setBusy(false);
    offerBugReport(msg.bug);
    if (msg.result.ok) {
      setStatus("Done.", "ok");
      showResult(msg.result, msg.files);
    } else {
      const details = (msg.result.details || []).join("\n");
      setStatus(`csf-verify could not check this: ${msg.result.error}${details ? "\n" + details : ""}`, "error");
    }
  } else if (msg.type === "example-files") {
    fillPickers(msg.files);
    setBusy(false);
    const names = msg.files.map((f) => f.name).join(", ");
    setStatus(
      `The example's files (fictional, with mistakes planted on purpose) are now in the boxes ` +
        `in step 2: ${names}. Select "Run the checks" to check them like any other files.`,
      "ok",
    );
    runButton.focus();
  } else if (msg.type === "failed") {
    if (!msg.fatal) setBusy(false);
    setStatus(msg.text, "error");
  }
};

$("#form").addEventListener("change", (e) => {
  if (e.target.name === "use_case") showRelevant();
  else if (e.target.type === "file") showChosen(e.target);
});

// Dropping files on a box puts them in that box's file picker.
for (const box of document.querySelectorAll(".drop[data-role]")) {
  const input = document.getElementById(box.dataset.role);
  box.addEventListener("dragover", (e) => {
    e.preventDefault();
    box.classList.add("dragging");
  });
  box.addEventListener("dragleave", () => box.classList.remove("dragging"));
  box.addEventListener("drop", (e) => {
    e.preventDefault();
    box.classList.remove("dragging");
    const dropped = [...e.dataTransfer.files];
    if (!dropped.length) return;
    setFiles(input, input.multiple ? [...input.files, ...dropped] : dropped.slice(0, 1));
  });
}
// A file dropped beside the boxes must not replace the page.
window.addEventListener("dragover", (e) => e.preventDefault());
window.addEventListener("drop", (e) => e.preventDefault());

$("#clear").addEventListener("click", () => {
  for (const role of [...SINGLE, ...MULTI]) setFiles(document.getElementById(role), []);
});

$("#again").addEventListener("click", () => {
  // Back to an empty form. A report already open in its own tab stays open.
  for (const role of [...SINGLE, ...MULTI]) setFiles(document.getElementById(role), []);
  showTab("check");
  $("#tab-report").disabled = true;
  $("#summary").textContent = "";
  $("#downloads").replaceChildren();
  $("#report").src = "about:blank";
  $("#open-report").href = "#";
  offerBugReport(null);
  setStatus("Ready for another analysis. Pick its use case, then add its files.", "ok");
  $("#main").scrollIntoView({ behavior: "smooth" });
  document.querySelector('input[name="use_case"]:checked').focus({ preventScroll: true });
});

$("#form").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (busy) return;
  if (!$("#analysis").files.length) {
    setStatus("Choose the AI-generated analysis to check.", "error");
    $("#analysis").focus();
    return;
  }
  setBusy(true);
  setStatus("Checking… This usually takes a few seconds.");
  const request = {
    use_case: useCase(),
    prompt_variant: $("#prompt_variant").value,
    files: await readFiles(),
  };
  const transfer = Object.values(request.files).flat().map((f) => f.data);
  worker.postMessage({ type: "run", request }, transfer);
});

function fillPickers(files) {
  // Put the example's files in the ordinary file pickers, so the example is checked exactly
  // like files the user chooses.
  for (const role of [...SINGLE, ...MULTI]) {
    const input = document.getElementById(role);
    if (!input) continue;
    const transfer = new DataTransfer();
    for (const f of files.filter((x) => x.role === role)) {
      transfer.items.add(new File([f.data], f.name));
    }
    input.files = transfer.files;
    showChosen(input);
  }
}

exampleButton.addEventListener("click", () => {
  if (busy) return;
  setBusy(true);
  setStatus("Loading the example's files…");
  worker.postMessage({ type: "example", useCase: useCase() });
});

showRelevant();
