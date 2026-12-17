"""Build Nova Store manuals reusing the template's cover, styles and paragraph formats."""
import re, os, shutil, subprocess, zipfile, html, sys

TPL = '/tmp/tpl/u'
TNR = '<w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"/>'
END = '<w:r><w:rPr><w:rtl w:val="0"/></w:rPr></w:r>'


def esc(s):
    return html.escape(s, quote=False).replace('"', '&quot;')


def rpr(b=False, i=False, sz=24, font=TNR, hl=False):
    x = font
    if b: x += '<w:b w:val="1"/><w:bCs w:val="1"/>'
    if i: x += '<w:i w:val="1"/><w:iCs w:val="1"/>'
    x += f'<w:color w:val="000000"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    if hl: x += '<w:highlight w:val="yellow"/>'
    return f'<w:rPr>{x}<w:rtl w:val="0"/></w:rPr>'


def runs(text, sz=24, b=False, i=False, font=TNR):
    """Inline markup: **bold**, _italic_, [[pending text]] -> yellow highlight."""
    out = []
    for tok in re.split(r'(\*\*.+?\*\*|\[\[.+?\]\]|(?<![\w/])_[^_]+?_(?![\w]))', text):
        if not tok: continue
        bb, ii, hl, t = b, i, False, tok
        if tok.startswith('**'): bb, t = True, tok[2:-2]
        elif tok.startswith('[['): hl, t = True, tok[2:-2]
        elif tok.startswith('_') and tok.endswith('_') and len(tok) > 2: ii, t = True, tok[1:-1]
        out.append(f'<w:r>{rpr(bb, ii, sz, font, hl)}<w:t xml:space="preserve">{esc(t)}</w:t></w:r>')
    return ''.join(out)


def para(ppr, content):
    return f'<w:p><w:pPr>{ppr}<w:rPr/></w:pPr>{content}{END}</w:p>'


