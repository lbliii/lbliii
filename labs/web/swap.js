export const fields = [
  ["version","Response policy","htmx 2 defaults",["htmx 2 defaults","Chirp managed htmx 4"]],
  ["status","HTML response","422",["200","204","422","500"]],
  ["target","hx-target","#errors",["#errors","#form","#missing"]],
  ["swap","hx-swap","innerHTML",["innerHTML","outerHTML","none"]],
  ["body","Response text","Use at least three characters",3]
];
function snapshot(target,swap,body) {
  const msg=body.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
  const bare=swap==="outerHTML";
  if (target==="#form") return bare?msg:'<form id="form">'+msg+'</form>';
  return '<form id="form">\n  <input name="title">\n  '+(bare?msg:'<div id="errors">'+msg+'</div>')+'\n</form>';
}
export function evaluate({version,status,target,swap,body}) {
  const noTarget=target==="#missing";
  const allow=status==="200" || (status==="422" && version==="Chirp managed htmx 4");
  const changed=!noTarget && allow && swap!=="none";
  const title=noTarget?"Missing target":!allow?"No swap for "+status:swap==="none"?"Swap disabled":"Updated "+target;
  const note=noTarget?"The selector fails before a request can use this target.":!allow?
    (status==="422"?"Try the managed htmx 4 policy with the same body.":status==="204"?"204 has no response body.":"Both policies skip this server error by default."):
    swap==="none"?"No main swap requested.":target==="#form"?"Replacing the form contents removes the input.":swap==="outerHTML"?"The next request loses its target. Keep the wrapper with innerHTML.":"The input and live target survive.";
  return {title,body:"After this action\n"+(changed?snapshot(target,swap,body):snapshot("#errors","innerHTML","")),note};
}
