import results from "./receipts.json" with {type:"json"};
const toggle = ["Off", "On"];
export const fields = [
  ["paid","Receipt","Paid",["Paid","Unpaid"]],
  ["trim","trim_blocks","Off",toggle],
  ["strip","lstrip_blocks","Off",toggle],
  ["minus","Local whitespace control","None",["None","Trim before if","Trim after if","Both sides of if"]]
];
const visible = text => text.replaceAll(" ","·").replaceAll("\n","↵\n");
export function evaluate({paid,trim,strip,minus}) {
  const row = results.find(x => x.paid===paid && x.trim===trim && x.strip===strip && x.minus===minus);
  const blanks = row.out.split("\n").filter(s=>!s.trim()).length;
  return {
    title:blanks+" blank "+(blanks===1?"line":"lines"),
    body:"Template\n"+row.source+"\n\nJinja2 output\n"+visible(row.out)+"\n\nKida example\n"+visible(row.reference),
    note:"· marks a space and ↵ ends a line. "+(row.out===row.reference?"The receipts match.":"Compare where the newline after Order went. Try both global settings with no local trim."),
    download:row.out
  };
}
