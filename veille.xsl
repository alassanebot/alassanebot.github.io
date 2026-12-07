<?xml version="1.0" encoding="UTF-8"?>
<!-- Mise en page du flux RSS quand on l'ouvre dans un navigateur.
     Les lecteurs RSS (Feedly, Inoreader…) ignorent ce fichier et lisent le flux normalement. -->
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
<xsl:output method="html" encoding="UTF-8" indent="yes"/>
<xsl:template match="/rss/channel">
<html lang="fr">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title><xsl:value-of select="title"/></title>
<style>
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;background:#f6f5f8;color:#1d1b22;line-height:1.5}
.wrap{max-width:820px;margin:0 auto;padding:40px 20px 60px}
.bandeau{padding:18px 20px;border-radius:16px;background:#fff;border:1px solid #e2dfe8;margin-bottom:28px}
.bandeau b{display:block;font-size:15px;margin-bottom:4px}
.bandeau p{margin:0;font-size:14.5px;color:#5b5866}
.adresse{margin-top:12px;display:flex;gap:8px;flex-wrap:wrap}
.adresse code{flex:1;min-width:0;overflow-wrap:anywhere;padding:9px 12px;border-radius:10px;background:#f1eff5;font-size:13.5px}
.btn{display:inline-flex;align-items:center;height:38px;padding:0 14px;border-radius:999px;background:#1d1b22;color:#fff;text-decoration:none;font-weight:600;font-size:14px}
.btn.clair{background:#fff;color:#1d1b22;border:1.5px solid #c9c4d3}
h1{font-size:clamp(28px,5vw,40px);line-height:1.1;letter-spacing:-.02em;margin:0 0 6px}
.sous{color:#5b5866;margin:0 0 22px}
ul{list-style:none;margin:0;padding:0}
li{padding:16px 0;border-top:1px solid #e2dfe8}
li a{color:#1d1b22;font-weight:650;text-decoration:none;font-size:17px}
li a:hover{text-decoration:underline;text-decoration-color:#b4234a;text-underline-offset:3px}
.meta{margin-top:4px;font-size:13.5px;color:#5b5866}
.retour{margin-top:28px}
</style>
</head>
<body>
<div class="wrap">
<div class="bandeau">
<b>Ceci est un flux RSS</b>
<p>Pour recevoir les nouveaux articles automatiquement, copie cette adresse dans ton lecteur RSS, ou ouvre-la directement dans Feedly ou Inoreader.</p>
<div class="adresse">
<code><xsl:value-of select="*[local-name()='link' and @rel='self']/@href"/></code>
<a class="btn" href="https://feedly.com/i/subscription/feed%2Fhttps%3A%2F%2Falassanebot.github.io%2Fveille.xml" target="_blank" rel="noopener">Feedly</a>
<a class="btn clair" href="https://www.inoreader.com/?add_feed=https%3A%2F%2Falassanebot.github.io%2Fveille.xml" target="_blank" rel="noopener">Inoreader</a>
</div>
</div>
<h1><xsl:value-of select="title"/></h1>
<p class="sous"><xsl:value-of select="description"/></p>
<ul>
<xsl:for-each select="item">
<li>
<a href="{link}" target="_blank" rel="noopener"><xsl:value-of select="title"/></a>
<div class="meta"><xsl:value-of select="source"/> · <xsl:value-of select="substring(pubDate,1,16)"/></div>
</li>
</xsl:for-each>
</ul>
<p class="retour"><a class="btn clair" href="./#veille">Retour à la page Veille du portfolio</a></p>
</div>
</body>
</html>
</xsl:template>
</xsl:stylesheet>
