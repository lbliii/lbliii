import samples from "./samples.json";
export const fields=[
  ["language","Language","python",Object.keys(samples)],
  ["style","Class names","Rosettes",["Rosettes","Pygments"]],
  ["paper","Palette","Midnight",["Midnight","Paper"]]
];
export function evaluate({language,style,paper}) {
  const html=samples[language][style],dark=paper==="Midnight";
  const wrapper=style==="Rosettes"?".rosettes":".highlight";
  const colors=dark?["#132335","#e9f1f6","#f4b781","#9fdfca","#e8baf9"]:["#fff9ec","#25241f","#9c3812","#136460","#683580"];
  const rules=[[wrapper+" pre","background:"+colors[0]+";color:"+colors[1]+";padding:1em;overflow:auto"]];
  const groups=style==="Rosettes"?[["syntax-control","syntax-declaration"],["syntax-function","syntax-number"],["syntax-operator"]]:[["k","kd","kt"],["nb","nf","mi","m"],["o"]];
  groups.forEach((tags,i)=>rules.push([tags.map(tag=>wrapper+" ."+tag).join(", "),"color:"+colors[i+2]]));
  const css=rules.map(([selector,styles])=>selector+" { "+styles+"; }").join("\n");
  const preview=document.createElement("div");
  const shadow=preview.attachShadow({mode:"open"});
  // Only checked-in Rosettes output is used here.
  shadow.innerHTML="<style>"+css+"</style>"+html;
  return {title:wrapper+" · "+language,preview,body:css,note:"Copy result includes the fragment and its stylesheet.",download:"<style>\n"+css+"\n</style>\n"+html};
}
