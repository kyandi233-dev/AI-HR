"""Consolidate the former task-first layout into batch folders, locally only."""
if __name__=='__main__' and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import argparse,csv,hashlib,io,json,os,tempfile
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as E
from shared import common as c


def destination(relative):
    p=Path(relative);parts=p.parts
    if parts[0]=='morality':return Path(parts[1])/'morality'/Path(*parts[2:])
    if parts[0]=='relevance':return Path(parts[2])/'relevance'/parts[1]/Path(*parts[3:])
    if parts[0]=='care_summary_20261202':
        if len(parts)>2 and parts[1]=='records':
            category=parts[2];base=Path('care_pilot002_20261202')/category
            if category=='relevance':base/='software_developer'
            return base/'readable'/Path(*parts[3:])
        return Path('summary')/Path(*parts[1:])
    if len(parts)>2 and parts[0].startswith('care_pilot') and parts[1]=='records':
        category=parts[2];base=Path(parts[0])/category
        if category=='relevance':base/='software_developer'
        return base/'readable'/Path(*parts[3:])
    if p.name=='moral_check_all_results.csv':return Path('summary/morality.csv')
    if p.name=='moral_relevance_all_results.csv':return Path('summary/relevance.csv')
    return p


def run(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--execute',action='store_true');args=parser.parse_args(argv)
    root=(c.ROOT/'experiments/exp_2_material_evaluation/results').resolve()
    entries=list(root.rglob('*'))
    if any(p.is_symlink() or getattr(p,'is_junction',lambda:False)() for p in entries):raise ValueError('结果目录含联接或符号链接，停止批量移动')
    files=[p for p in entries if p.is_file() and not p.name.startswith('~$')]
    mapping={p.resolve():(root/destination(p.relative_to(root))).resolve() for p in files}
    for old,new in mapping.items():
        if not old.is_relative_to(root) or not new.is_relative_to(root):raise ValueError('移动路径超出结果目录')
        if old!=new and new.exists():raise ValueError('目标已存在：'+str(new))
    if len(set(mapping.values()))!=len(mapping):raise ValueError('存在同名目标冲突')
    moved={a:b for a,b in mapping.items() if a!=b}
    print('计划移动',len(moved),'个文件，Excel仅修正链接，不调用模型。')
    if not args.execute or not moved:return 0
    backup=Path(tempfile.mkdtemp(prefix='exp2_layout_'));hashes={p:c.sha256(p.read_bytes()) for p in files}
    with ZipFile(backup/'before.zip','w',ZIP_DEFLATED) as z:
        for p in files:z.write(p,p.relative_to(root).as_posix())
    (backup/'mapping.json').write_text(json.dumps({str(a):str(b) for a,b in mapping.items()},ensure_ascii=False,indent=2),encoding='utf-8')
    workbook_parts={}
    for old in files:
        if old.suffix=='.xlsx':
            with ZipFile(old) as z:workbook_parts[old]={n:z.read(n) for n in z.namelist()}
    # All absolute source and target paths were checked before moving any files.
    for old,new in moved.items():new.parent.mkdir(parents=True,exist_ok=True);old.replace(new)
    updated=set();link_count=0
    for old,parts in workbook_parts.items():
        new=mapping[old]
        for name,raw in list(parts.items()):
            if not name.endswith('.rels'):continue
            tree=E.fromstring(raw);changed=False
            for rel in tree:
                if not rel.get('Type','').endswith('/hyperlink') or rel.get('TargetMode')!='External':continue
                target=rel.get('Target','')
                if '://' in target:continue
                before=(old.parent/target).resolve();after=mapping.get(before,before)
                if not after.is_file():raise ValueError('移动后链接目标缺失：'+str(after))
                fixed=os.path.relpath(after,new.parent).replace('\\','/')
                if target!=fixed:rel.set('Target',fixed);changed=True
                link_count+=1
            if changed:parts[name]=E.tostring(tree,encoding='utf-8',xml_declaration=True)
        pending=new.with_name('.'+new.stem+'.links.xlsx')
        with ZipFile(pending,'w',ZIP_DEFLATED) as z:
            for name,data in parts.items():z.writestr(name,data)
        # Preserve every non-relationship part, including all user cell styles.
        with ZipFile(pending) as z:
            for name,raw in workbook_parts[old].items():
                if not name.endswith('.rels'):assert z.read(name)==raw,(old,name)
        pending.replace(new);updated.add(old)
    for old,new in mapping.items():
        if new.suffix!='.csv':continue
        raw=new.read_text(encoding='utf-8-sig');reader=csv.DictReader(io.StringIO(raw))
        if not reader.fieldnames or not {'input_record','output_record'}&set(reader.fieldnames):continue
        rows=list(reader);changed=False
        for row in rows:
            for field in ['input_record','output_record']:
                if not row.get(field):continue
                target=(old.parent/row[field]).resolve();target=mapping.get(target,target)
                if not target.is_file():raise ValueError('CSV链接缺失：'+str(target))
                fixed=os.path.relpath(target,new.parent).replace('\\','/')
                if row[field]!=fixed:row[field]=fixed;changed=True
        if changed:
            with new.open('w',encoding='utf-8-sig',newline='') as fp:
                w=csv.DictWriter(fp,fieldnames=reader.fieldnames);w.writeheader();w.writerows(rows)
            updated.add(old)
    for old,new in mapping.items():
        if old not in updated:assert c.sha256(new.read_bytes())==hashes[old],str(new)
    # Remove empty former containers only, never recursively remove a directory.
    for p in sorted((p for p in root.rglob('*') if p.is_dir()),key=lambda p:len(p.parts),reverse=True):
        if not any(p.iterdir()):p.rmdir()
    receipt={'layout':'batch_first','backup_zip':str(backup/'before.zip'),'moved_files':len(moved),
             'verified_links':link_count,'source_files':len(files),'raw_bytes_preserved':True,
             'mapping':{a.relative_to(root).as_posix():b.relative_to(root).as_posix() for a,b in moved.items()}}
    (root/'summary').mkdir(parents=True,exist_ok=True)
    (root/'summary/layout_migration.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('完成；已验证全部原始文件字节及',link_count,'个Excel链接。恢复用备份：',backup)
    return 0


if __name__=='__main__':run()
