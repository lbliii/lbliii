import MarkdownIt from "markdown-it";
const md=new MarkdownIt("commonmark");
export const fields=[["base","Public file URL","https://example.org/llms.txt","short"],["source","llms.txt","# Field manual Documentation\n\n> A short handbook\n\n## Mount indexes\n\n- [Handbook](/llms/manual.txt)",9]];
export function evaluate({source,base}) {
  const root=new URL(base);
  if(!/^https?:$/.test(root.protocol))throw Error("Use an HTTP or HTTPS file URL.");
  const tokens=md.parse(source,{}), notes=[], links=new Set();
  const heads=tokens.filter(t=>t.type==="heading_open");
  if(tokens[0]?.tag!=="h1"||heads.filter(t=>t.tag==="h1").length!==1||!tokens[1]?.content.trim())notes.push("Start with one H1 project name.");
  if(!tokens.some(t=>t.type==="blockquote_open"))notes.push("Consider a short quoted summary.");
  if(!heads.some(t=>t.tag==="h2"))notes.push("Group destinations under an H2 section.");
  for(const t of tokens)for(const child of t.children||[])if(child.type==="link_open"){
    const href=child.attrGet("href");
    if(!href){notes.push("Empty link destination.");continue;}
    try{
      const url=new URL(href,root);
      if(!/^https?:$/.test(url.protocol))throw Error();
      if(links.has(url.href))notes.push("Duplicate destination: "+url.href);
      links.add(url.href);
    } catch {notes.push("Review link: "+href);}
  }
  if(!links.size)notes.push("Add a Markdown link to documentation.");
  return {title:links.size+" distinct web link(s)",body:[...notes,...links].join("\n"),note:notes.length?"Review the suggestions above.":"The basic outline is present. Check these destinations separately."};
}
