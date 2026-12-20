export const fields = [
  ["file","Data file name","sample.csv","short"],
  ["dest","Bundle destination",".","short"],
  ["lookup","Code reads","sample.csv","short"],
  ["base","Resolve relative to","Working directory",["Working directory","Module directory","Executable directory"]],
  ["cwd","Working directory","/Users/ada","short"]
];
function clean(s) {
  const parts=[];
  for(const v of s.split("/")){
    if(v==="..")parts.pop();
    else if(v!=="" && v!==".")parts.push(v);
  }
  return "/"+parts.join("/");
}
export function evaluate({file,dest,lookup,base,cwd}) {
  if(!file || file.includes("/") || [".",".."].includes(file) || !dest || dest.startsWith("/") || dest.split("/").includes("..") ||
      !lookup || !cwd.startsWith("/") || lookup.startsWith("/"))throw Error("Use a file name, a destination inside the bundle, a relative lookup and an absolute working directory.");
  const root="/Applications/Report.app/Contents";
  const data=root+"/Frameworks";
  const actual=clean(data+"/"+dest+"/"+file);
  const asked=clean((base==="Module directory"?data:base==="Working directory"?cwd:root+"/MacOS")+"/"+lookup);
  return {
    title:actual===asked?"Resource paths match":"Different resource paths",
    body:"--add-data "+JSON.stringify(file+":"+dest)+"\n\nPackaged at\n"+actual+"\n\nOpened at\n"+asked+"\n\nModule-relative lookup\nPath(__file__).resolve().parent / "+JSON.stringify(clean(dest+"/"+file).slice(1)),
    note:"One example macOS bundle layout. Check the actual __file__ and symlinks in your build. Matching a path cannot confirm that the file was packaged."
  };
}