class Doc:
    def __init__(self, title):
        self.title = title
        self.body = []
        self.toc = []  # (level, text, anchor)
        self.bm = 100
        self.fig = 0
        self.tab = 0
        self.images = []  # (rid, filename, path)
        self.rid = 20

    # --- blocks ---
    def _bookmark(self, text, level):
        self.bm += 1
        name = f'_nv{self.bm}'
        self.toc.append((level, text, name))
        return f'<w:bookmarkStart w:colFirst="0" w:colLast="0" w:name="{name}" w:id="{self.bm}"/><w:bookmarkEnd w:id="{self.bm}"/>'

    def h1(self, text):
        bm = self._bookmark(text, 1)
        ppr = '<w:pStyle w:val="Heading1"/><w:keepNext w:val="1"/><w:pageBreakBefore w:val="1"/><w:spacing w:after="240" w:before="0" w:line="360" w:lineRule="auto"/><w:jc w:val="center"/>'
        self.body.append(f'<w:p><w:pPr>{ppr}<w:rPr/></w:pPr>{bm}{runs(text, b=True)}{END}</w:p>')

    def h2(self, text):
        bm = self._bookmark(text, 2)
        ppr = '<w:pStyle w:val="Heading2"/><w:keepNext w:val="1"/><w:spacing w:after="280" w:before="280" w:line="360" w:lineRule="auto"/><w:jc w:val="left"/>'
        self.body.append(f'<w:p><w:pPr>{ppr}<w:rPr/></w:pPr>{bm}{runs(text, b=True)}{END}</w:p>')

    def h3(self, text):
        ppr = '<w:keepNext w:val="1"/><w:spacing w:after="120" w:before="200" w:line="360" w:lineRule="auto"/><w:jc w:val="left"/>'
        self.body.append(para(ppr, runs(text, b=True, i=True)))

    def p(self, text):
        ppr = '<w:spacing w:after="0" w:before="0" w:line="360" w:lineRule="auto"/><w:ind w:firstLine="709"/><w:jc w:val="both"/>'
        self.body.append(para(ppr, runs(text)))

    def ol(self, items):
        ppr = '<w:tabs><w:tab w:val="left" w:leader="none" w:pos="1066"/></w:tabs><w:spacing w:after="0" w:before="0" w:line="360" w:lineRule="auto"/><w:ind w:left="1066" w:hanging="357"/><w:jc w:val="both"/>'
        for n, it in enumerate(items, 1):
            self.body.append(para(ppr, runs(f'{n}.') + '<w:r><w:tab/></w:r>' + runs(it)))

    def ul(self, items):
        ppr = '<w:tabs><w:tab w:val="left" w:leader="none" w:pos="1066"/></w:tabs><w:spacing w:after="0" w:before="0" w:line="360" w:lineRule="auto"/><w:ind w:left="1066" w:hanging="357"/><w:jc w:val="both"/>'
        for it in items:
            self.body.append(para(ppr, runs('•') + '<w:r><w:tab/></w:r>' + runs(it)))

    def code(self, lines):
        cour = '<w:rFonts w:ascii="Courier New" w:cs="Courier New" w:eastAsia="Courier New" w:hAnsi="Courier New"/>'
        n = len(lines)
        for k, ln in enumerate(lines):
            before = 120 if k == 0 else 0
            after = 120 if k == n - 1 else 0
            keep = '<w:keepNext w:val="1"/>' if k < n - 1 else ''
            ppr = f'{keep}<w:keepLines w:val="1"/><w:shd w:fill="f2f2f2" w:val="clear"/><w:spacing w:after="{after}" w:before="{before}" w:line="240" w:lineRule="auto"/><w:ind w:left="567" w:right="284" w:firstLine="0"/><w:jc w:val="left"/>'
            self.body.append(para(ppr, f'<w:r>{rpr(sz=18, font=cour)}<w:t xml:space="preserve">{esc(ln)}</w:t></w:r>'))

    def pending(self, text):
        ppr = '<w:spacing w:after="120" w:before="120" w:line="360" w:lineRule="auto"/><w:jc w:val="both"/>'
        self.body.append(para(ppr, runs('[[' + text + ']]')))

    def _caption(self, label, title):
        p1 = '<w:keepNext w:val="1"/><w:spacing w:after="0" w:before="240" w:line="360" w:lineRule="auto"/><w:jc w:val="left"/>'
        p2 = '<w:keepNext w:val="1"/><w:spacing w:after="120" w:before="0" w:line="360" w:lineRule="auto"/><w:jc w:val="left"/>'
        self.body.append(para(p1, runs(label, b=True)))
        self.body.append(para(p2, runs(title, i=True)))

    def _note(self, text):
        ppr = '<w:spacing w:after="240" w:before="60" w:line="276" w:lineRule="auto"/><w:jc w:val="left"/>'
        self.body.append(para(ppr, runs('Nota. ', sz=20, i=True) + runs(text, sz=20)))

    def table(self, title, headers, rows, widths, note=None):
        self.tab += 1
        self._caption(f'Tabla {self.tab}', title)
        total = sum(widths)
        grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        cp = '<w:spacing w:after="40" w:before="40" w:line="276" w:lineRule="auto"/><w:jc w:val="left"/>'
        b = '<w:tcBorders><w:top w:color="000000" w:space="0" w:sz="8" w:val="single"/><w:bottom w:color="000000" w:space="0" w:sz="8" w:val="single"/></w:tcBorders>'
        bl = '<w:tcBorders><w:bottom w:color="000000" w:space="0" w:sz="8" w:val="single"/></w:tcBorders>'
        x = f'<w:tbl><w:tblPr><w:tblStyle w:val="Table1"/><w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="left"/><w:tblLayout w:type="fixed"/><w:tblLook w:val="0000"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>'
        x += '<w:tr><w:trPr><w:cantSplit w:val="0"/><w:tblHeader w:val="1"/></w:trPr>'
        for h, w in zip(headers, widths):
            x += f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{b}</w:tcPr>{para(cp, runs(h, sz=22, b=True))}</w:tc>'
        x += '</w:tr>'
        for ri, r in enumerate(rows):
            last = ri == len(rows) - 1
            x += '<w:tr><w:trPr><w:cantSplit w:val="1"/></w:trPr>'
            for c, w in zip(r, widths):
                x += f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{bl if last else ""}</w:tcPr>{para(cp, runs(c, sz=22))}</w:tc>'
            x += '</w:tr>'
        x += '</w:tbl>'
        self.body.append(x)
        if note: self._note(note)
        else: self.body.append(para('<w:spacing w:after="120" w:before="0" w:line="240" w:lineRule="auto"/>', ''))

    def figure(self, title, path, note='Elaboración propia.', width_in=6.0):
        from PIL import Image
        self.fig += 1
        self._caption(f'Figura {self.fig}', title)
        w, h = Image.open(path).size
        cx = int(width_in * 914400)
        cy = int(cx * h / w)
        max_cy = int(7.0 * 914400)
        if cy > max_cy:
            cy = max_cy; cx = int(cy * w / h)
        self.rid += 1
        rid = f'rId{self.rid}'
        ext = os.path.splitext(path)[1].lower().lstrip('.')
        fname = f'nv{self.rid}.{ext}'
        self.images.append((rid, fname, path))
        drw = (f'<w:r><w:drawing><wp:inline distB="0" distT="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
               f'<wp:effectExtent b="0" l="0" r="0" t="0"/><wp:docPr id="{self.rid}" name="{fname}"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
               f'<pic:pic><pic:nvPicPr><pic:cNvPr id="0" name="{fname}"/><pic:cNvPicPr preferRelativeResize="0"/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/>'
               f'<a:srcRect b="0" l="0" r="0" t="0"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
               f'<a:prstGeom prst="rect"/><a:ln/></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
        ppr = '<w:keepNext w:val="1"/><w:spacing w:after="0" w:before="0" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/>'
        self.body.append(para(ppr, drw))
        self._note(note)

    def ref(self, author, title, url):
        ppr = '<w:spacing w:after="120" w:before="0" w:line="360" w:lineRule="auto"/><w:ind w:left="709" w:hanging="709"/><w:jc w:val="left"/>'
        self.body.append(para(ppr, runs(author + ' ') + runs(title, i=True) + runs('. ' + url)))

    # --- assembly ---
    def _toc_xml(self, pages):
        out = []
        tabs = '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8494"/></w:tabs>'
        for k, (lvl, text, name) in enumerate(self.toc):
            ind = '0' if lvl == 1 else '425'
            ppr = f'{tabs}<w:spacing w:after="0" w:before="0" w:line="360" w:lineRule="auto"/><w:ind w:left="{ind}" w:right="0" w:firstLine="0"/><w:jc w:val="left"/>'
            pg = str(pages.get(name, ''))
            fld = ''
            if k == 0:
                fld = '<w:r><w:fldChar w:fldCharType="begin"/><w:instrText xml:space="preserve"> TOC \\h \\u \\z \\t &quot;Heading 1,1,Heading 2,2,&quot;</w:instrText><w:fldChar w:fldCharType="separate"/></w:r>'
            c = fld + f'<w:hyperlink w:anchor="{name}">{runs(text, b=(lvl == 1))}<w:r>{rpr()}<w:tab/><w:t xml:space="preserve">{pg}</w:t></w:r></w:hyperlink>'
            if k == len(self.toc) - 1:
                c += '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
            out.append(para(ppr, c))
        return ''.join(out)

    def write(self, out_path, pages=None):
        pages = pages or {}
        d = open(f'{TPL}/word/document.xml', encoding='utf-8').read()
        head = d[:d.find('<w:body>') + len('<w:body>')]
        body = d[d.find('<w:body>'):]
        els = re.findall(r'<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>|<w:sectPr.*?</w:sectPr>', body, re.S)
        cover = els[:20]
        cover[3] = re.sub(r'(<w:t xml:space="preserve">)MANUAL DE USUARIO[^<]*', lambda m: m.group(1) + esc(self.title), cover[3])
        cover[3] = cover[3].replace('<w:highlight w:val="white"/>', '')
        index_title = els[20]
        sect = els[-1]
        xml = head + ''.join(cover) + index_title + self._toc_xml(pages) + ''.join(self.body) + sect + '</w:body></w:document>'
        tmp = out_path + '.dir'
        if os.path.exists(tmp): shutil.rmtree(tmp)
        shutil.copytree(TPL, tmp)
        open(f'{tmp}/word/document.xml', 'w', encoding='utf-8').write(xml)
        # media: keep logo (rId6/image1) and add new ones; drop unused template images
        rels = open(f'{tmp}/word/_rels/document.xml.rels').read()
        for rid in ['rId7', 'rId8', 'rId9']:
            if f'"{rid}"' not in xml:
                rels = re.sub(rf'<Relationship Id="{rid}"[^>]*/>', '', rels)
        for img in ['image2.png', 'image3.png', 'image4.png']:
            if img not in rels: os.remove(f'{tmp}/word/media/{img}')
        add = ''
        for rid, fname, path in self.images:
            shutil.copy(path, f'{tmp}/word/media/{fname}')
            add += f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{fname}"/>'
        rels = rels.replace('</Relationships>', add + '</Relationships>')
        open(f'{tmp}/word/_rels/document.xml.rels', 'w').write(rels)
        ct = open(f'{tmp}/[Content_Types].xml').read()
        if 'Extension="jpg"' not in ct:
            ct = ct.replace('<Default ContentType="image/png" Extension="png"/>', '<Default ContentType="image/png" Extension="png"/><Default ContentType="image/jpeg" Extension="jpg"/>')
        open(f'{tmp}/[Content_Types].xml', 'w').write(ct)
        if os.path.exists(out_path): os.remove(out_path)
        with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED) as z:
            for root, _, files in os.walk(tmp):
                for f in files:
                    full = os.path.join(root, f)
                    z.write(full, os.path.relpath(full, tmp))
        shutil.rmtree(tmp)

    def build(self, out_path):
        """Two passes: render to PDF to find heading pages, then write TOC with numbers."""
        self.write(out_path)
        pages = self._find_pages(out_path)
        self.write(out_path, pages)
        pages2 = self._find_pages(out_path)
        if pages2 != pages:
            self.write(out_path, pages2)
        return out_path

    def _find_pages(self, path):
        outdir = os.path.dirname(path)
        subprocess.run(['python3', '/mnt/skills/public/docx/scripts/office/soffice.py', '--headless', '--convert-to', 'pdf', '--outdir', outdir, path], capture_output=True)
        pdf = os.path.splitext(path)[0] + '.pdf'
        txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout
        pgs = txt.split('\f')
        norm = lambda s: re.sub(r'\s+', ' ', s).strip().lower()
        # first body page: page containing the first heading text after the index page(s)
        res = {}
        start = 2
        for lvl, text, name in self.toc:
            t = norm(text)
            for i in range(start, len(pgs)):
                lines = [norm(l) for l in pgs[i].splitlines()]
                if any(l == t or l.startswith(t) for l in lines) and not any(re.search(re.escape(t) + r' ?\.* ?\d+$', l) for l in lines):
                    res[name] = i + 1
                    start = i
                    break
        return res
