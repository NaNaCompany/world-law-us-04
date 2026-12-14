"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-04/'
RELEASE='source-releases/us-title22-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==2984 and len(olddocs)==2228 and registry['documents']==olddocs+docs and registry['totalDocuments']==5212 and registry['distinctRetainedBodyHashes']==5193
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='b32a3f11c414692faa7e0d5fa81ba1d7d5f546774c674181164d0f1950be72c0'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title22.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title22-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files']
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
import base64
oldmanifest=__import__('json').loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==22 and d['repository']=='world-law-us-04' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 22 source release</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata, not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">'+escape(d['ownSectionEnactmentScope'])+'</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:context+='<p class="scope"><strong>Partial reproduction.</strong> '+escape(d['sourceExcerptReason'])+' <a href="'+escape(d['sourcePage'])+'">Official source</a> · <a href="'+escape(d['sourceData'])+'">Official source XML</a>.</p>'
 if d['retainedInlineFactualRepealNotices']:context+='<details class="source-facts"><summary>Source annotations</summary><p>Original repeal labels are retained as factual source annotations. Operative clauses, siblings and tails remain preserved; an entire mixed container is not classified as a repeal notice.</p></details>'
 if d.get('retainedInlineFactualActIdentifierReferences'):context+='<details class="source-facts"><summary>Source identifier presentation</summary><p>The bracketed Act identifier retains its original XML dash. This identifier is not a repeal notice. A separately recorded official HTML presentation comparison does not change the original paragraph, source characters or operative text.</p></details>'
 if d.get('retainedInlineFactualAppendixRepealNotices'):context+='<details class="source-facts"><summary>Appendix notice</summary><p>The original bold Appendix A repeal notice and its dash are retained. Its separately bounded citation comparison does not reclassify the surrounding operative civil-liability definition or change source hierarchy, siblings or tails.</p></details>'
 if d.get('officialIndexAddressAlias'):context+='<p class="scope">The official source URL uses an ASCII hyphen; this page preserves the original en dash in the source identifier and section number. This is an address alias only.</p>'
 previous=d.get('crossExistingSameWordingDifferentContext')
 if previous:
  label='The same legislative text is classified in more than one code title; this is not a separate enactment.' if previous['contextClassification']=='same-enactment-different-code-classification' else 'The same wording appears in other statutory contexts.'
  context+='<p class="scope">'+label+' '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in previous['previousSources'])+'. Original identities, citations and context are retained; no extra unique wording is claimed.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">The same words occur in separately identified statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Original citations and context are preserved.</p>'
 historical=d.get('historicalChapterEdition')
 if historical:
  h=historical['historicalChapter'];assert historical['differentSourceUnitsAndDatesExplicit'] and not historical['sectionBySectionEquivalenceClaimed']
  context+='<p class="scope"><a href="'+escape(h['canonicalUrl'])+'">Earlier 2024 chapter edition</a> · Laws in effect as of '+escape(h['historicalLawsInEffectAsOf'])+'. Historical chapter unit; this page is a separate 2026-release section snapshot. Dates, units, coverage and wording may differ. Section-by-section equivalence and current legal force are not asserted.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)




