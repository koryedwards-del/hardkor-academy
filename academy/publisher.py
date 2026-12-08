#!/usr/bin/env python3
"""Local Academy publisher. Run from a cloned repository with Python 3.10+."""
import html, re, subprocess, tempfile, secrets, datetime, pathlib, shutil, os
from http.server import HTTPServer, BaseHTTPRequestHandler
from email.parser import BytesParser
from email.policy import default
ROOT=pathlib.Path(__file__).resolve().parents[1]
TOKEN=secrets.token_urlsafe(32)
LIMIT=95*1024*1024
def git(*args):
    return subprocess.check_output(["git","-C",str(ROOT),*args],stderr=subprocess.STDOUT,text=True).strip()
def esc(s): return html.escape(s,quote=True)
def publish(fields):
    title,desc,category,transcript=[fields[k][0].decode("utf-8").strip() for k in ("title","description","category","transcript")]
    if not all((title,desc,category,transcript)): raise ValueError("Complete all text fields.")
    slug=re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")[:100].rstrip("-")
    if not slug or slug in ("admin","index","assets"): raise ValueError("Choose another title.")
    video=fields["video"][0]; thumb,filename=fields["thumbnail"]
    ext=pathlib.Path(filename).suffix.lower()
    if ext not in (".jpg",".jpeg",".png",".webp") or not thumb or len(thumb)>5*1024*1024: raise ValueError("Choose a JPG, PNG or WebP thumbnail under 5 MB.")
    if not video or len(video)>90*1024*1024 or video[4:8]!=b"ftyp": raise ValueError("Choose an MP4 under 90 MB.")
    if git("status","--porcelain"): raise ValueError("Repository has uncommitted changes. Commit or stash them first.")
    if git("branch","--show-current")!="main": raise ValueError("Switch to main first.")
    git("pull","--ff-only","origin","main")
    base=ROOT/"academy"; folder=base/slug; index=base/"index.html"
    if folder.exists(): raise ValueError("A training tip with this title already exists.")
    old=index.read_text(); template=(base/"article-template.txt").read_text()
    date=datetime.date.today().isoformat(); url="/academy/"+slug+"/"; poster=url+"thumbnail"+ext
    replacements={"ARTICLE TITLE":esc(title),"ARTICLE DESCRIPTION":esc(desc),"ARTICLE-SLUG":slug,"ABSOLUTE THUMBNAIL URL":"https://hardkoracademy.com"+poster,"THUMBNAIL URL":poster,"VIDEO URL":url+"video.mp4","CATEGORY":esc(category),"YYYY-MM-DD":date,"PUBLICATION DATE":date,"TRANSCRIPT BODY":"</p><p>".join(esc(p).replace("\n","<br>") for p in re.split(r"\n\s*\n",transcript))}
    page=re.sub("|".join(map(re.escape,sorted(replacements,key=len,reverse=True))),lambda m:replacements[m.group()],template)
    card=f'<article class="lesson-card"><a href="{url}"><div class="lesson-media"><img src="{poster}" alt="" loading="lazy"><span class="play-mark">▶ Watch</span></div><p class="lesson-meta">By Kory Edwards · {date}</p><h3>{esc(title)}</h3><p>{esc(desc)}</p></a></article>'
    marker='<div class="lesson-grid">'
    if old.count(marker)!=1: raise ValueError("Academy grid marker missing.")
    new=old.replace(marker,marker+"\n"+card,1)
    new=re.sub(r'<p class="library-empty">.*?</p>','',new,count=1)
    new=new.replace('<p class="lesson-meta">First training tip coming soon.</p>','')
    # Keep the permanent Power of Three feature intact.
    try:
        folder.mkdir()
        (folder/"index.html").write_text(page)
        (folder/"video.mp4").write_bytes(video)
        (folder/("thumbnail"+ext)).write_bytes(thumb)
        index.write_text(new)
        git("add","--","academy/"+slug,"academy/index.html")
        git("commit","-m","Publish Academy training tip: "+title)
    except Exception:
        git("reset","--","academy/"+slug,"academy/index.html")
        index.write_text(old); shutil.rmtree(folder,ignore_errors=True)
        raise
    try: git("push","origin","main")
    except Exception as e: raise ValueError("Saved in a local commit, but push failed. Run git push origin main to retry. "+str(e))
    return "https://hardkoracademy.com"+url
FORM="""<!doctype html><html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Academy Admin</title><style>body{background:#0a0a0a;color:#ddd;font:16px system-ui;max-width:720px;margin:48px auto;padding:20px}h1{color:#ffcc00}label{display:block;margin:20px 0}input,textarea,select{display:block;width:100%;box-sizing:border-box;background:#191919;color:#fff;border:1px solid #555;border-radius:5px;padding:12px;margin-top:8px;font:inherit}button{background:#ffcc00;color:#111;padding:14px 30px;border:0;border-radius:5px;font-weight:bold}a{color:#ffcc00}</style><h1>HARDKOR Academy Admin</h1><p>Publish a training tip</p><form method=post enctype=multipart/form-data><input type=hidden name=token value="TOKEN"><label>Title<input name=title required maxlength=150></label><label>Short description<textarea name=description required maxlength=500></textarea></label><label>Category<select name=category><option>Training</option><option>Nutrition</option><option>Recovery</option><option>Athlete success story</option></select></label><label>Thumbnail (up to 5 MB)<input type=file name=thumbnail accept="image/png,image/jpeg,image/webp" required></label><label>Video (MP4, up to 90 MB)<input type=file name=video accept="video/mp4" required></label><label>Transcript<textarea name=transcript rows=12 required></textarea></label><button>Publish training tip</button></form></html>"""
class Handler(BaseHTTPRequestHandler):
    def reply(self,body,status=200):
        self.send_response(status);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body.encode())
    def do_GET(self):
        if self.path!="/": return self.reply("Not found",404)
        self.reply(FORM.replace("TOKEN",TOKEN))
    def do_POST(self):
        try:
            if self.path!="/" or self.headers.get("Host")!="127.0.0.1:8765": raise ValueError("Invalid request.")
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=LIMIT+1024*1024: raise ValueError("Upload too large.")
            msg=BytesParser(policy=default).parsebytes(("Content-Type: "+self.headers["Content-Type"]+"\r\nMIME-Version: 1.0\r\n\r\n").encode()+self.rfile.read(n))
            fields={p.get_param("name",header="content-disposition"):(p.get_payload(decode=True),p.get_filename() or "") for p in msg.iter_parts()}
            if not secrets.compare_digest(fields.get("token",(b"",))[0],TOKEN.encode()): raise ValueError("Invalid session. Reload the form.")
            url=publish(fields)
            self.reply("<h1>Published to GitHub</h1><p>Wait for your website deployment, then verify playback.</p><a href='"+esc(url)+"'>"+esc(url)+"</a><p><a href='/'>Add another training tip</a></p>")
        except Exception as e: self.reply("<h1>Publishing error</h1><p>"+esc(str(e))+"</p><a href='/'>Return to form</a>",400)
if __name__=="__main__":
    import webbrowser
    server=HTTPServer(("127.0.0.1",8765),Handler)
    print("Academy Admin: http://127.0.0.1:8765",flush=True)
    webbrowser.open("http://127.0.0.1:8765/")
    server.serve_forever()
