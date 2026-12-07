"""Veille automatisée : l'IA dans la mode.

Chaque jour (GitHub Actions, .github/workflows/veille.yml) ce script :
  1. lit les flux RSS des médias et les flux des alertes Google (alertes.txt) ;
  2. garde les articles qui parlent d'intelligence artificielle ;
  3. retire les doublons et trie du plus récent au plus ancien ;
  4. écrit veille.json (lu par la page Veille du portfolio)
     et veille.xml (mon propre flux RSS, pour s'abonner) ;
  5. écrit alerte.md s'il y a des articles nouveaux : le workflow en fait
     une alerte (issue GitHub), envoyée par e-mail.
Uniquement la bibliothèque standard de Python : rien à installer.
"""
import json, re, html, os, datetime as dt
import urllib.request, urllib.parse, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime, format_datetime

SITE = "https://alassanebot.github.io"
# filtre : True = garder seulement les articles qui parlent d'IA
SOURCES = [
    {"nom": "Google Actualités (FR)", "filtre": False,
     "url": "https://news.google.com/rss/search?q=%22intelligence+artificielle%22+(mode+OR+luxe+OR+fashion)&hl=fr&gl=FR&ceid=FR:fr"},
    {"nom": "Google News (EN)", "filtre": False,
     "url": "https://news.google.com/rss/search?q=%22AI%22+fashion+brands&hl=en-US&gl=US&ceid=US:en"},
    {"nom": "Luxus+", "filtre": False,
     "url": "https://luxus-plus.com/tag/intelligence-artificielle/feed/"},
    {"nom": "Elle (mode)", "filtre": True,
     "url": "https://cdn-elle.ladmedia.fr/var/plain_site/storage/flux_rss/fluxMode.xml"},
    {"nom": "Journal du Luxe", "filtre": True,
     "url": "https://www.journalduluxe.fr/fr/rss"},
]
MOTS_IA = re.compile(r"\b(IA|AI|A\.I\.)\b|intelligence artificielle|artificial intelligence|g[ée]n[ée]rati(f|ve)|machine learning|chatgpt|algorithme|avatar|virtuel", re.I)
# Les alertes Google ramènent aussi des articles hors sujet (musique, jeux vidéo…) :
# pour elles, le titre doit aussi parler de mode, de luxe ou de commerce.
MOTS_MODE = re.compile(r"fashion|\bmode\b|luxe|luxury|v[êe]tement|clothes|clothing|apparel|textile|garment|outfit|retail|shopping|e-commerce|beaut[ye]|\bstyle|couture|\bdress|\brobe|sneaker|zalando|shein|vogue|\bBoF\b", re.I)
MAX_ARTICLES = 40
NS_ATOM = "{http://www.w3.org/2005/Atom}"

def alertes_google():
    """Flux RSS des alertes Google, une adresse par ligne dans alertes.txt."""
    if not os.path.exists("alertes.txt"):
        return []
    sources = []
    for ligne in open("alertes.txt", encoding="utf-8"):
        ligne = ligne.strip()
        if ligne and not ligne.startswith("#"):
            nom, _, url = ligne.rpartition(" ") if " http" in ligne else ("", "", ligne)
            sources.append({"nom": "Alerte Google" + (f" : {nom.strip()}" if nom.strip() else ""), "filtre": False, "url": url, "alerte": True})
    return sources

def texte(e, *noms):
    for n in noms:
        x = e.find(n)
        if x is not None and (x.text or x.get("href")):
            return (x.text or x.get("href")).strip()
    return ""

def nettoyer(s):
    s = re.sub(r"</?(b|i|em|strong)>", "", html.unescape(s or ""))  # Google Alertes met les mots-clés en gras
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

def date_iso(s):
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc).isoformat()

def lien_reel(lien):
    """Les alertes Google passent par google.com/url?url=… : on garde la vraie adresse."""
    m = re.search(r"[?&]url=([^&]+)", lien)
    return urllib.parse.unquote(m.group(1)) if "google.com/url" in lien and m else lien

