import {widgets} from "./widgets.js";
const panels = {
  ...widgets,
  receipt: () => import("./receipt.js"),
  stream: () => import("./stream.js"),
  swap: () => import("./swap.js"),
  compat: () => import("./compat.js"),
  schema: () => import("./schema.js"),
  paths: () => import("./paths.js"),
  kida: () => import("./kida.js"),
  patitas: () => import("./markdown.js"),
  bengal: () => import("./yaml.js"),
  plume: () => import("./names.js"),
  furatena: () => import("./index-file.js"),
  rosettes: () => import("./colors.js")
};

function element(tag, text, cls) {
  const el = document.createElement(tag);
  if (text != null) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}
async function init(root) {
  const item = panels[root.dataset.lab];
  const panel = typeof item === "function" ? await item() : item;
  const trigger = root.closest("article")?.querySelector("[data-case]");
  const sample = panel.scenario;
  function showCase() {
    const active = sample && location.hash === "#" + sample.id;
    mount(root, panel, active ? sample : null);
  }
  if (sample && trigger) {
    trigger.addEventListener("click", () => {
      if (location.hash === "#" + sample.id) showCase();
    });
    window.addEventListener("hashchange", event => {
      const anchor = "#" + sample.id;
      if (location.hash === anchor || (new URL(event.oldURL).hash === anchor && !location.hash)) showCase();
    });
  }
  showCase();
}
function mount(root, {fields, evaluate}, sample) {
  const form = element("form");
  const result = element("div", "", "answer");
  result.setAttribute("role", "status");
  result.setAttribute("aria-live", "polite");
  form.addEventListener("submit", e => e.preventDefault());
  for (const [key, title, value, options] of sample?.fields ?? fields) {
    const label = element("label", title);
    let input;
    if (Array.isArray(options)) {
      input = element("select");
      for (const choice of options) input.add(new Option(choice, choice, choice === value, choice === value));
    } else if (typeof value === "number") {
      input = element("input");
      input.type = "number";
      input.min = options ?? 0;
      input.max = 1000000;
      input.step = 1;
      input.required = true;
      input.defaultValue = value;
    } else if (options === "short") {
      input = element("input");
      input.defaultValue = value;
      input.maxLength = 500;
    } else {
      input = element("textarea");
      input.defaultValue = value;
      input.rows = options ?? 7;
      input.maxLength = 16000;
      input.spellcheck = false;
    }
    if (typeof value !== "number") label.className = "wide";
    input.name = key;
    label.append(input);
    form.append(label);
  }
  const actions = element("div", "", "actions wide");
  const reset = element("button", "Reset sample");
  reset.type = "reset";
  const copy = element("button", "Copy result");
  copy.type = "button";
  actions.append(reset, copy);
  if (sample) {
    const share = element("button", "Copy example link");
    share.type = "button";
    share.onclick = async () => {
      // Only share the named example. Never serialize pasted headers or markup.
      const url = new URL(document.querySelector('link[rel="canonical"]')?.href ?? location.href);
      url.search = "";
      url.hash = sample.id;
      try {
        await navigator.clipboard.writeText(url.href);
        share.textContent = "Example link copied";
      } catch {
        const link = element("a", "Open example link");
        link.href = url.href;
        share.replaceWith(link);
      }
    };
    actions.append(share);
    const normal = element("a", "Original sample");
    normal.href = location.pathname;
    actions.append(normal);
    form.append(element("small", "The link opens the starting example. Edits stay in this tab.", "wide"));
  }
  form.append(actions);
  let output = "";
  copy.onclick = async () => {
    try {
      await navigator.clipboard.writeText(output);
      copy.textContent = "Copied";
    } catch {
      copy.textContent = "Select the result to copy";
    }
  };
  function render() {
    result.replaceChildren();
    copy.disabled = true;
    copy.textContent = "Copy result";
    try {
      const data = Object.fromEntries(new FormData(form));
      for (const el of form.querySelectorAll("input[type=number]")) {
        if (!el.validity.valid) throw Error("Enter whole numbers within the allowed limits.");
        data[el.name] = el.valueAsNumber;
      }
      const {title, body, note, bars, preview, download} = evaluate(data, sample?.id);
      result.append(element("strong", title));
      for (const [name, value, max] of bars || []) {
        const bar = element("div", name, "metric");
        const line = element("div");
        line.style.width = Math.max(0, Math.min(value / Math.max(1, max), 1) * 100) + "%";
        bar.append(line);
        result.append(bar);
      }
      if (preview) result.append(preview);
      if (body) result.append(element("pre", body));
      if (note) result.append(element("p", note));
      output = download ?? [title, body, note].filter(Boolean).join("\n");
      copy.disabled = false;
    } catch (err) {
      result.append(element("strong","Check your input"), element("pre",String(err.message).slice(0,500)));
    }
  }
  form.oninput = render;
  form.onreset = () => setTimeout(render, 0);
  root.replaceChildren(form, result);
  render();
}
const root = document.querySelector("[data-lab]");
if (root) init(root).catch(() => {
  root.textContent = "The interactive preview is unavailable. Follow the worked example below or download its Python source.";
});
const filter = document.querySelector("[data-filter]");
if (filter) {
  const cards = [...document.querySelectorAll("[data-example]")];
  filter.oninput = () => {
    const words = filter.value.toLowerCase().trim().split(/\s+/);
    cards.forEach(card => { card.hidden = !words.every(word => card.textContent.toLowerCase().includes(word)); });
    const count = cards.filter(card => !card.hidden).length;
    document.querySelector("[data-count]").textContent = count ? count + (count === 1 ? " example" : " examples") : "No matches. Try another library or topic.";
  };
}
