import Ajv2020 from "ajv/dist/2020.js";
// Only the packaged draft meta-schema is compiled. Pasted JSON is always data.
const ajv=new Ajv2020({strict:false,validateFormats:false,ownProperties:true});
const draft="https://json-schema.org/draft/2020-12/schema";
const validate=ajv.getSchema(draft);
export const fields=[["schema","MCP inputSchema or tool definition",JSON.stringify({
  type:"object",properties:{name:{type:"string"},loud:{type:"boolean",default:false}},required:["name"]
},null,2),13]];
export function evaluate({schema}) {
  const value=JSON.parse(schema);
  const data=value && Object.hasOwn(value,"inputSchema")?value.inputSchema:value;
  if(!data || Array.isArray(data) || data.type!=="object")throw Error('MCP requires an inputSchema with "type": "object" at the root.');
  if(Object.hasOwn(data,"$schema") && data.$schema!==draft)throw Error("This checker supports the JSON Schema 2020-12 dialect only.");
  const stack=[[data,0]];
  while(stack.length) {
    const [o,n]=stack.pop();
    if(n>40)throw Error("Use a smaller schema with at most 40 levels.");
    if(o && typeof o==="object")for(const v of Object.values(o))stack.push([v,n+1]);
  }
  if(!validate(data)) {
    const err=validate.errors[0];
    throw Error((err.instancePath||"/")+" "+err.message);
  }
  const props=data.properties??{}, required=data.required??[];
  const missing=required.filter(k=>!Object.hasOwn(props,k));
  const note=missing.length?"No direct property for "+missing.join(", ")+". Check spelling and any composed schemas.":"Only the input shape is checked. Test the actual call and argument values with your server.";
  return {title:"Valid schema shape · "+required.length+" required",body:Object.entries(props).map(([k,v])=>k+" · "+(v?.type??"schema")+(required.includes(k)?" · required":" · optional")).join("\n")||"No direct properties.",note};
}
