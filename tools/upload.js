// Batch-upload emoji to Slack. Open https://<workspace>.slack.com/customize/emoji while signed in,
// paste this into the browser console, then click the "Upload meow emoji" button it adds and pick
// the files. Each file's name (without .png/.gif) becomes the emoji name. Names that already exist
// are skipped; nothing is deleted or replaced. The page's own session sends the requests, and the
// token never leaves the page.
(() => {
  const LIMIT = 128 * 1024;
  const NAME = /^[a-z0-9_-]+$/;
  const token = window.boot_data && window.boot_data.api_token;
  if (!token) throw new Error("Open https://<workspace>.slack.com/customize/emoji first: no Slack session token on this page.");

  async function api(method, fields) {
    const f = new FormData();
    f.append("token", token);
    for (const [k, v] of Object.entries(fields)) f.append(k, v);
    for (let attempt = 0; ; attempt++) {
      const res = await fetch(`/api/${method}`, { method: "POST", body: f });
      if (res.status === 429 && attempt < 5) {
        await new Promise((r) => setTimeout(r, 1000 * Number(res.headers.get("retry-after") || 3)));
        continue;
      }
      const body = await res.json().catch(() => ({ ok: false, error: `http_${res.status}` }));
      if (body.error === "ratelimited" && attempt < 5) {
        await new Promise((r) => setTimeout(r, 3000));
        continue;
      }
      return body;
    }
  }

  async function existingNames() {
    const names = new Set();
    for (let page = 1; ; page++) {
      const r = await api("emoji.adminList", { page: String(page), count: "500" });
      if (!r.ok) throw new Error(`emoji.adminList failed: ${r.error}`);
      r.emoji.forEach((e) => names.add(e.name));
      if (!r.paging || page >= r.paging.pages) return names;
    }
  }

  async function upload(files) {
    const before = await existingNames();
    const report = [];
    for (const file of files) {
      const name = file.name.replace(/\.(png|gif)$/i, "").toLowerCase();
      if (!/\.(png|gif)$/i.test(file.name)) { report.push(`${file.name}: skipped, not a PNG or GIF`); continue; }
      if (!NAME.test(name)) { report.push(`${name}: skipped, Slack names use a-z, 0-9, - and _ only`); continue; }
      if (file.size > LIMIT) { report.push(`${name}: skipped, ${file.size} bytes is over Slack's 128 KB limit`); continue; }
      if (before.has(name)) { report.push(`${name}: already exists, left as is`); continue; }
      const r = await api("emoji.add", { mode: "data", name, image: file });
      report.push(`${name}: ${r.ok ? "added" : `failed (${r.error})`}`);
    }
    const after = await existingNames();
    const missing = files
      .map((f) => f.name.replace(/\.(png|gif)$/i, "").toLowerCase())
      .filter((n) => NAME.test(n) && !after.has(n));
    console.log(`${report.join("\n")}\n\nNot in the workspace afterwards: ${missing.length ? missing.join(", ") : "none"}`);
  }

  // A file picker only opens from a real click, so the script adds a button instead of opening it.
  const input = Object.assign(document.createElement("input"), { type: "file", multiple: true, accept: ".png,.gif" });
  const button = Object.assign(document.createElement("button"), { textContent: "Upload meow emoji" });
  Object.assign(button.style, { position: "fixed", right: "24px", bottom: "24px", zIndex: 99999, padding: "12px 18px", font: "600 15px sans-serif", borderRadius: "8px", border: "0", background: "#4a154b", color: "#fff", cursor: "pointer" });
  button.onclick = () => input.click();
  input.onchange = async () => {
    button.disabled = true;
    button.textContent = "Uploading…";
    try {
      await upload([...input.files]);
    } catch (e) {
      console.error(e);
    } finally {
      button.remove();
    }
  };
  document.body.append(button);
  console.log("Click the purple \"Upload meow emoji\" button at the bottom right and pick the files.");
})();