def lire(source):
    req = urllib.request.Request(source["url"], headers={"User-Agent": "Mozilla/5.0 (veille portfolio alassanebot.github.io)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        racine = ET.fromstring(r.read())
    items = racine.findall(".//item") or racine.findall(f".//{NS_ATOM}entry")
    articles = []
    for it in items:
        titre = nettoyer(texte(it, "title", f"{NS_ATOM}title"))
        lien = lien_reel(texte(it, "link", f"{NS_ATOM}link"))
        resume = nettoyer(texte(it, "description", f"{NS_ATOM}summary", f"{NS_ATOM}content"))[:220]
        media = texte(it, "source")  # Google Actualités donne le vrai média ici
        if media and titre.endswith(" - " + media):
            titre = titre[: -len(media) - 3]
        if not titre or not lien:
            continue
        if source["filtre"] and not MOTS_IA.search(titre + " " + resume):
            continue
        # alertes Google : l'IA doit être dans le titre, et la mode dans le titre ou le résumé
        if source.get("alerte") and not (MOTS_IA.search(titre) and MOTS_MODE.search(titre + " " + resume)):
            continue
        if not media and source.get("alerte"):  # alerte Google : le média est le site de l'article
            media = re.sub(r"^www\.", "", urllib.parse.urlparse(lien).netloc)
        articles.append({"titre": titre, "lien": lien, "media": media or source["nom"],
                         "flux": "Alertes Google" if source.get("alerte") else source["nom"],
                         "resume": resume,
                         "date": date_iso(texte(it, "pubDate", f"{NS_ATOM}updated", f"{NS_ATOM}published"))})
    return articles

def ecrire_rss(articles, maintenant):
    e = lambda s: html.escape(s or "", quote=True)
    items = "".join(
        f"""
  <item>
    <title>{e(a['titre'])}</title>
    <link>{e(a['lien'])}</link>
    <guid isPermaLink="false">{e(a['lien'])}</guid>
    <source url="{SITE}/veille.xml">{e(a['media'])}</source>
    {f"<pubDate>{format_datetime(dt.datetime.fromisoformat(a['date']))}</pubDate>" if a['date'] else ""}
    <description>{e(a['resume'] or a['media'])}</description>
  </item>""" for a in articles)
    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/xsl" href="veille.xsl"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>Veille d'Alassane Wagué : l'IA dans la mode</title>
  <link>{SITE}/#veille</link>
  <atom:link href="{SITE}/veille.xml" rel="self" type="application/rss+xml"/>
  <description>Articles sur l'intelligence artificielle dans la mode et le luxe, triés automatiquement chaque jour.</description>
  <language>fr</language>
  <lastBuildDate>{format_datetime(maintenant)}</lastBuildDate>{items}
</channel>
</rss>
"""
    open("veille.xml", "w", encoding="utf-8").write(rss)

def main():
    maintenant = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    try:
        ancien = json.load(open("veille.json", encoding="utf-8"))
        deja_vus = {a["lien"] for a in ancien.get("articles", [])}
    except (OSError, ValueError):
        ancien, deja_vus = None, set()

    tous, etat = [], []
    for s in SOURCES + alertes_google():
        try:
            a = lire(s)
            etat.append({"nom": s["nom"], "ok": True, "articles": len(a)})
            tous += a
        except Exception as e:  # une source en panne ne bloque pas les autres
            etat.append({"nom": s["nom"], "ok": False, "erreur": type(e).__name__})

    vus, uniques = set(), []
    for a in sorted(tous, key=lambda a: a["date"] or "", reverse=True):
        cle = re.sub(r"\W+", "", a["titre"].lower())[:80]
        if cle in vus:
            continue
        vus.add(cle)
        uniques.append(a)
    uniques = uniques[:MAX_ARTICLES]

    nouveaux = [a for a in uniques if a["lien"] not in deja_vus] if ancien else []
    sortie = {"sujet": "L'IA dans la mode",
              "mis_a_jour": maintenant.isoformat(),
              "nouveaux": len(nouveaux),
              "sources": etat, "articles": uniques}
    json.dump(sortie, open("veille.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ecrire_rss(uniques, maintenant)

    if os.path.exists("alerte.md"):
        os.remove("alerte.md")
    if nouveaux:
        quoi = f"{len(nouveaux)} nouveaux articles" if len(nouveaux) > 1 else "1 nouvel article"
        lignes = [f"**{quoi}** sur l'IA dans la mode.\n"]
        lignes += [f"- [{a['titre']}]({a['lien']}) ({a['media']})" for a in nouveaux]
        lignes += ["", f"Toute la veille : {SITE}/#veille"]
        open("alerte.md", "w", encoding="utf-8").write("\n".join(lignes) + "\n")

    print(f"{len(uniques)} articles, {len(nouveaux)} nouveaux. " + ", ".join(f"{e['nom']}: {'ok' if e['ok'] else 'erreur'}" for e in etat))

if __name__ == "__main__":
    main()
