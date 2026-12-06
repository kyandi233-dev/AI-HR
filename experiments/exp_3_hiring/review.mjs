import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';

// Authored in the bundled runtime; Python supplies typed source observations.
const input=JSON.parse(await fs.readFile(process.argv[2],'utf8'));
const w=Workbook.create(),font={name:'Microsoft YaHei',size:10,color:'#243746'};
function col(n){let s='';for(;n;n=Math.floor((n-1)/26))s=String.fromCharCode(65+(n-1)%26)+s;return s;}
for(const spec of input.sheets){
  const s=w.worksheets.add(spec.name),last=spec.rows.length+5,end=col(spec.headers.length+1);
  s.showGridLines=false;
  s.getRange(`A1:${end}${last}`).format={font,verticalAlignment:'center'};
  s.getRange(`A1:A${last}`).format.columnWidth=2.5546875;
  spec.widths.forEach((width,i)=>s.getRange(`${col(i+2)}1:${col(i+2)}${last}`).format.columnWidth=width);
  s.getRange('B2').values=[[spec.title]];
  s.getRange('B2').format.font={...font,size:14,bold:true};
  s.getRange(`B2:${end}2`).format.borders={bottom:{style:'thin',color:'#CBD5E1'}};
  s.getRange(`B2:${end}2`).format.rowHeight=22;
  s.getRange('B3').values=[[spec.name]];
  if(spec.note){s.getRange('E3').values=[[spec.note]];}
  s.getRange(`B5:${end}5`).values=[spec.headers];
  s.getRange(`B5:${end}5`).format={font:{...font,bold:true},fill:'#F2F2F2',horizontalAlignment:'center',rowHeight:28,wrapText:true};
  if(spec.rows.length){
    s.getRange(`B6:${end}${last}`).values=spec.rows;
    s.getRange(`B6:${end}${last}`).format.wrapText=true;
    s.getRange(`B5:${end}${last}`).format.borders={preset:'all',style:'thin',color:'#7F7F7F'};
    spec.rows.forEach((row,i)=>{
      const lines=Math.max(1,...row.map((v,j)=>String(v??'').split('\n').reduce((n,t)=>n+Math.max(1,Math.ceil([...t].reduce((a,c)=>a+(c.charCodeAt(0)>255?2:1),0)/(spec.widths[j]-2))),0)));
      s.getRange(`B${i+6}:${end}${i+6}`).format.rowHeight=Math.max(14,lines*15+4);
    });
  }
  for(const j of spec.numeric??[])s.getRange(`${col(j+2)}6:${col(j+2)}${last}`).setNumberFormat('0.00');
  for(const link of spec.links??[])s.getRange(link.cell).format.font={...font,color:'#0563C1',underline:'single'};
  for(const row of spec.flagRows??[])s.getRange(`B${row}:${end}${row}`).format.fill='#FFF2CC';
}
w.recalculate();
console.log((await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!',options:{useRegex:true,maxResults:20},maxChars:1000})).ndjson);
await (await SpreadsheetFile.exportXlsx(w)).save(input.output);
if(input.renderDir){
  await fs.mkdir(input.renderDir,{recursive:true});
  for(const spec of input.sheets){
    const end=col(spec.headers.length+1);
    const png=await w.render({sheetName:spec.name,range:spec.preview??`A1:${end}${Math.min(12,spec.rows.length+5)}`,format:'png',scale:1});
    await fs.writeFile(path.join(input.renderDir,spec.name+'.png'),new Uint8Array(await png.arrayBuffer()));
  }
}
console.log('Exported '+input.sheets.map(s=>s.name).join(', '));
