"""Maintain the paired occupation review layout without rebuilding user-edited cells.

The comparison moves as its own table. Overall ratings are independently packed
into B:G, with the issue field spanning H:J. This prevents a whole-column move
from introducing a hole into the smaller table below it.
"""
import argparse
from copy import deepcopy
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as E
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter, range_boundaries, coordinate_to_tuple
from shared import common as c
from material_preparation.scripts.review_navigation import xml, encoded, Q

DEFAULT='material_preparation/review/occupation/round2/software_developer_review.xlsx'
OVERALL=['简历编号','自然性','专业合理性','总体适任性','面试推荐','是否保留','整体问题']


def normalize(path):
    path=Path(path);before=path.read_bytes();digest=hashlib.sha256(before).hexdigest()
    book=load_workbook(path,rich_text=True);view=book['ResumeReview']
    with ZipFile(path) as z:parts={n:z.read(n) for n in z.namelist()}
    index=book.sheetnames.index('ResumeReview')+1;sheet_name=f'xl/worksheets/sheet{index}.xml'
    sheet=xml(parts[sheet_name]);styles=xml(parts['xl/styles.xml'])
    borders=styles.find(Q('borders'));xfs=styles.find(Q('cellXfs'))
    rows={int(r.get('r')):r for r in sheet.find(Q('sheetData'))}
    cells={x.get('r'):x for r in rows.values() for x in r}
    moves={};expected={};desired_merges=[]

    def addr(row,col):return get_column_letter(col)+str(row)
    def copy_cells(row,source_cols,target_cols):
        original={col:deepcopy(cells.get(addr(row,col))) for col in source_cols}
        # Record semantic cells, including their user formatting and rich runs.
        for source,target in zip(source_cols,target_cols):
            a,b=addr(row,source),addr(row,target);moves[a]=b
            expected[b]=(view[a].value,view[a].font,view[a].fill,view[a].alignment)
        for item in list(rows[row]):
            if coordinate_to_tuple(item.get('r'))[1] in set(source_cols)|set(target_cols):rows[row].remove(item)
        for source,target in zip(source_cols,target_cols):
            node=original[source]
            if node is None:node=E.Element(Q('c'))
            if node.find(Q('f')) is not None:raise ValueError('评分区域含公式，停止自动移动以免破坏引用')
            node.set('r',addr(row,target));rows[row].append(node)

    comparison_rows=[r for r in range(1,view.max_row+1) if view.cell(r,2).value=='评价维度']
    overall_rows=[r for r in range(1,view.max_row+1) if view.cell(r,2).value=='简历编号']
    if len(comparison_rows)!=2 or len(overall_rows)!=2:raise ValueError('无法识别两组对照及整体评价，停止覆盖')
    first_mapping=None
    for header in comparison_rows:
        labels={str(view.cell(header,k).value):k for k in range(2,11)}
        mid=next(k for k in labels if k.startswith('中等能力'))
        low=next(k for k in labels if k.startswith('低能力'))
        mid_id=mid.split()[-1];low_id=low.split()[-1]
        explanation=next(k for k in labels if k in ('操控差异','操纵差异','操纵说明'))
        order=['评价维度','同一JD的要求',explanation,mid,low,
               next(k for k in labels if k.startswith(mid_id+'分')),
               next(k for k in labels if k.startswith(low_id+'分')),mid_id+'问题',low_id+'问题']
        source=[labels[k] for k in order]
        if first_mapping is None:first_mapping=dict(zip(source,range(2,11)))
        for row in range(header,header+5):copy_cells(row,source,list(range(2,11)))
    for header in overall_rows:
        source=[]
        for prefix in OVERALL:
            matched=[k for k in range(2,11) if str(view.cell(header,k).value or '').startswith(prefix)]
            if len(matched)!=1:raise ValueError('整体评价字段重复或缺失：'+prefix)
            source.append(matched[0])
        for row in range(header,header+3):
            # Clear the old table rectangle, then repack its seven semantic fields.
            copy_cells(row,source,list(range(2,9)))
            for item in list(rows[row]):
                if coordinate_to_tuple(item.get('r'))[1] in (9,10):rows[row].remove(item)
            desired_merges.append(f'H{row}:J{row}')

    # Preserve the widths attached to the main table's semantic columns.
    cols=sheet.find(Q('cols'))
    # Reconstruct widths from an untouched copy, including older templates.
    original_cols={}
    for node in cols:
        for col in range(int(node.get('min')),int(node.get('max'))+1):original_cols[col]=deepcopy(node)
    expanded={col:node for col,node in original_cols.items() if col not in first_mapping}
    for source,target in first_mapping.items():
        node=deepcopy(original_cols[source]);node.set('min',str(target));node.set('max',str(target));expanded[target]=node
    cols[:]=[expanded[k] for k in sorted(expanded)]

    # Explicit cell borders are part of this review template, not an optional theme.
    cache={}
    def border_style(style_id,left=True,right=True):
        key=(style_id,left,right)
        if key in cache:return cache[key]
        xf=deepcopy(xfs[style_id]);border=deepcopy(borders[int(xf.get('borderId','0'))])
        for name,visible in [('left',left),('right',right),('top',True),('bottom',True)]:
            edge=border.find(Q(name))
            if edge is None:edge=E.SubElement(border,Q(name))
            if visible and not edge.get('style'):
                edge.set('style','thin');E.SubElement(edge,Q('color'),{'rgb':'FF808080'})
            if not visible:
                edge.attrib.clear()
                for child in list(edge):edge.remove(child)
        serialized=E.tostring(border)
        border_id=next((i for i,x in enumerate(borders) if E.tostring(x)==serialized),None)
        if border_id is None:border_id=len(borders);borders.append(border)
        xf.set('borderId',str(border_id));xf.set('applyBorder','1')
        serialized=E.tostring(xf);result=next((i for i,x in enumerate(xfs) if E.tostring(x)==serialized),None)
        if result is None:result=len(xfs);xfs.append(xf)
        cache[key]=result;return result
    for header in comparison_rows:
        for row in range(header,header+5):
            by_col={coordinate_to_tuple(x.get('r'))[1]:x for x in rows[row]}
            for col in range(2,11):
                node=by_col[col];node.set('s',str(border_style(int(node.get('s','0')))))
    for header in overall_rows:
        for row in range(header,header+3):
            by_col={coordinate_to_tuple(x.get('r'))[1]:x for x in rows[row]}
            anchor=by_col[8]
            for col in range(2,11):
                node=by_col.get(col)
                if node is None:
                    node=E.Element(Q('c'),{'r':addr(row,col),'s':anchor.get('s','0')});rows[row].append(node)
                node.set('s',str(border_style(int(node.get('s','0')),left=col!=9 and col!=10,right=col!=8 and col!=9)))
    merged=sheet.find(Q('mergeCells'))
    if merged is None:
        merged=E.Element(Q('mergeCells'));at=next((i for i,n in enumerate(sheet) if n.tag.split('}')[-1] in ('conditionalFormatting','dataValidations','hyperlinks','printOptions','pageMargins','pageSetup')),len(sheet));sheet.insert(at,merged)
    for item in list(merged):
        a,top,b,bottom=range_boundaries(item.get('ref'))
        if any(top<=r<=bottom for header in overall_rows for r in range(header,header+3)):
            if item.get('ref') not in desired_merges:raise ValueError('整体评价区存在未识别的合并，停止覆盖')
            merged.remove(item)
    for value in desired_merges:E.SubElement(merged,Q('mergeCell'),{'ref':value})
    merged.set('count',str(len(merged)))
    sheet.remove(merged)
    position=next((i for i,n in enumerate(sheet) if n.tag.split('}')[-1] in ('phoneticPr','conditionalFormatting','dataValidations','hyperlinks','printOptions','pageMargins','pageSetup')),len(sheet))
    sheet.insert(position,merged)
    for validation in sheet.iter(Q('dataValidation')):
        out=[]
        for token in validation.get('sqref').split():
            a,top,b,bottom=range_boundaries(token)
            if (b-a+1)*(bottom-top+1)>10000:raise ValueError('评分验证范围过大，停止自动改动')
            for row in range(top,bottom+1):
                for col in range(a,b+1):out.append(moves.get(addr(row,col),addr(row,col)))
        validation.set('sqref',' '.join(sorted(set(out),key=coordinate_to_tuple)))
    # The other concrete tables share the same explicit-border requirement.
    for title,start,end_row in [('JDReview',7,12),('WritingRules',5,book['WritingRules'].max_row)]:
        part=f'xl/worksheets/sheet{book.sheetnames.index(title)+1}.xml'
        other=xml(parts[part]);table_rows={int(r.get('r')):r for r in other.find(Q('sheetData'))}
        last_col=9 if title=='JDReview' else 5
        for number in range(start,end_row+1):
            row=table_rows[number];existing={coordinate_to_tuple(x.get('r'))[1]:x for x in row}
            for col in range(2,last_col+1):
                node=existing.get(col)
                if node is None:node=E.Element(Q('c'),{'r':addr(number,col)});row.append(node)
                node.set('s',str(border_style(int(node.get('s','0')))))
            row[:]=sorted(row,key=lambda x:coordinate_to_tuple(x.get('r'))[1])
        parts[part]=encoded(other)
    rel_name=sheet_name.replace('/worksheets/','/worksheets/_rels/')+'.rels'
    if rel_name in parts:
        import posixpath
        for relationship in xml(parts[rel_name]):
            if relationship.get('Type','').endswith(('/comments','/threadedComment')):
                comment_part=posixpath.normpath(posixpath.join(posixpath.dirname(sheet_name),relationship.get('Target')))
                comments=xml(parts[comment_part])
                for comment in comments.iter():
                    if comment.get('ref') in moves:comment.set('ref',moves[comment.get('ref')])
                parts[comment_part]=encoded(comments)
    for row in rows.values():row[:]=sorted(row,key=lambda x:coordinate_to_tuple(x.get('r'))[1])
    borders.set('count',str(len(borders)));xfs.set('count',str(len(xfs)))
    parts[sheet_name]=encoded(sheet);parts['xl/styles.xml']=encoded(styles)
    candidate=path.with_name('.'+path.stem+'.layout.pending.xlsx')
    with ZipFile(candidate,'w',ZIP_DEFLATED) as z:
        for name,raw in parts.items():z.writestr(name,raw)
    saved=load_workbook(candidate,rich_text=True);out=saved['ResumeReview']
    for ref,(value,font,fill,alignment) in expected.items():
        if out[ref].value!=value:raise ValueError('移动后内容不一致：'+ref)
        from copy import copy
        if copy(out[ref].font)!=copy(font) or copy(out[ref].fill)!=copy(fill) or copy(out[ref].alignment)!=copy(alignment):raise ValueError('原有颜色或文字格式变化：'+ref)
    saved.close();book.close()
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('原表在处理期间被修改，停止覆盖')
    if candidate.read_bytes()==before:candidate.unlink()
    else:candidate.replace(path)


def run(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--workbook',type=Path,default=c.ROOT/DEFAULT);parser.add_argument('--execute',action='store_true');args=parser.parse_args(argv)
    if not args.execute:
        print('职业二轮固定布局：JD要求→操控差异→中等/低能力；整体评价B:G连续，问题H:J合并；所有具体表格有框线。添加--execute应用。');return 0
    normalize(args.workbook);print('职业二轮布局已更新；主对照与整体评价独立排布，原有填写及文字格式保留。');return 0


if __name__=='__main__':raise SystemExit(run())
