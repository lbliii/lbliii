import {parseFragment} from "parse5";
import {computeAccessibleName} from "dom-accessibility-api";
export const fields=[["before","Before",'<button aria-label="Read field log">Read</button>',3],["after","After",'<button aria-label="Read journal">Read</button>',3]];
export const scenario={
  id:"duplicate-links",
  fields:[
    ["before","Header link",'<a href="/journal">Read</a>',3],
    ["after","Footer link",'<a href="/archive">Read</a>',3]
  ]
};
function name(source) {
  // Parse as data. Never insert pasted HTML, URLs, styles or event handlers.
  const parent=document.createElement("div");
  function add(node,dest) {
    if(node.nodeName==="#text"){dest.append(node.value);return;}
    if(!["a","button","span","strong","em","div","p","small"].includes(node.tagName))
      throw Error("Use one button or link with text and simple label elements.");
    const el=document.createElement(node.tagName);
    for(const {name,value} of node.attrs){
      if(["aria-label","aria-labelledby","aria-hidden","id","title","hidden"].includes(name))el.setAttribute(name,value);
      if(name==="href" && node.tagName==="a")el.setAttribute("href","#");
    }
    dest.append(el);
    for(const child of node.childNodes)add(child,el);
  }
  for(const child of parseFragment(source).childNodes)add(child,parent);
  const controls=parent.querySelectorAll("button,a[href]");
  if(controls.length!==1)throw Error("Enter one button or one link with an href.");
  // A temporary shadow root keeps ID references local to this sample.
  const host=document.createElement("div");
  host.style.cssText="position:absolute;left:-99999px;top:0;pointer-events:none";
  host.attachShadow({mode:"open"}).append(parent);
  document.body.append(host);
  try {return computeAccessibleName(controls[0]);}
  finally{host.remove();}
}
export function evaluate({before,after}, active){
  const a=name(before),b=name(after);
  if(active===scenario.id) return {
    title:!a||!b?"Missing accessible name":a===b?"Two links share one name":"Distinct accessible names",
    body:"Header   "+(a||"(empty)")+"\nFooter   "+(b||"(empty)"),
    note:a===b?'Try aria-label="Read journal" on the header link. To test only that link, scope the locator to the banner.':"Check that the names describe the destinations. The comparison uses one link per field."
  };
  return {title:!b?"Missing accessible name":a===b?"Same accessible name":"Accessible name changed",
    body:"Before   "+(a||"(empty)")+"\nAfter    "+(b||"(empty)"),note:"Compare names and confirm the control still performs the same action."};
}
