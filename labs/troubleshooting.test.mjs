import {fileURLToPath} from "node:url";
import assert from "node:assert/strict";
import test from "node:test";
import {build} from "esbuild";

test("history restores can collide with swaps even when ordinary visits vary", async () => {
  const {widgets} = await import("./web/widgets.js");
  const {scenario, evaluate} = widgets.chirp;
  const headers = scenario.fields[0][2];
  assert.equal(evaluate({headers}).title, "Separate cache variants");
  assert.equal(evaluate({headers}, scenario.id).title, "Back can reuse the list");
  const varied = headers + ", HX-History-Restore-Request";
  assert.equal(evaluate({headers:varied}, scenario.id).title, "Restore has a separate cache key");
  assert.equal(evaluate({headers:"Cache-Control: no-store"}, scenario.id).title, "Direct reuse is blocked");
});

test("the lost handshake example stops before the first request", async () => {
  const {widgets} = await import("./web/widgets.js");
  const {scenario, evaluate} = widgets.zoomies;
  const [, , stage, options] = scenario.fields[0];
  assert.match(evaluate({stage}).body, /GET .*has not been sent/);
  assert.equal(evaluate({stage:options[2]}).title, "Server → client");
});

// Exercise the same bundled code as the gallery, including its JSON and CJS imports.
async function tool(key) {
  const {outputFiles} = await build({
    entryPoints:[fileURLToPath(new URL("./web/"+key+".js",import.meta.url))],
    bundle:true, format:"esm", platform:"browser", write:false
  });
  const {fields,evaluate} = await import("data:text/javascript;base64,"+Buffer.from(outputFiles[0].contents).toString("base64"));
  const defaults=Object.fromEntries(fields.map(([k,,value])=>[k,value]));
  return overrides=>evaluate({...defaults,...overrides});
}

test("whitespace settings preserve the paid and unpaid receipts",async()=>{
  const run=await tool("receipt");
  assert.equal(run().title,"2 blank lines");
  for (const paid of ["Paid","Unpaid"]) {
    const clean=run({trim:"On",strip:"On",paid});
    assert.equal(clean.download,paid==="Paid"?"Order\n  Paid\nEnd":"Order\nEnd");
  }
  assert.match(run({minus:"Both sides of if"}).download,/OrderPaid/);
});
test("buffering belongs to the first delayed stage",async()=>{
  const run=await tool("stream");
  assert.deepEqual(run().bars.map(b=>b[1]),[0,2000,2000]);
  assert.deepEqual(run({threshold:200}).bars.map(b=>b[1]),[0,1000,1000]);
  assert.deepEqual(run({threshold:0,mode:"Entire body"}).bars.map(b=>b[1]),[0,0,2000]);
});
test("status and target both control a swap",async()=>{
  const run=await tool("swap");
  assert.doesNotMatch(run().body,/Use at least/);
  assert.match(run({version:"Chirp managed htmx 4"}).body,/Use at least/);
  for(const status of ["204","500"])assert.match(run({status}).title,/No swap/);
  assert.equal(run({target:"#missing"}).title,"Missing target");
  assert.doesNotMatch(run({status:"200",swap:"outerHTML"}).body,/id="errors"/);
  assert.match(run({status:"200",body:"<b>"}).body,/&lt;b&gt;/);
});
test("a table changes the dialect but the fence belongs to the list",async()=>{
  const run=await tool("compat");
  assert.match(run().body,/inside a list item/);
  assert.match(run().body,/table/);
  const out=run({source:"1. Start\n\n```js\n42\n```\n\n2. End"});
  assert.equal(out.title,"Same block outline");
  assert.match(out.body,/outside lists/);
});
test("check the MCP object root and the draft without fetching refs",async()=>{
  const run=await tool("schema");
  const check=value=>run({schema:JSON.stringify(value)});
  assert.throws(()=>check({type:"array"}),/object/);
  assert.throws(()=>check({type:"object",required:"name"}),/array/);
  assert.throws(()=>check({type:"object",properties:{a:{type:"wrong"}}}));
  assert.match(check({inputSchema:{type:"object",$ref:"https://example.org/test"}}).title,/Valid schema shape/);
  assert.match(run().body,/loud · boolean · optional/);
});
test("module lookup matches only when destination and lookup agree",async()=>{
  const run=await tool("paths");
  const base="Module directory";
  assert.match(run().title,/Different/);
  assert.match(run({base}).title,/match/);
  assert.match(run({base,dest:"data"}).title,/Different/);
  assert.match(run({base,dest:"data",lookup:"data/sample.csv"}).title,/match/);
  assert.throws(()=>run({dest:"../data"}));
});
