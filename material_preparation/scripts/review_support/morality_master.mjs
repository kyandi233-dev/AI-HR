import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const d=JSON.parse(await fs.readFile(process.argv[2],'utf8'));
const w=Workbook.create(),s=w.worksheets.add('Materials');
const font={name:'Microsoft YaHei',size:10,color:'#000000'};
const last=d.rows.length+5,cols=['B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R'],widths=[18,13,22,58,58,19,12,12,12,12,14,12,12,11,40,54,20];
s.showGridLines=false;
s.getRange(`A1:R${last}`).format={font,verticalAlignment:'center'};
s.getRange(`A1:A${last}`).format.columnWidth=2.55;
cols.forEach((c,i)=>s.getRange(`${c}1:${c}${last}`).format.columnWidth=widths[i]);
s.getRange('B2').values=[[d.title]];
s.getRange('B2').format.font={...font,size:14,bold:true};
s.getRange('B2:R2').format.borders={bottom:{style:'thin',color:'#CBD5E1'}};
s.getRange('B2:R2').format.rowHeight=25;
s.getRange('B3').values=[['Materials']];
s.getRange('D3').values=[[`批次${d.run_id}；${d.rows.length}次调用；${d.model}；thinking ${d.thinking}`]];
s.getRange('H3').values=[['填写七项评分、结论和问题；评分锚点见ScoringRules，提示词说明见PromptNotes。']];
s.getRange('D3:G3').merge();
s.getRange('H3:R3').merge();
s.getRange('B3:R3').format.wrapText=true;
s.getRange('B3:R3').format.rowHeight=45;
s.getRange('K2').values=[['打开本批次提示词']];
s.getRange('K2').format.font={...font,color:'#0563C1',underline:'single'};
s.getRange('B5:R5').values=[d.headers];
s.getRange('B5:R5').format={font:{...font,bold:true},fill:'#D9E7F5',wrapText:true,horizontalAlignment:'center',rowHeight:38};
s.getRange(`B6:R${last}`).values=d.rows;
s.getRange(`B6:R${last}`).format.wrapText=true;
s.getRange(`B5:R${last}`).format.borders={preset:'all',style:'thin',color:'#7F7F7F'};
s.getRange(`E6:F${last}`).format.fill='#F2F9F1';
s.getRange(`H6:P${last}`).format.fill='#FFF2CC';
s.getRange(`R6:R${last}`).format.font={...font,color:'#0563C1',underline:'single'};
for(const col of ['H','I','J','K','L']) s.getRange(`${col}6:${col}${last}`).dataValidation={rule:{type:'list',values:['1','2','3','4','5','6','7']}};
for(const [col,values] of [['M',['0','1']],['N',['0','1','2']],['O',['0','1','2']]]) s.getRange(`${col}6:${col}${last}`).dataValidation={rule:{type:'list',values}};
function lines(v,width){return String(v??'').split('\n').reduce((total,t)=>total+Math.max(1,Math.ceil([...t].reduce((n,c)=>n+(c.charCodeAt(0)>255?2:1),0)/(width-2))),0);}
d.rows.forEach((row,i)=>{
 const n=Math.max(1,...row.map((v,j)=>lines(v,widths[j])));
 s.getRange(`B${i+6}:R${i+6}`).format.rowHeight=Math.max(68,n*14+10);
});
// A compact review table keeps its panes free, matching the existing review preference.
w.recalculate();
console.log((await w.inspect({kind:'table',range:'Materials!B5:K8',include:'values',tableMaxRows:4,tableMaxCols:10,maxChars:1500})).ndjson);
await(await SpreadsheetFile.exportXlsx(w)).save(d.output);
for(const [range,file] of [['B1:K10','overview'],[`D${Math.max(6,last-5)}:J${last}`,'tail']]){
 const png=await w.render({sheetName:s.name,range,format:'png',scale:1});
 await fs.writeFile(d.work+'/'+file+'.png',new Uint8Array(await png.arrayBuffer()));
}
