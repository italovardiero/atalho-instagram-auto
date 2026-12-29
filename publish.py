"""
Publicador automático do Atalho Studio (@atalho2027).

Roda no GitHub Actions a cada 10 minutos. Lê schedule.json e publica
pela API oficial da Meta todo post cujo horário já chegou e que ainda
não está em published.json. Os arquivos ficam em media/ e são servidos
pelo GitHub Pages, de onde a Meta os baixa.

Segredos (Settings > Secrets and variables > Actions):
  IG_USER_ID  - ID da conta @atalho2027 na API (instagram_business_account)
  IG_TOKEN    - token de acesso da Página (o que não expira)

Opções:
  --check   só testa: confere o token, a conta e se cada arquivo abre no Pages
"""
import json, os, sys, time, datetime as dt, urllib.request, urllib.parse
from zoneinfo import ZoneInfo

API = "https://graph.facebook.com/v21.0"
IG = os.environ.get("IG_USER_ID", "").strip()
TOKEN = os.environ.get("IG_TOKEN", "").strip()
REPO = os.environ.get("GITHUB_REPOSITORY", "")
owner, _, name = REPO.partition("/")
BASE = os.environ.get("MEDIA_BASE_URL") or f"https://{owner.lower()}.github.io/{name}/media/"
TZ = ZoneInfo("America/Sao_Paulo")
LATE_LIMIT = dt.timedelta(hours=6)   # se atrasar mais que isso, não publica (avisa no log)


def call(method, path, **params):
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise RuntimeError(f"Meta API {e.code}: {body}") from None


def url(f):
    return BASE + urllib.parse.quote(f)


def wait(cid, minutes=10):
    for _ in range(minutes * 6):
        st = call("GET", cid, fields="status_code,status").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Container {cid} falhou: {st}")
        time.sleep(10)
    raise RuntimeError(f"Container {cid} demorou demais")


def create(p):
    t = p["type"]
    if t == "REELS":
        cid = call("POST", f"{IG}/media", media_type="REELS", video_url=url(p["video"]),
                   cover_url=url(p["cover"]), caption=p["caption"], share_to_feed="true")["id"]
    elif t == "IMAGE":
        cid = call("POST", f"{IG}/media", image_url=url(p["image"]), caption=p["caption"])["id"]
    elif t == "STORIES":
        cid = call("POST", f"{IG}/media", media_type="STORIES", image_url=url(p["image"]))["id"]
    elif t == "CAROUSEL":
        kids = []
        for f in p["images"]:
            k = call("POST", f"{IG}/media", image_url=url(f), is_carousel_item="true")["id"]
            wait(k, 3)
            kids.append(k)
        cid = call("POST", f"{IG}/media", media_type="CAROUSEL", children=",".join(kids),
                   caption=p["caption"])["id"]
    else:
        raise ValueError(t)
    wait(cid)
    return call("POST", f"{IG}/media_publish", creation_id=cid)["id"]


def check(posts):
    me = call("GET", IG, fields="username,followers_count")
    print(f"Conta conectada: @{me.get('username')} ({me.get('followers_count')} seguidores)")
    files = set()
    for p in posts:
        for k in ("video", "cover", "image"):
            if k in p:
                files.add(p[k])
        files.update(p.get("images", []))
    bad = 0
    for f in sorted(files):
        try:
            with urllib.request.urlopen(urllib.request.Request(url(f), method="HEAD"), timeout=30) as r:
                ok = r.status == 200
        except Exception:
            ok = False
        if not ok:
            bad += 1
            print("  NÃO ABRE:", url(f))
    print(f"{len(files) - bad}/{len(files)} arquivos acessíveis no Pages")
    return bad == 0


def main():
    if not IG or not TOKEN:
        sys.exit("Faltam os segredos IG_USER_ID e IG_TOKEN no GitHub.")
    sched = json.load(open("schedule.json", encoding="utf-8"))["posts"]
    if "--check" in sys.argv:
        sys.exit(0 if check(sched) else 1)

    done = json.load(open("published.json", encoding="utf-8"))
    now = dt.datetime.now(TZ)
    failed = False
    for p in sorted(sched, key=lambda x: x["when"]):
        if p["id"] in done:
            continue
        when = dt.datetime.fromisoformat(p["when"]).replace(tzinfo=TZ)
        if when > now:
            continue
        if now - when > LATE_LIMIT:
            print(f"PULADO (atrasou mais de 6h): {p['id']}")
            done[p["id"]] = {"skipped": now.isoformat(timespec="minutes")}
            continue
        print(f"Publicando {p['id']} ({p['type']}) ...")
        try:
            mid = create(p)
            done[p["id"]] = {"media_id": mid, "at": dt.datetime.now(TZ).isoformat(timespec="minutes")}
            print(f"  OK -> {mid}")
        except Exception as e:
            failed = True
            print(f"  ERRO: {e}")
        json.dump(done, open("published.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    if failed:
        sys.exit(1)   # o GitHub manda e-mail avisando que falhou


if __name__ == "__main__":
    main()
