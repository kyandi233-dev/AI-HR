import fs from 'node:fs/promises';
import path from 'node:path';
import {FileBlob, SpreadsheetFile} from '@oai/artifact-tool';

const [inputPath] = process.argv.slice(2);
const input = JSON.parse(await fs.readFile(inputPath, 'utf8'));
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(input.source));
const comparison = workbook.worksheets.getItem('CARE筛修前后对照');
const review = workbook.worksheets.getItem('CARE二轮快速复核表');
await fs.mkdir(input.work, {recursive: true});
for (const [sheetName, range, label] of [
  ['CARE筛修前后对照', 'O4:T8', 'before_comparison'],
  ['CARE二轮快速复核表', 'A4:E8', 'before_review'],
]) {
  const image = await workbook.render({sheetName, range, scale: 1, format: 'png'});
  await fs.writeFile(path.join(input.work, label + '.png'), new Uint8Array(await image.arrayBuffer()));
}
// The separate prepare mode makes visual inspection happen before any edits.
if (input.mode === 'prepare') process.exit(0);

comparison.getRange('A1').values = [['关怀/伤害（CARE）筛修前后对照（批次20261202_010，共34条）']];
comparison.getRange('A3').values = [['负性保留负性判断参照，中性沿用005活动概括；字数差≤5。一轮评分对应原稿。']];
comparison.getRange('A3:T3').format.font = {name: 'Microsoft YaHei', size: 10, color: '#526777'};
comparison.getRange('A3:T3').format.rowHeight = 22;
review.getRange('A1').values = [['CARE 二轮快速复核表（批次20261202_010）']];
review.getRange('A3').values = [['负性保留参照特征；中性无需强调这些特征；字数差≤5。填写的是本次修订稿评分。']];
review.getRange('A3:O3').format.font = {name: 'Microsoft YaHei', size: 10, color: '#526777'};
review.getRange('A3:O3').format.rowHeight = 22;
const compIds = comparison.getRange('A5:A38').values.flat();
const reviewIds = review.getRange('A5:A38').values.flat();
for (const record of input.records) {
  const compRow = compIds.indexOf(record.pair_id) + 5;
  const reviewRow = reviewIds.indexOf(record.pair_id) + 5;
  if (compRow < 5 || reviewRow < 5) throw new Error('材料编号不匹配：' + record.pair_id);
  comparison.getRange(`O${compRow}`).values = [[record.revision_advice]];
  comparison.getRange(`Q${compRow}`).values = [[record.negative]];
  comparison.getRange(`S${compRow}`).values = [[record.neutral]];
  comparison.getRange(`T${compRow}`).values = [[`${record.neg_chars}/${record.neu_chars} (差${record.char_diff}；汉字差${record.han_char_diff})`]];
  review.getRange(`D${reviewRow}:E${reviewRow}`).values = [[record.negative, record.neutral]];
}
workbook.recalculate();
const check = await workbook.inspect({kind: 'region', sheetId: 'CARE二轮快速复核表', range: 'A4:E7', maxChars: 2200});
console.log(check.ndjson);
const errors = await workbook.inspect({kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?', options: {useRegex: true, maxResults: 20}, maxChars: 600});
console.log(errors.ndjson);
await (await SpreadsheetFile.exportXlsx(workbook)).save(input.output);
for (const [sheetName, range, label] of [
  ['CARE筛修前后对照', 'O4:T8', 'after_comparison'],
  ['CARE二轮快速复核表', 'A1:E8', 'after_review'],
]) {
  const image = await workbook.render({sheetName, range, scale: 1, format: 'png'});
  await fs.writeFile(path.join(input.work, label + '.png'), new Uint8Array(await image.arrayBuffer()));
}
