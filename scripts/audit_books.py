import csv, os, re, json
from pathlib import Path
import fitz
from PIL import Image
import pytesseract

ROOT=Path(".")
OUT=Path("audit-output"); OUT.mkdir(exist_ok=True)
rows=[]
for pdf in sorted(Path("books").glob("*.pdf")):
    doc=fitz.open(pdf)
    pages=[]
    for i,page in enumerate(doc):
        pix=page.get_pixmap(matrix=fitz.Matrix(1.35,1.35), alpha=False)
        img=Image.frombytes("RGB",[pix.width,pix.height],pix.samples)
        data=pytesseract.image_to_data(img,lang="ara+eng",config="--psm 6",output_type=pytesseract.Output.DICT)
        words=[w.strip() for w in data["text"] if w.strip()]
        conf=[float(c) for c,w in zip(data["conf"],data["text"]) if w.strip() and c not in ("-1","")]
        text=pytesseract.image_to_string(img,lang="ara+eng",config="--psm 6")
        avg=round(sum(conf)/len(conf),1) if conf else 0
        pages.append(f"===== PAGE {i+1} | OCR confidence {avg} =====\n{text.strip()}\n")
        rows.append({"file":pdf.name,"page":i+1,"pages":len(doc),"width_pt":round(page.rect.width,1),"height_pt":round(page.rect.height,1),"embedded_text_chars":len(page.get_text().strip()),"ocr_words":len(words),"ocr_avg_confidence":avg,"likely_blank":len(words)<3})
    (OUT/(pdf.stem+".txt")).write_text("\n".join(pages),encoding="utf-8")
    print(f"{pdf.name}: {len(doc)} pages")
with (OUT/"page-audit.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
summary={"pdf_count":len(list(Path("books").glob("*.pdf"))),"page_count":len(rows),"low_confidence_pages":sum(r["ocr_avg_confidence"]<45 for r in rows),"likely_blank_pages":[f'{r["file"]} p.{r["page"]}' for r in rows if r["likely_blank"]]}
(OUT/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False))
