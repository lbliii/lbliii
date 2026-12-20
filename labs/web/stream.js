export const fields = [
  ["gap","Chunk interval (ms)",1000,1],
  ["size","Bytes per chunk",100,1],
  ["threshold","Proxy threshold (bytes, 0 disables buffering)",400],
  ["mode","Client reads","As chunks arrive",["As chunks arrive","Entire body"]]
];
export function evaluate({gap,size,threshold,mode}) {
  const app=[0,gap,2*gap], proxy=[];
  let pending=0;
  for (const t of app) {
    pending++;
    if (pending*size>=threshold || t===app[2]) {
      proxy.push(...Array(pending).fill(t));
      pending=0;
    }
  }
  const client=mode==="Entire body"?app.map(()=>app[2]):proxy;
  const stages=[["App",app],["Proxy",proxy],["Client",client]];
  return {
    title:proxy[0]>0?"Proxy holds the first chunk":client[0]>0?"Client waits for the body":"Chunks arrive separately",
    bars:stages.map(([k,t])=>[k+" · first visible at "+t[0]+" ms",t[0],app[2]]),
    body:"Visibility by chunk (ms)\n"+stages.map(([k,t])=>k.padEnd(8)+t.join("  →  ")).join("\n"),
    note:"The last chunk closes the response and flushes any remaining bytes. Compare curl -N directly and through the proxy."
  };
}