languages={'ko':('','미국 법령'),'en':('en/','United States legal texts'),'zh':('zh/','美国法律资料'),'es':('es/','Textos jurídicos de Estados Unidos')}
scopes={
'ko':'Title 22 영어 원문 조문·판본 2,984건. 편 전체를 제정한 법률이 아닌 non-positive-law 편집본입니다. 개별 시행일·현행 적용은 별도로 보증하지 않습니다. 표 5개를 생략한 3페이지는 부분 재현입니다. 본문 없는 상태 508블록과 주석 내 조문 522개는 본문 수에서 제외합니다. 과거 2024년판 19장은 보존하며 같은 장의 새 조문 251건에서 연결합니다. 장·조문 단위와 날짜가 다르므로 동일 조문의 직접 대응 판본으로 단정하지 않습니다.',
'en':'2,984 original English Title 22 snapshots from a non-positive-law compilation. Individual commencement and current applicability are not independently certified. Five omitted tables make three pages partial. The 508 empty status blocks and 522 note-contained sections are not body pages. Nineteen 2024 chapter editions are preserved and linked from 251 new section snapshots. Dates and source units differ; section-by-section equivalence is not asserted.',
'zh':'第22编英语原文2,984份，非整编制定法汇编。不单独保证各条生效日及现行适用。省略5张表格的3页标为部分再现。508个空状态区块及注释内522条不计正文。保留19个2024年版章级页面，并从251个新条文链接；日期及单位不同，不推定逐条对应。',
'es':'2.984 textos originales en inglés del Título 22, una compilación no promulgada como título completo. No se certifican la vigencia individual ni la aplicabilidad actual. Cinco tablas omitidas hacen parciales tres páginas. Los 508 bloques vacíos y las 522 secciones en notas no son páginas de texto propio. Se conservan 19 capítulos de 2024, enlazados desde 251 secciones nuevas. Las fechas y unidades difieren; no se afirma equivalencia sección por sección.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English'+(' · Partial reproduction' if d['officialSourceExcerpt'] else '')+'</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==2
packages=[('source-releases/us-title20-pl119-154-20261215/','Title 20 · Education',1564),('source-releases/us-title21-pl119-154-20261215/','Title 21 · Food and Drugs',664),(RELEASE,'Title 22 · Foreign Relations and Intercourse',2984)]
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">5,212 original English code-section snapshots from three non-positive-law title packages: Titles 20–22 · Online@119-154. 5,193 retained body hashes. Nine pages are partial because tables are omitted. Interface language does not translate original legal bodies. Original credits, editions, hierarchy and historical fiscal periods remain. No completeness, current-force, current-funding or current-applicability certification.</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+title+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2, 12–15</a> · <a href="https://nanalab.kr/world-law-us-03/">Titles 16–19 and Title 18 Appendix</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title 22 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 22 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title22-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate original English legal bodies. XML created 2026-11-05T02:00:20; release current-through label 2026-12-02. These dates are distinct from individual commencement. Original source identities, credits and contexts remain; the compilation is not certified an enacted whole title.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities, credits and editions retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title 22 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and <a href="https://www.govinfo.gov/about/policies">government publication policies</a> were checked for the retained federal legislative wording. Government hosting alone is not a license of underlying private, foreign or editorial works. Actual referenced filings, private licenses, copyrighted works, trademarks, trade secrets and external documents are not reproduced or licensed.</p><p>Retain the original qualified hierarchy, attributes, numbering, tails, 56 items, six subitems, ten level containers and the operative proviso in section 4225. Preserve all 339 original en-dash identities despite official ASCII address aliases. The 72 bounded factual fields contain 73 comparison references; section 4858(b) has a separately identified additional-history citation, not an inferred second repeal or amendment. Preserve 15 literal Revised Statutes credits without invented dates or Act links.</p><p>Five normative tables in three pages are omitted at their exact source positions. These pages are explicitly partial. Notes, figures, tables and formulas are omitted and marked. Do not reconstruct the 508 empty status blocks or the 522 sections inside notes. Eligible enacted notes remain separate intake candidates. Preserve nine same-prose groups and three cross-old groups with their distinct credits and contexts.</p><p>Nineteen older 2024 chapter pages remain unchanged. Their links from 251 new section snapshots identify a different source unit and edition; section-by-section equivalence or current force is not certified.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 22 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title 22',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==5231;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==2988;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections': 5212, 'distinctSourceIdentifiers': 5212, 'sourceSnapshotRecords': 5212, 'sourceTitlePackages': 3, 'codeTitlePackages': 3, 'appendixPackages': 0, 'compiledActSections': 0, 'federalCourtRules': 0, 'localNormativeBodyDocuments': 5203, 'sourceExcerptDocuments': 9, 'tableExcerptDocuments': 9, 'figureExcerptDocuments': 0, 'localLawDocuments': 5212, 'localHtmlPages': 5231, 'sitemapUrls': 5231, 'immutableReleaseSitemapURLs': 5224, 'noteContainedSectionsNotCounted': 653, 'emptyStatusOnlySourceBlocksNotCounted': 1066, 'ruleReferencePlaceholdersNotCounted': 0, 'externalScheduleReferencesNotCounted': 0}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':2984,'codeSectionSnapshots':2984,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':2988}],'sourceScope':'5,212 original English code snapshots from three non-positive-law packages, Titles 20–22. Preserve credits, editions, contexts, fiscal periods, source-language wording and historical editions. Nine pages omit tables and are partial. No completeness, current-force, current-funding, human-review, indexing or ad-delivery certification.','newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-04','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==5231 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':5231,'sourceSnapshots':5212,'newSourceSnapshots':2984,'newFixedSitemapURLs':2988,'protectedFilesUnchanged':4488,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
