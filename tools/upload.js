// Paste into the browser console on https://<workspace>.slack.com/customize/emoji while signed in
// as a workspace member allowed to add emoji. It reads the batch tools/bridge.html left in
// window.name, skips names that already exist, uploads the rest, and reports what is missing.
(async () => {
  const t = boot_data.api_token;
  const raw = window.name;
  window.name = "";
  const list = () => {
    const f = new FormData();
    f.append("token", t);
    f.append("queries", "meow-");
    f.append("count", "1000");
    return f;
  };
  const names = async () =>
    (await (await fetch("/api/emoji.adminList", { method: "POST", body: list() })).json()).emoji.map((e) => e.name);
  const before = await names();
  const out = [];
  const want = [];
  for (const part of raw.split(":").slice(2).join(":").split("~")) {
    const [name, file, b64] = part.split("|");
    want.push(name);
    if (before.includes(name)) { out.push(`${name}: exists`); continue; }
    const bin = atob(b64);
    const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
    const f = new FormData();
    f.append("token", t);
    f.append("mode", "data");
    f.append("name", name);
    f.append("image", new Blob([bytes], { type: file.endsWith(".gif") ? "image/gif" : "image/png" }), file);
    const r = await (await fetch("/api/emoji.add", { method: "POST", body: f })).json();
    out.push(`${name}: ${r.ok ? "ok" : r.error}`);
  }
  const after = await names();
  console.log(out.join("\n"), "\nmissing:", want.filter((n) => !after.includes(n)));
})();
