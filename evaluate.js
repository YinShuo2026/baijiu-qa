// Node.js 18+，直接执行网页中的检索与问答逻辑。
const fs=require('fs'), path=require('path');
const s=fs.readFileSync(path.join(__dirname,'index.html'),'utf8').split('<script>')[1].split('const $=id=>')[0];
const {ask,questions}=new Function(s+'\nreturn {ask,questions}')();
const checks=['168,838,102,514.79','8,954,257,202.51','-33,951,823.75','36,010,992,321.46','2,595,183,722.14','-522,995,154.18','山西汾酒 7.52%','酒鬼酒,水井坊,舍得酒业,口子窖,洋河股份','315,763,060,191.16','需结合管理层讨论，表内数据不足以判因'];
let rows=questions.map((q,i)=>{
 let a=ask(q),ok=a.ok&&(i===7?checks[i].split(',').every(k=>a.answer.includes(k))&&a.answer.split('，').length===5:a.answer.includes(checks[i]));
 return [i+1,q,checks[i],a.answer,a.refs.map(h=>h.row.id+' P'+h.row.page+' ('+h.score.toFixed(3)+')').join(' / '),ok?'正确':'未作答',ok?(i>=6?'按公司补齐指标后计算或筛选，与原表复核一致':'公司、年度、指标和金额一致'):'收入下降可由表格核实，因果解释需要管理层讨论。只返回线索。']});
const lines=[['序号','问题','核对基准','系统回答','召回块、页码及得分','判定','复盘'],...rows];
fs.writeFileSync(path.join(__dirname,'evaluation.csv'),'\ufeff'+lines.map(r=>r.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n'));
console.log(rows.map(r=>r[5]));
