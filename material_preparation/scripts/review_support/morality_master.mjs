import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const d=JSON.parse(await fs.readFile(process.argv[2],'utf8'));
const w=Workbook.create(),s=w.worksheets.add('Materials');
const font={name:'Microsoft YaHei',size:10,color:'#000000'};
const last=d.rows.length+5,cols=['B','C','D','E','F','G','H','I','J','K'],widths=[18,13,22,58,58,19,11,40,54,20];
s.showGridLines=false;
s.getRange(`A1:K${last}`).format={font,verticalAlignment:'center'};
s.getRange(`A1:A${last}`).format.columnWidth=2.55;
cols.forEach((c,i)=>s.getRange(`${c}1:${c}${last}`).format.columnWidth=widths[i]);
s.getRange('B2').values=[[d.title]];
s.getRange('B2').format.font={...font,size:14,bold:true};
s.getRange('B2:K2').format.borders={bottom:{style:'thin',color:'#CBD5E1'}};
s.getRange('B2:K2').format.rowHeight=25;
s.getRange('B3').values=[['Materials']];
s.getRange('D3').values=[[`批次${d.run_id}；${d.rows.length}次调用；${d.model}；thinking ${d.thinking}`]];
s.getRange('H3').values=[['只填结论和问题：1可用，0不用，2需修改。正文为模型原始输出。']];
s.getRange('K2').values=[['打开本批次提示词']];
s.getRange('K2').format.font={...font,color:'#0563C1',underline:'single'};
s.getRange('B5:K5').values=[d.headers];
s.getRange('B5:K5').format={font:{...font,bold:true},fill:'#D9E7F5',wrapText:true,horizontalAlignment:'center',rowHeight:30};
s.getRange(`B6:K${last}`).values=d.rows;
s.getRange(`B6:K${last}`).format.wrapText=true;
s.getRange(`B5:K${last}`).format.borders={preset:'all',style:'thin',color:'#7F7F7F'};
s.getRange(`E6:F${last}`).format.fill='#F2F9F1';
s.getRange(`H6:I${last}`).format.fill='#FFF2CC';
s.getRange(`K6:K${last}`).format.font={...font,color:'#0563C1',underline:'single'};
s.getRange(`H6:H${last}`).dataValidation={rule:{type:'list',values:['0','1','2']}};
function lines(v,width){return String(v??'').split('\n').reduce((total,t)=>total+Math.max(1,Math.ceil([...t].reduce((n,c)=>n+(c.charCodeAt(0)>255?2:1),0)/(width-2))),0);}
d.rows.forEach((row,i)=>{
 const n=Math.max(1,...row.map((v,j)=>lines(v,widths[j])));
 s.getRange(`B${i+6}:K${i+6}`).format.rowHeight=Math.max(68,n*14+10);
});
// A compact review table keeps its panes free, matching the existing review preference.
w.recalculate();
console.log((await w.inspect({kind:'table',range:'Materials!B5:K8',include:'values',tableMaxRows:4,tableMaxCols:10,maxChars:1500})).ndjson);
await(await SpreadsheetFile.exportXlsx(w)).save(d.output);
for(const [range,file] of [['B1:K10','overview'],[`D${Math.max(6,last-5)}:J${last}`,'tail']]){
 const png=await w.render({sheetName:s.name,range,format:'png',scale:1});
 await fs.writeFile(d.work+'/'+file+'.png',new Uint8Array(await png.arrayBuffer()));
}
