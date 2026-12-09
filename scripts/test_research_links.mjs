import assert from "node:assert/strict";
import fs from "node:fs";
import katex from "katex";

const quant = new URL("../quant/", import.meta.url);
const read = url => fs.readFileSync(url, "utf8");
const routes = new Map([
  ["math", "math/index.html"], ["ml", "ml/index.html"], ["pricing", "assets/index.html"],
  ["portfolio", "research/index.html"], ["execution", "research/execution-risk.html"],
  ["vintage", "feeds/index.html"], ["inference", "audit/index.html"],
  ["companies", "institutional-quant-research.html"],
]);
const pages = ["index", "examples", "integrated", ...routes.keys()];
const entities = new Map([["&lt;", "<"], ["&gt;", ">"], ["&amp;", "&"], ["&quot;", '"'], ["&#x27;", "'"]]);
const decode = text => text.replace(/&(?:lt|gt|amp|quot|#x27);/g, entity => entities.get(entity));
let equations = 0;
let references = 0;

for (const page of pages) {
  const url = new URL("research-links/" + page + ".html", quant);
  const html = read(url);
  assert.equal((html.match(/<h1>/g) || []).length, 1, page);
  assert(!/学习进度|修改命令|修改规则|一手来源深度档案/.test(html), page);
  for (const match of html.matchAll(/(?:href|src)="([^"]+)"/g)) {
    if (/^https:/.test(match[1])) continue;
    const target = new URL(decode(match[1]), url);
    if (target.pathname.endsWith("/")) target.pathname += "index.html";
    assert(fs.existsSync(target), page + " -> " + match[1]);
    if (target.hash) assert(read(target).includes('id="' + target.hash.slice(1) + '"'), match[1]);
    references++;
  }
  for (const match of html.matchAll(/\$\$([^$]+)\$\$|\\\((.*?)\\\)/g)) {
    katex.renderToString(decode(match[1] ?? match[2]), {
      displayMode: match[1] !== undefined, strict: "error", throwOnError: true,
    });
    equations++;
  }
  if (routes.has(page)) {
    assert.equal((html.match(/<section id="section-/g) || []).length, 4, page);
    assert(html.includes("<h2>参考文献</h2>"), page);
    assert(read(new URL(routes.get(page), quant)).includes("research-links/" + page + '.html"'), page);
    assert(read(new URL("research-links/index.html", quant)).includes('href="' + page + '.html"'), page);
  }
}
assert(read(new URL("index.html", quant)).includes('href="./research-links/"'));
assert(read(new URL("sidebar-v2.js", quant)).includes('route("research-links")'));
assert(equations > 50);
console.log(pages.length, "pages,", references, "local references,", equations, "strict KaTeX expressions");
