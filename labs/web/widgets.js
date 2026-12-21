const trace = [
  ["Client → server", "Start handshake", [1200]],
  ["Server → client", "Handshake response", [51,172,575,61,34]],
  ["Client → server", "Handshake continues", [83,38,38]],
  ["Server → client", "Handshake complete", [38,38]],
  ["Client → server", "GET /hello received", [38,76]],
  ["Server → client", "HTTP/3 200 · Hello from Zoomies!", [38,65]],
  ["Client → server", "Client closes the connection", [41,38]]
];

export const widgets = {
  pounce: {
    fields: [
      ["max","Database limit",100,1], ["reserve","Reserved slots",20],
      ["live","Live replicas",2,1], ["surge","Extra replicas",1],
      ["workers","Workers per replica",3,1], ["size","Pool size",5],
      ["overflow","Max overflow",5,-1],
      ["layout","Pool layout","One per worker",["One per worker","Shared within replica"]]
    ],
    evaluate({max,reserve,live,surge,workers,size,overflow,layout}) {
      if (reserve>max) throw Error("Reserved slots exceed the database limit.");
      if (size===0 || overflow===-1) return {title:"No finite ceiling",body:"QueuePool has no fixed maximum with pool_size=0 or max_overflow=-1."};
      const shared=layout.startsWith("Shared"), per=size+overflow, budget=max-reserve;
      const pools=shared?1:workers;
      const normal=live*pools*per, peak=(live+surge)*pools*per;
      if (!Number.isSafeInteger(peak)) throw Error("Use smaller counts for an exact result.");
      const delta=budget-peak, top=Math.max(budget, peak);
      const cap=Math.floor(budget/((live+surge)*per));
      return {title:delta<0 ? -delta+" slots over budget" : delta+" slots left at peak",
        bars:[["Steady · "+normal,normal,top],["Peak · "+peak,peak,top],["Available · "+budget,budget,top]],
        body:(live+surge)+" replicas × "+pools+" pools × "+per+" slots = "+peak,
        note:shared ? "Changing the thread count leaves this single shared pool unchanged." :
          "At most "+cap+" workers per replica fit this pool budget at peak."};
    }
  },
  chirp:{
    scenario:{
      id:"history-restore",
      fields:[["headers","Response headers","Content-Type: text/html\nCache-Control: public, max-age=60\nVary: Accept-Encoding, HX-Request",7]]
    },
    fields:[["headers","Fragment response headers","Content-Type: text/html\nCache-Control: public, max-age=60\nVary: Accept-Encoding",7]],
    evaluate({headers}, scenario) {
      const values = name => headers.split(/\r?\n/).filter(l => l.split(":")[0].trim().toLowerCase() === name)
        .flatMap(l => l.slice(l.indexOf(":")+1).toLowerCase().split(",").map(s=>s.trim()));
      const vary=values("vary"), cache=values("cache-control");
      if(!headers.includes(":")) throw Error("Enter one response header per line.");
      const varied=vary.includes("hx-request");
      const blocked=cache.includes("no-store") || vary.includes("*");
      const revalidate=cache.includes("no-cache");
      if (scenario==="history-restore") {
        const separate=vary.includes("hx-history-restore-request");
        return {
          title:blocked?"Direct reuse is blocked":separate?"Restore has a separate cache key":
            revalidate?"Revalidate before restoring":"Back can reuse the list",
          body:"List update    HX-Request: true\nBack request   HX-Request: true\n               HX-History-Restore-Request: true\n\nVary           "+(vary.join(", ")||"absent"),
          note:blocked?"Check that the response reaches the origin.":separate?
            "Verify Vary on both responses and confirm the origin sends a full page for Back. Keep HX-Request in Vary to separate ordinary visits too.":
            "These requests differ only in the restore header. Include it in Vary on both responses or bypass caching. Check the actual headers your htmx version sends."
        };
      }
      return {title:blocked?"Direct reuse is blocked":varied?"Separate cache variants":revalidate?"Revalidation required":"A fragment can replace the page",
        body:"Full page   HX-Request absent\nFragment    HX-Request: true\n\nVary        "+(vary.join(", ")||"absent"),
        note:[cache.includes("private")?"Private responses belong in a private cache.":"",
          blocked?"Check intermediary overrides.":varied?"Verify that both responses set Vary and the proxy honors it.":
          "If the route varies by HX-Request, add it to Vary on both responses. Keep existing fields.",
          revalidate?"Check validators for each variant.":""].filter(Boolean).join(" ")};
    }
  },
  "milo-cli":{
    fields:[["signature","Function signature","def greet(name: str, loud: bool = False) -> str:",5]],
    evaluate({signature}) {
      const m=signature.trim().match(/^def\s+([A-Za-z_]\w*)\s*\(([^()]*)\)\s*(?:->\s*\w+\s*)?:?$/);
      if(!m) throw Error("Enter a single def signature without a function body.");
      const properties=Object.create(null), required=[];
      const types={str:"string",int:"integer",float:"number",bool:"boolean"};
      for (const item of m[2].trim()?m[2].split(","):[]) {
        const p=item.trim().match(/^([A-Za-z_]\w*)\s*:\s*(str|int|float|bool)(?:\s*=\s*(True|False|-?\d+(?:\.\d+)?|"(?:[^"\\]|\\.)*"))?$/);
        if(!p) throw Error("Use str, int, float or bool. Keep defaults simple and use double quotes for strings without commas.");
        const [,key,t,val]=p;
        if(Object.hasOwn(properties,key)) throw Error("Duplicate parameter "+key);
        const prop=properties[key]={type:types[t]};
        if(val===undefined) required.push(key);
        else {
          const v=JSON.parse(/^(True|False)$/.test(val)?val.toLowerCase():val);
          if(t==="int" ? !Number.isSafeInteger(v) : typeof v!==prop.type || (t==="float"&&!Number.isFinite(v))) throw Error("Check the default for "+key);
          prop.default=v;
        }
      }
      const body=JSON.stringify({name:m[1],inputSchema:{type:"object",properties,required}},null,2);
      return {title:required.length+" required · "+(Object.keys(properties).length-required.length)+" optional",body,download:body};
    }
  },
  zoomies:{
    scenario:{
      id:"lost-handshake",
      fields:[["stage","Transfer", "Reply lost", ["Reply lost",...trace.map((t,i)=>(i+1)+" · "+t[1])]]]
    },
    fields:[["stage","Transfer", "5 · GET /hello received",trace.map((t,i)=>(i+1)+" · "+t[1])]],
    evaluate({stage}) {
      if (stage==="Reply lost") return {
        title:"Client waiting for the handshake",
        body:"✓ Server received the client’s first datagram\n× Server reply dropped\n  GET /hello has not been sent",
        note:"Simulated loss before step 2. The client needs a reply to continue. Select step 2 to deliver it, then follow the remaining transfers."
      };
      const i=parseInt(stage,10)-1,[direction,event,sizes]=trace[i];
      const path=trace.map((row,j)=>(j===i?"→ ":j<i?"✓ ":"  ")+row[1]).join("\n");
      return {title:direction,body:path,note:sizes.length+" datagram(s) · "+sizes.join(" + ")+" bytes. "+
        (i===4?"The server saw the request. Select step 6 to deliver its reply.":event)};
    }
  },
  perch:{
    fields:[["paths","PyInstaller data arguments","--add-data \"/project/sample.csv:.\"\n--add-data \"/project/logo.png:images\"",5],
      ["expected","Expected bundle path","sample.csv","short"]],
    evaluate({paths,expected}) {
      const files=[];
      if(!expected.trim()) throw Error("Enter an expected path relative to the data root.");
      for (const raw of paths.replace(/--add-data\s*\n/g,"--add-data ").split("\n")) {
        if(!raw.trim()) continue;
        const parts=raw.trim().replace(/^--add-data(?:=|\s+)/,"").replace(/^(['"])(.*)\1$/,"$2").split(":");
        if(parts.length!==2 || !parts[0] || !parts[1] || parts[0].endsWith("/") || /[*?]/.test(parts[0]) || parts[1].startsWith("/") || parts[1].split("/").includes("..")) throw Error("Use one source:destination per line, with a relative destination.");
        const name=parts[0].split("/").pop();
        files.push([...parts[1].split("/").filter(part=>part&&part!=="."),name].join("/"));
      }
      if(!files.length) throw Error("Enter at least one explicit data file.");
      const count=files.filter(f=>f===expected.trim().replace(/^\.\//,"")).length;
      return {title:count>1?"Conflicting destinations":count?"File mapped to expected path":"No matching bundle path",body:files.join("\n"),note:"Compare these paths with the location your application opens."};
    }
  }
};
