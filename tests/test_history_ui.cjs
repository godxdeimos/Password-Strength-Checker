const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { analyzePassword } = require("../static/js/analyzer.js");
const source = fs.readFileSync(path.join(__dirname, "../static/js/script.js"), "utf8");

function element() {
  return {
    value: "", type: "password", textContent: "", disabled: false,
    dataset: {}, listeners: {}, children: [],
    addEventListener(name, handler) { this.listeners[name] = handler; },
    replaceChildren() { this.children = []; },
    append(...children) { this.children.push(...children); },
    setAttribute() {}, focus() {}
  };
}

async function setup({ fail = false, pending = null } = {}) {
  const elements = new Map(), posts = [];
  const $ = id => {
    if (!elements.has(id)) elements.set(id, element());
    return elements.get(id);
  };
  const fetch = async (url, options) => {
    if (url === "/blocklist") return { ok: true, text: async () => "password\n123456\n" };
    assert.equal(url, "/history");
    assert.equal(options.method, "POST");
    posts.push(JSON.parse(options.body));
    if (pending) await pending;
    return { ok: !fail };
  };
  vm.runInNewContext(source, {
    document: { getElementById: $, createElement: element },
    analyzePassword, fetch,
    crypto: { getRandomValues: bytes => bytes.fill(42) }
  });
  await new Promise(resolve => setImmediate(resolve));
  const type = value => { $("password").value = value; $("password").listeners.input(); };
  const click = () => $("analyze").listeners.click();
  return { $, posts, type, click };
}

test("typing, generation and empty analysis do not save; explicit click saves only category", async () => {
  const ui = await setup();
  await ui.click();
  ui.type("password");
  assert.equal(ui.posts.length, 0);
  await ui.click();
  assert.deepEqual(ui.posts, [{ strength: "Weak" }]);
  assert.match(ui.$("save-status").textContent, /saved to history/);
  ui.$("generate").listeners.click();
  ui.$("clear").listeners.click();
  ui.type("a".repeat(129));
  await ui.click();
  assert.equal(ui.posts.length, 1);
});

test("Enter saves once; failed save shows error and unlocks button", async () => {
  const ui = await setup({ fail: true });
  ui.type("password");
  ui.$("password").listeners.keydown({ key: "Enter", preventDefault() {} });
  await new Promise(resolve => setImmediate(resolve));
  assert.deepEqual(ui.posts, [{ strength: "Weak" }]);
  assert.match(ui.$("save-status").textContent, /could not be confirmed/);
  assert.equal(ui.$("analyze").disabled, false);
});

test("concurrent clicks do not create duplicate records", async () => {
  let release;
  const pending = new Promise(resolve => { release = resolve; });
  const ui = await setup({ pending });
  ui.type("password");
  const first = ui.click();
  assert.equal(ui.$("analyze").disabled, true);
  await ui.click();
  assert.equal(ui.posts.length, 1);
  release();
  await first;
  assert.equal(ui.$("analyze").disabled, false);
});
