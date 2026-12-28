"""Generate a private comparison workbook for the person who supplied the files."""
import argparse
import json
import re
from annex import compact
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from law import ARCHIVE, FILES, NOTICE, WORK, QA, PROFILE, RAW, timeline
from catalog import parse, require, sha


def priority(m, raw):
    # For triage only. Do not parse these tokens as regulated quantities or infer legal effect.
    pdf = [compact(m[k]) for k in ('scope','restriction')]
    csv = [compact(raw[k]) for k in ('使用食品範圍及限量','使用限制')]
    if pdf == csv:
        return '相符'
    def digits(values):
        return [re.findall(r'[0-9]+(?:\.[0-9]+)?',s) for s in values]
    if digits(pdf) != digits(csv):
        return '數字序列不同'
    def strip_punctuation(values):
        return [re.sub(r'[、，。,.；;]','',s) for s in values]
    if strip_punctuation(pdf)==strip_punctuation(csv):
        return '標點差異'
    return '文字或字形不同'


def workbook(path):
    audit = json.loads((QA/'law-audit.json').read_text())
    entries = json.loads((WORK/'law-stage.json').read_text())
    headers = json.loads((WORK/'law-sections.json').read_text())
    csv = (RAW/PROFILE['csv']['sha256']).read_bytes()
    require(sha(csv)==audit['csv_sha256'] and audit['archive_sha256']==ARCHIVE['sha256'], 'Input drift')
    rows = list(parse(csv, 'csv'))
    require(len(entries)==len(rows)==audit['rows'], 'Stage count')
    book = Workbook()
    book.remove(book.active)
    def tab(title, fields, widths, color='146357', freeze='B2'):
        sheet = book.create_sheet(title)
        sheet.freeze_panes = freeze
        sheet.sheet_view.showGridLines = False
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_setup.orientation = 'landscape'
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 0
        sheet.print_title_rows = '1:1'
        sheet.sheet_properties.tabColor = color
        for n,width in enumerate(widths,1):
            sheet.column_dimensions[get_column_letter(n)].width = width
        def append(*values, height=36, warn=()):
            require(len(values)==len(widths), title)
            sheet.append(values)
            row = sheet.max_row
            sheet.row_dimensions[row].height = height
            for cell in sheet[row]:
                if isinstance(cell.value,str):
                    cell.data_type='s'
                dark = row==1
                flag = cell.column in warn
                cell.font=Font(name='Microsoft JhengHei', size=11, bold=dark or flag,
                               color='FFFFFF' if dark else '924411' if flag else '163F3A')
                cell.fill=PatternFill('solid',fgColor=color if dark else 'FFEACD' if flag else
                                      'F0F7F5' if row%2==0 else 'FFFFFF')
                cell.alignment=Alignment(vertical='center',wrap_text=True)
        append(*fields, height=32)
        return append
    intro=tab('閱讀說明',['食品添加物指南','附件核對結果 · 待審查'],[29,106])
    intro('用途','依使用者提供的附件與法規摘錄查對品名、頁碼和文字差異。不可作現行准用、限量或健康判斷。',height=52)
    intro('01  附表一對照',f"{len(rows)} 筆資料，18 類。中英文品名相符 {len(rows)-audit['differences']['name']} 筆，另有 {audit['differences']['name']} 筆候選。點欄名篩選。",height=45)
    intro('02  差異原文',f"共 {audit['scope_or_restriction_differences']} 筆的使用範圍、限量或限制有文字差異。類別備註每類只列一份相同差異。",height=45)
    intro('優先核對','01 表可篩選「數字序列不同」。僅比較範圍及限制中的數字，含項次、數值和小數。數字不同不一定代表限量變更，數字相同亦不代表法律含義相同。',height=60)
    intro('03  分期施行','對照法規第 4 條及網頁說明。日期只適用各次修正範圍。尚缺前版對照及獨立查證。',height=45)
    intro('04  附表二節號',f"含同號、跨類及重複標頭。{audit['matched_sections']} 筆通過同類、同號、唯一標頭、完整中文名及附表一品名檢查。其餘保留待審。",height=54)
    intro('05  來源清冊','PDF 頁序從各檔第 1 頁起算。ODT 以節號定位。CSV 筆序從首筆資料起算。頁碼及編號不能代替添加物國際識別碼。',height=52)
    intro('比對方法','NFKC、忽略大小寫及空白，英文名可有外括號，CSV 備註去除 HTML 換行。標點、換行連字號、特殊字型與抽字順序仍可能造成差異。請查原始文件。',height=60)
    intro('來源與授權','使用者提供的資料，僅供本次私人核對。未核實原始下載網址及授權。')
    intro('法規查證入口',NOTICE['url'])
    intro('7z SHA-256',ARCHIVE['sha256'])
    intro('CSV SHA-256',audit['csv_sha256'])
    cross=tab('01 附表一對照',['CSV 筆序','分類','中文品名','附表一定位','PDF 頁序','印刷頁','中英品名','範圍及限量','使用限制','類別備註','附表二節號','範圍及限制初篩','施行說明（待查證）'],[12,23,32,14,13,12,14,15,14,13,17,21,66],freeze='D2')
    diff=tab('02 差異原文',['CSV 筆序','附表一定位','PDF 頁序','中文品名或分類','欄位','CSV 文字','PDF 擷取文字（核對時請看原頁）'],[12,15,14,28,17,72,72],'95501F','D2')
    events=tab('03 分期施行',['修正日期','施行日期','該次修正範圍（待查證）','第 4 條定位'],[19,19,76,25],'295A81')
    heads=tab('04 附表二節號',['文件','節號','PDF 頁序或格式','中文標題擷取','狀態'],[13,18,19,52,35],'295A81')
    docs=tab('05 來源清冊',['文件','檔名','PDF 頁數','SHA-256'],[12,79,14,74])
    seen=set()
    matched=set()
    fields={'name':'中英文品名','scope':'使用食品範圍及限量','restriction':'使用限制','notes':'類別說明'}
    def pages(nums):
        return '–'.join(map(str,dict.fromkeys((nums[0], nums[-1])))) if nums else ''
    for m,public in zip(entries,audit['records']):
        require(all(m[k]==v for k,v in public.items() if k!='spec'), 'Stale audit')
        i=m['csv_position']
        row=rows[i-1]
        require(row['record']==m['record'], 'CSV row mismatch')
        raw=row['raw']
        ref=m['locator']
        code=ref.split('-')[0]
        section=public.get('spec',{}).get('section','')
        if section:
            matched.add((code,section))
        flags=['相符' if m['equal'][k] else '候選' if k=='name' else '有差異' for k in fields]
        flag=priority(m,raw)
        cross(i,raw['類別'],raw['中文品名'],ref,pages(m['pages']),pages(m['printed_pages']),
              *flags,section or '未配對',flag,'\n'.join(m['notices']),height=115 if len(m['notices'])>1 else 65,
              warn=[7+j for j,t in enumerate(flags) if t!='相符']+([12] if flag=='數字序列不同' else []))
        for k,label in fields.items():
            if m['equal'][k]:
                continue
            orig=raw['中文品名']+'\n'+raw['英文品名'] if k=='name' else raw[label]
            if k=='notes':
                if (code,orig,m[k]) in seen:
                    continue
                seen.add((code,orig,m[k]))
            diff('全類' if k=='notes' else i,code if k=='notes' else ref,
                 pages(m['notes_pages'] if k=='notes' else m['pages']),
                 raw['類別' if k=='notes' else '中文品名'],label,orig or '〔空欄〕',m[k] or '〔空欄〕',
                 height=min(407,36+17*max(sum(1+len(t)//32 for t in v.splitlines()) for v in [orig,m[k]])))
    revisions=sorted({r['revision'] for r in timeline()})
    for e in timeline():
        events(e['revision'],e['effective'],e['scope'],f"第 {2+revisions.index(e['revision'])} 項",height=59)
    for code,items in headers.items():
        for h in items:
            linked=(code,h['section']) in matched
            heads('B'+code,h['section'],pages(h['pages']) or 'ODT',h['heading'],
                  '標題相符，規格待審' if linked else '同類待比對' if h['in_category'] else '跨類標頭，未自動連結',
                  warn=[] if linked else [5])
    for key,f in FILES.items():
        docs(key,f['filename'],f['pages'] or 'ODT',f['sha256'],height=50)
    for sheet in book.worksheets[1:]:
        sheet.auto_filter.ref=sheet.dimensions
    path.parent.mkdir(parents=True,exist_ok=True)
    book.save(path)
    check=load_workbook(path,read_only=True)
    require(check.worksheets[1].max_row==len(rows)+1 and len(matched)==audit['matched_sections'],'Workbook totals')
    require(not any(c.data_type=='f' for s in check for r in s for c in r), 'Unexpected formula')
    print([(s.title,s.max_row-1) for s in check])
    check.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    workbook(parser.parse_args().out)
