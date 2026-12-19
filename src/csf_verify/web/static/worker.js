// Runs Pyodide and csf-verify off the page's main thread (a module worker). Messages:
//   in:  {type: "run", request}   request as for csf_verify.browser.check, with file bytes
//   in:  {type: "example", useCase} -> out: {type: "example-files", files: [{role, name, data}]}
//   out: {type: "status", text} | {type: "ready", version} | {type: "result", result, files}
//        | {type: "failed", text}
let pyodide = null;

async function start() {
  // config.json is checked with the server every time: it names this release's bundle.
  const config = await (await fetch("config.json", { cache: "no-cache" })).json();
  postMessage({ type: "status", text: "Loading Python…" });
  const indexURL = new URL(config.pyodideIndexURL, self.location.href).href;
  const { loadPyodide } = await import(indexURL + "pyodide.mjs");
  pyodide = await loadPyodide({ indexURL });
  postMessage({ type: "status", text: "Loading libraries…" });
  await pyodide.loadPackage(config.packages);
  const bundle = await (await fetch(config.bundle || "csf-verify-bundle.zip")).arrayBuffer();
  pyodide.unpackArchive(bundle, "zip", { extractDir: "/csfv/lib" });
  pyodide.runPython("import sys; sys.path.insert(0, '/csfv/lib'); import csf_verify.browser");
  const version = pyodide.runPython("import csf_verify; csf_verify.__version__");
  postMessage({ type: "ready", version });
}

function writeFiles(files) {
  // files: {role: [{name, data: ArrayBuffer}]} -> {role: [{name, path}]}
  const FS = pyodide.FS;
  FS.mkdirTree("/csfv/in");
  for (const entry of FS.readdir("/csfv/in")) {
    if (entry !== "." && entry !== "..") removeTree("/csfv/in/" + entry);
  }
  const out = {};
  for (const [role, list] of Object.entries(files)) {
    out[role] = list.map((f, i) => {
      const dir = `/csfv/in/${role}/${i}`;
      FS.mkdirTree(dir);
      const path = `${dir}/${f.name.replace(/[\\/]/g, "_")}`;
      FS.writeFile(path, new Uint8Array(f.data));
      return { name: f.name, path };
    });
  }
  return out;
}

function removeTree(path) {
  const FS = pyodide.FS;
  if (FS.isDir(FS.stat(path).mode)) {
    for (const entry of FS.readdir(path)) {
      if (entry !== "." && entry !== "..") removeTree(path + "/" + entry);
    }
    FS.rmdir(path);
  } else {
    FS.unlink(path);
  }
}

onmessage = async (event) => {
  const msg = event.data;
  if (msg.type === "example") {
    try {
      const list = JSON.parse(pyodide.globals.get("csf_verify").browser.example_files(msg.useCase));
      const files = list.map((f) => ({
        role: f.role, name: f.name, data: pyodide.FS.readFile(f.path).buffer,
      }));
      postMessage({ type: "example-files", useCase: msg.useCase, files }, files.map((f) => f.data));
    } catch (err) {
      postMessage({ type: "failed", text: String(err && err.message ? err.message : err) });
    }
    return;
  }
  if (msg.type !== "run") return;
  try {
    const request = { ...msg.request };
    if (request.files) request.files = writeFiles(request.files);
    const check = pyodide.globals.get("csf_verify").browser.check;
    const result = JSON.parse(check(JSON.stringify(request)));
    const files = (result.outputs || []).map((o) => ({
      name: o.name, mime: o.mime, data: pyodide.FS.readFile(o.path),
    }));
    const b = result.bug_report;
    const bug = b ? { name: b.name, mime: b.mime, data: pyodide.FS.readFile(b.path) } : null;
    postMessage({ type: "result", result, files, bug });
  } catch (err) {
    postMessage({ type: "failed", text: String(err && err.message ? err.message : err) });
  }
};

start().catch((err) => {
  postMessage({ type: "failed", text: "The checker could not load: " + err, fatal: true });
});
