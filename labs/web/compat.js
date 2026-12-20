import MarkdownIt from "markdown-it";
import {marked} from "marked";
const md=new MarkdownIt("commonmark",{maxNesting:60});
export const fields=[["source","Markdown to compare","1. Check the answer.\n\n   ```python\n   print(42)\n   ```\n\n2. Continue.\n\nName | Value\n--- | ---\nAnswer | 42",12]];
function common(text) {
  const blocks=[];
  let items=0;
  for(const t of md.parse(text,{})) {
    if(t.type==="list_item_close") items--;
    if(t.nesting<0 || t.type==="inline")continue;
    const tag=t.type==="fence"||t.type==="code_block"?"code":t.tag;
    blocks.push("  ".repeat(items)+tag);
    if(t.type==="list_item_open")items++;
  }
  return blocks;
}
function github(tokens,depth=0) {
  const blocks=[],pad="  ".repeat(depth);
  for(const t of tokens){
    if(t.type==="space" || t.type==="def")continue;
    if(t.type==="list"){
      blocks.push(pad+(t.ordered?"ol":"ul"));
      for(const item of t.items)blocks.push(pad+"li",...github(item.tokens,depth+1));
    } else if(t.type==="blockquote"){
      blocks.push(pad+"blockquote",...github(t.tokens,depth));
    } else {
      const tag=({heading:"h"+t.depth,paragraph:"p",text:"p",html:""})[t.type]??t.type;
      blocks.push(pad+tag);
    }
  }
  return blocks;
}
export function evaluate({source}) {
  if(source.length>6000 || source.split("\n").length>300)throw Error("Try one excerpt under 6,000 characters and 300 lines.");
  if(!source.trim())throw Error("Enter a Markdown example.");
  const a=common(source), b=github(marked.lexer(source,{gfm:true}));
  const diff=Array.from({length:Math.max(a.length,b.length)},(_,i)=>i).find(i=>a[i]!==b[i]);
  const where=tree=>tree.filter(x=>x.trim()==="code").map(x=>x.startsWith(" ")?"inside a list item":"outside lists").join(", ");
  const print=(name,tree)=>name+(where(tree)?"\nCode: "+where(tree):"")+"\n"+tree.join("\n");
  return {title:diff==null?"Same block outline":"First difference at block "+(diff+1),
    body:print("markdown-it · CommonMark",a)+"\n\n"+print("Marked · GFM mode",b),
    note:diff==null?"Matching outlines can still differ in inline text and formatting.":"Compare "+(a[diff]?.trim()||"end")+" with "+(b[diff]?.trim()||"end")+". Check extensions and indentation before editing the content."};
}
