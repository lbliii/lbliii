import {parseDocument} from "yaml";
export const fields=[["source","Markdown or YAML header","---\ntitle: Trail map\ntags: [guide, maps]\ndraft: \"false\"\n---\n\n# Trail map",9]];
export function evaluate({source}) {
  const lines=source.replace(/\r/g,"").trim().split("\n");
  if(lines[0].trim()==="---"){
    const end=lines.findIndex((v,i)=>i>0 && /^---\s*$/.test(v));
    if(end===-1) throw Error("Close the frontmatter with a second --- line.");
    source=lines.slice(1,end).join("\n");
  }
  const doc=parseDocument(source,{uniqueKeys:true});
  if(doc.errors.length || doc.warnings.length) throw [...doc.errors,...doc.warnings][0];
  const obj=doc.toJS({maxAliasCount:0});
  if(!obj || Array.isArray(obj) || typeof obj!=="object") throw Error("Use a mapping of field names to values.");
  const notes=[];
  if(typeof obj.title!=="string"||!obj.title.trim())notes.push("Add a nonempty title.");
  if("draft" in obj && typeof obj.draft!=="boolean")notes.push("draft needs a boolean. Remove quotes from true or false.");
  if("tags" in obj && (!Array.isArray(obj.tags)||obj.tags.some(t=>typeof t!=="string"))) notes.push("Write tags as a list of strings.");
  return {title:notes.length?"Review "+notes.length+" field(s)":"Header matches this profile",
    body:notes.join("\n")+"\n"+Object.entries(obj).map(([k,v])=>k+" → "+(Array.isArray(v)?"list":v===null?"null":typeof v)).join("\n"),
    note:obj.draft===true?"This page is marked as a draft.":""};
}
