import {parse} from "nunjucks/src/parser.js";
export const fields=[["source","Jinja template","{{ user.name }}\n{% for book in books %}\n  {{ book.title }}\n{% endfor %}",8]];
export function evaluate({source}) {
  const inputs=new Set(), locals=new Set();
  function bind(node,scope) {
    if(node.typename!=="Symbol")throw Error("Use a single name for the loop or assignment.");
    scope.add(node.value);
    locals.add(node.value);
  }
  function walk(n,scope){
    if(!n)return;
    if(Array.isArray(n)){for(const child of n)walk(child,scope);return;}
    const type=n.typename;
    if(!type)return;
    if(type==="Symbol"){if(!scope.has(n.value))inputs.add(n.value);return;}
    if(type==="Filter"){walk(n.args,scope);return;}
    if(type==="For"){
      walk(n.arr,scope);
      const inner=new Set(scope);
      inner.add("loop");
      bind(n.name,inner);
      walk(n.body,inner);
      walk(n.else_,scope);
      return;
    }
    if(type==="Set"){
      walk(n.value,scope);
      for(const name of n.targets)bind(name,scope);
      return;
    }
    if(["Include","Import","FromImport","Macro","Block","Extends","CallExtension","Is","FunCall","Switch","Caller"].includes(type))
      throw Error("This expression needs a full template environment. Try the Python example.");
    for(const key of n.fields)walk(n[key],scope);
  }
  walk(parse(source),new Set());
  return {title:inputs.size+" possible input(s)",body:"Caller\n"+([...inputs].sort().join("\n")||"—")+"\n\nLocal names\n"+([...locals].sort().join("\n")||"—"),
    note:"Only top-level names are listed. Check defaults and conditional assignments in your full template."};
}
