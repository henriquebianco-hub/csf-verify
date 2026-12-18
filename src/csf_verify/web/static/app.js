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
  if (html) $("#report").src = html;
  $("#results").hidden = false;
  $("#results-h").focus();
}

worker.onmessage = (event) => {
  const msg = event.data;
  if (msg.type === "status") setStatus(msg.text);
  else if (msg.type === "ready") {
    $("#version").textContent = msg.version;
    setStatus("Ready. Your files stay in this browser tab.", "ok");
    setBusy(false);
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
        `above: ${names}. Select "Run the checks" to check them like any other files.`,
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
  setStatus("Checking…");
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
  }
}

exampleButton.addEventListener("click", () => {
  if (busy) return;
  setBusy(true);
  setStatus("Loading the example's files…");
  worker.postMessage({ type: "example", useCase: useCase() });
});

showRelevant();
