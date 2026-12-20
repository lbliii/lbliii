import MarkdownIt from "markdown-it";
const md=new MarkdownIt("commonmark");
export const fields=[["source","Markdown","# Handbook\n\n```sh\n# Install\n```\n\n## Run",10]];
export function evaluate({source}) {
  const tree=[],headings=[];
  function show(tokens,level=0) {
    for(const [i,t] of tokens.entries()){
      if(t.nesting<0){level--;continue;}
      if(t.type==="heading_open")headings.push(t.tag+"  "+tokens[i+1].content);
      const label=t.type.replace(/_open$/,"")+(t.tag?" <"+t.tag+">":"");
      const range=t.map?" L"+(t.map[0]+1)+(t.map[1]>t.map[0]+1?"–"+t.map[1]:""):"";
      tree.push("  ".repeat(level)+label+range+(t.content&&!t.children?" "+JSON.stringify(t.content.slice(0,90)):""));
      if(t.children)show(t.children,level+1);
      level+=t.nesting;
    }
  }
  show(md.parse(source,{}));
  return {title:headings.length+" heading(s)",body:headings.join("\n")+"\n\n"+tree.join("\n"),note:"L marks the source line. Indentation shows nesting."};
}
