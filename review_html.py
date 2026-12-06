"""Static, escaped review output; no script, external assets or active links."""
from html import escape
import json
def table(rows):
    if not rows:return '<p>No records.</p>'
    keys=list(rows[0]);head=''.join('<th scope="col">'+escape(str(k))+'</th>' for k in keys)
    body=''.join('<tr>'+''.join('<td>'+escape(str(r.get(k,'')))+'</td>' for k in keys)+'</tr>' for r in rows)
    return '<div class="scroll"><table><thead><tr>'+head+'</tr></thead><tbody>'+body+'</tbody></table></div>'
def page(title,description,metrics,sections):
    cards=''.join('<div><strong>'+escape(str(v))+'</strong><span>'+escape(str(k))+'</span></div>' for k,v in metrics.items())
    content=''.join('<section><h2>'+escape(label)+'</h2>'+table(rows)+'</section>' for label,rows in sections)
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><title>'+escape(title)+'</title><style>body{font:16px/1.6 system-ui,sans-serif;background:#f4f3ed;color:#17332f;margin:0}main{max-width:1100px;margin:auto;padding:48px 24px}header{border-bottom:2px solid #17332f;padding-bottom:24px}small{letter-spacing:.15em;font-weight:700}h1{font-size:clamp(30px,5vw,48px);line-height:1.1;max-width:850px}p{max-width:800px}.metrics{display:flex;gap:32px;flex-wrap:wrap;padding:30px 0}.metrics strong{display:block;font-size:34px}.metrics span{display:block;color:#48625d}section{margin:32px 0}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;background:white}th,td{text-align:left;padding:12px;border-bottom:1px solid #cad5cf;vertical-align:top;max-width:460px;overflow-wrap:anywhere}th{background:#17332f;color:white}footer{padding-top:32px;border-top:1px solid #cad5cf}</style><main><header><small>LOCAL REVIEW / SYNTHETIC DATA</small><h1>'+escape(title)+'</h1><p>'+escape(description)+'</p></header><div class="metrics">'+cards+'</div>'+content+'<footer>Generated from invented fixtures. Review output only. Source files remain unchanged.</footer></main></html>'
