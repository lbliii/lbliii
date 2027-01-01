import {build} from "esbuild";
import {readFileSync,writeFileSync,readdirSync,mkdirSync} from "node:fs";
const outdir=process.argv[2];
if (!outdir) throw Error("Pass the export directory.");
mkdirSync(outdir,{recursive:true});
// file: previews cannot import the normal split ES modules.
const offline = process.argv.includes("--offline");
const buildResult=await build({
  entryPoints:["web/main.js"], outdir, bundle:true, format:offline ? "iife" : "esm",splitting:!offline,
  minify:true,target:"es2022",metafile:true,chunkNames:"module-[hash]"
});
const deps = new Set(Object.keys(buildResult.metafile.inputs).filter(file=>file.startsWith("node_modules/")).map(file=>file.split("/")[1]));
const licenses=[];
for (const name of [...deps].sort()) {
  const root="node_modules/"+name;
  const file=readdirSync(root).find(f=>/^licen[cs]e(-MIT)?(\..*)?$/i.test(f));
  if (!file) throw Error("Missing license: "+name);
  licenses.push(name+"\n"+readFileSync(root+"/"+file,"utf8"));
}
writeFileSync(outdir+"/licenses.txt",licenses.join("\n\n"));
