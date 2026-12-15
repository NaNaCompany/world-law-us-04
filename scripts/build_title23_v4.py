"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-04/'
RELEASE='source-releases/us-title23-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==149 and len(olddocs)==5212 and registry['documents']==olddocs+docs and registry['totalDocuments']==5361 and registry['distinctRetainedBodyHashes']==5342
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='f1941bcb44993945e150ef1769d0954a32fdb32fa853287dc4373d4e3a28a509'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title23.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title23-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files']
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
import base64
oldmanifest=__import__('json').loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==23 and d['repository']=='world-law-us-04' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 23 source release</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata, not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}

 fact=d['titleCodificationFact'];assert fact['publicLaw']=='85-767' and fact['date']=='1958-08-27' and not fact['individualCommencementInferred']
 facts['Title codification (not individual commencement)']='Public Law 85-767, section 1, 1958-08-27, 72 Stat. 885'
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
'ko':'Title 23 영어 원문 조문·판본 149건. 이 편은 Pub. L. 85-767, §1, 1958-08-27, 72 Stat. 885로 제정된 positive-law 편입니다. 이후 개별 제정·개정, XML 생성, release 기준, 취득 시각과 개별 시행일을 구별합니다. 현재 모든 조문을 1958년 제정으로 간주하지 않습니다. 본문 없는 상태 23블록과 주석 내 조문 28개는 본문 수에서 제외합니다. 149개 본문에는 생략할 규범적 표·그림·수식이 없습니다. 편집 주석은 원래 위치에서 생략합니다.',
'en':'149 original English positive-law Title 23 snapshots. The title was codified by Public Law 85-767, section 1, August 27, 1958, 72 Stat. 885. Later individual enactments and amendments, XML creation, release, retrieval and individual commencement are distinct. Not all current provisions are assigned to 1958. The 23 empty status blocks and 28 note-contained sections are not body pages. The 149 retained bodies contain no normative tables, figures or formulas. Editorial notes are omitted at marked source positions.',
'zh':'第23编英语原文149份。本编依据Pub. L. 85-767第1条于1958-08-27制定，载于72 Stat. 885。区分整编制定、后续各条制定及修订、XML生成、版本基准、获取时间和个别生效日，不将所有现行条文视为1958年制定。23个空状态区块及注释内28条不计正文。149份正文没有需省略的规范性表格、图片或公式。编辑注释在原位置标示省略。',
'es':'149 textos originales en inglés del Título 23 promulgado como derecho positivo por la Ley Pública 85-767, sección 1, de 27 de agosto de 1958, 72 Stat. 885. Las promulgaciones y modificaciones posteriores, la creación XML, la edición, la consulta y la vigencia individual se distinguen. No se atribuyen todas las disposiciones actuales a 1958. Los 23 bloques vacíos y las 28 secciones en notas no son páginas de texto propio. Los 149 textos no contienen tablas, figuras ni fórmulas normativas. Las notas editoriales se omiten en posiciones señaladas.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English · Positive-law title</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==3
packages=[('source-releases/us-title20-pl119-154-20261215/','Title 20 · Education · Non-positive-law compilation',1564),('source-releases/us-title21-pl119-154-20261215/','Title 21 · Food and Drugs · Non-positive-law compilation',664),('source-releases/us-title22-pl119-154-20261215/','Title 22 · Foreign Relations and Intercourse · Non-positive-law compilation',2984),(RELEASE,'Title 23 · Highways · Positive-law title',149)]
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">5,361 original English code-section snapshots, 5,342 retained body hashes, Online@119-154. Titles 20–22 are non-positive-law compilations; Title 23 is a positive-law title. Nine earlier pages are partial because tables are omitted. Interface language does not translate original legal bodies. Preserve original credits, editions, hierarchy and historical fiscal periods. No completeness, individual current-force, current-funding or current-applicability certification.</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+escape(title)+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2, 12–15</a> · <a href="https://nanalab.kr/world-law-us-03/">Titles 16–19 and Title 18 Appendix</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title 23 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 23 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title23-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate original English bodies. XML created 2026-09-09T11:04:58; release current-through label 2026-12-02. These dates are distinct from individual commencement. Original source identities, legislative credits and statutory contexts remain.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities, credits and editions retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title 23 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and <a href="https://www.govinfo.gov/about/policies">government publication policies</a> were checked for the retained federal legislative wording. Government hosting alone is not a license of private, foreign or editorial works. References to planning products, environmental documents, licenses, charging standards, proprietary information or data do not reproduce or license those underlying materials.</p><p>The actual <a href="https://uscode.house.gov/us/usc/119-154/t23/frontmatter/">official front matter</a> and <a href="https://uscode.house.gov/us/usc/119-154/t23/s101/">section 101 original credit</a> independently identify Public Law 85-767, section 1, August 27, 1958, 72 Stat. 885. The XML enactment sentence and front-matter factual citations are not equated or rewritten. HTML anchor spacing is compared only in the bounded factual credit. The 1958 codification does not assign all current sections to one enactment date or certify individual current commencement.</p><p>All 149 own bodies, headings and credits matched actual official HTML. Preserve 117 items, four subitems and the exact qualified hierarchy, attributes, numbers, words and tails. Twenty-three empty status blocks and 28 note-contained sections are not reconstructed. Forty-nine foreign XHTML nodes occur wholly inside omitted editorial notes. No normative media is omitted from the 149 new bodies. Notes, figures, tables and formulas are omitted at marked source positions where present. Original English differs from separately labeled LLM machine translations. No national completeness, individual current-force, current-funding, human-review, government endorsement, indexing or ad-delivery guarantee.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 23 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title 23',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==5385;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==153;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections': 5361, 'distinctSourceIdentifiers': 5361, 'sourceSnapshotRecords': 5361, 'sourceTitlePackages': 4, 'codeTitlePackages': 4, 'positiveLawTitlePackages': 1, 'nonPositiveLawTitlePackages': 3, 'appendixPackages': 0, 'compiledActSections': 0, 'federalCourtRules': 0, 'localNormativeBodyDocuments': 5352, 'sourceExcerptDocuments': 9, 'tableExcerptDocuments': 9, 'figureExcerptDocuments': 0, 'localLawDocuments': 5361, 'localHtmlPages': 5385, 'sitemapUrls': 5385, 'immutableReleaseSitemapURLs': 5377, 'noteContainedSectionsNotCounted': 681, 'emptyStatusOnlySourceBlocksNotCounted': 1089, 'ruleReferencePlaceholdersNotCounted': 0, 'externalScheduleReferencesNotCounted': 0}
publication={**release['previousPublication'],'sourceFamily':release['sourceFamily'],'sourceFamilies':release['sourceFamilies'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':149,'codeSectionSnapshots':149,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':153}],'sourceScope':'5,361 original English code snapshots from four packages. Titles 20–22 are non-positive-law compilations; Title 23 is a positive-law title. Preserve credits, editions, contexts, fiscal periods, original wording and history. Nine earlier pages omit tables and are partial. No completeness, individual current-force, current-funding, human-review, indexing or ad-delivery certification.','newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-04','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==5385 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':5385,'sourceSnapshots':5361,'newSourceSnapshots':149,'newFixedSitemapURLs':153,'protectedFilesUnchanged':10473,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
