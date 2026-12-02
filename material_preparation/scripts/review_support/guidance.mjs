import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';

const input=JSON.parse(await fs.readFile(process.argv[2],'utf8'));
const w=Workbook.create();
const font={name:'Microsoft YaHei',size:10,color:'#243746'};
for(const spec of input.sheets){
  const s=w.worksheets.add(spec.name),last=spec.rows.length+5;
  s.showGridLines=false;
  const end=String.fromCharCode(65+spec.headers.length);
  s.getRange(`A1:${end}${last}`).format={font,verticalAlignment:'center'};
  s.getRange(`A1:A${last}`).format.columnWidth=2.5546875;
  spec.widths.forEach((width,i)=>s.getRange(`${String.fromCharCode(66+i)}1:${String.fromCharCode(66+i)}${last}`).format.columnWidth=width);
  s.getRange('B2').values=[[spec.title]];
  s.getRange('B2').format.font={...font,size:14,bold:true};
  s.getRange(`B2:${end}2`).format.borders={bottom:{style:'thin',color:'#CBD5E1'}};
  s.getRange(`B2:${end}2`).format.rowHeight=22;
  s.getRange('B3').values=[[spec.name]];
  s.getRange(`B5:${end}5`).values=[spec.headers];
  s.getRange(`B5:${end}5`).format={font:{...font,bold:true},fill:'#F2F2F2',horizontalAlignment:'center',rowHeight:24};
  s.getRange(`B6:${end}${last}`).values=spec.rows;
  s.getRange(`B6:${end}${last}`).format.wrapText=true;
  s.getRange(`B5:${end}${last}`).format.borders={preset:'all',style:'thin',color:'#7F7F7F'};
  spec.rows.forEach((row,i)=>{
    const lines=Math.max(1,...row.map((v,j)=>String(v??'').split('\n').reduce((n,t)=>n+Math.max(1,Math.ceil([...t].reduce((a,c)=>a+(c.charCodeAt(0)>255?2:1),0)/(spec.widths[j]-2))),0)));
    s.getRange(`B${i+6}:${end}${i+6}`).format.rowHeight=Math.max(30,lines*16+10);
  });
  for(const link of spec.links??[])s.getRange(link.cell).format.font={...font,color:'#0563C1',underline:'single'};
  // Compact explanation sheets do not need frozen panes.
}
w.recalculate();
await (await SpreadsheetFile.exportXlsx(w)).save(input.output);
for(const spec of input.sheets){
  const end=String.fromCharCode(65+spec.headers.length);
  const png=await w.render({sheetName:spec.name,range:`A1:${end}${spec.rows.length+5}`,format:'png',scale:1});
  await fs.writeFile(path.join(path.dirname(input.output),spec.name+'.png'),new Uint8Array(await png.arrayBuffer()));
}
console.log('Authored guidance sheets: '+input.sheets.map(x=>x.name).join(', '));
