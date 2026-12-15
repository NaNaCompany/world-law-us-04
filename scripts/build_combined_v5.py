"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-04/'
RELEASE='source-releases/us-title24-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==59 and len(olddocs)==5361 and registry['documents']==olddocs+docs and registry['totalDocuments']==5420 and registry['distinctRetainedBodyHashes']==5401
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='7e7b6f3b7e40d5843ebdfed45a799d62b9b6d06cd0251231f526ce1e2441e36a'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title24.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title24-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files']
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
import base64
oldmanifest=__import__('json').loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==24 and d['repository']=='world-law-us-04' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 24 source release</a>'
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
scopes={'ko': 'Title 24 영어 원문 조문·판본 59건. 이 편은 non-positive-law compilation입니다. 편 전체의 일괄 제정을 주장하지 않으며 원래 법률 인용·판본·개별 시행일을 구별합니다. 본문 없는 상태 103블록은 본문 수에서 제외합니다. 규범적 표·그림·수식 생략은 없습니다. 주석은 원래 위치에서 생략합니다. R.S. 인용의 명시되지 않은 날짜는 추정하지 않습니다.', 'en': '59 original English Title 24 snapshots from a non-positive-law compilation. No title-wide enactment is asserted. Preserve original statutory credits, editions and individual commencement distinctions. The 103 empty status blocks are not body pages. No normative tables, figures or formulas are omitted. Notes are omitted at marked source positions. Undated Revised Statutes credits remain literal without inferred dates.', 'zh': '第24编英语原文59份，属于非整编制定的法律汇编。不主张整编一次性制定。保留原始法律引文、版本和各条生效日期的区别。103个空状态区块不计正文。正文没有需省略的规范性表格、图片或公式。注释在原位置标示省略。未载日期的R.S.引文不推定制定日期。', 'es': '59 textos originales en inglés del Título 24, una compilación no promulgada íntegramente como derecho positivo. No se afirma una promulgación de todo el título. Se distinguen citas legislativas originales, ediciones y vigencia individual. Los 103 bloques vacíos no son páginas de texto propio. No se omiten tablas, figuras ni fórmulas normativas. Las notas se omiten en posiciones señaladas. No se infieren fechas para citas de Revised Statutes sin fecha.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English · Non-positive-law compilation</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==4
packages=[('source-releases/us-title20-pl119-154-20261215/','Title 20 · Education · Non-positive-law compilation',1564),('source-releases/us-title21-pl119-154-20261215/','Title 21 · Food and Drugs · Non-positive-law compilation',664),('source-releases/us-title22-pl119-154-20261215/','Title 22 · Foreign Relations and Intercourse · Non-positive-law compilation',2984),('source-releases/us-title23-pl119-154-20261215/','Title 23 · Highways · Positive-law title',149),(RELEASE,'Title 24 · Hospitals and Asylums · Non-positive-law compilation',59)]
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">5,420 original English code-section snapshots, 5,401 retained body hashes, Online@119-154. Titles 20, 21, 22 and 24 are non-positive-law compilations; Title 23 is a positive-law title. Nine earlier pages are partial because tables are omitted. Interface language does not translate original legal bodies. Preserve original credits, editions, hierarchy and historical fiscal periods. No completeness, individual current-force, current-funding or current-applicability certification.</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+escape(title)+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2, 12–15</a> · <a href="https://nanalab.kr/world-law-us-03/">Titles 16–19 and Title 18 Appendix</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title 24 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 24 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title24-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate original English bodies. XML created 2025-09-29T11:07:19; release current-through label 2026-12-02. These dates are distinct from individual commencement. Original source identities, legislative credits and statutory contexts remain.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities, credits and editions retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title 24 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and <a href="https://www.govinfo.gov/about/policies">government publication policies</a> were checked for the retained federal legislative wording. Government hosting alone does not license private, foreign or editorial works. The statutory accreditation reference in <a href="https://uscode.house.gov/us/usc/119-154/t24/s225/">24 U.S.C. 225</a> does not reproduce or license actual Joint Commission standards, accreditation manuals, clinical records, patient data or private submissions.</p><p>All 59 own bodies, headings and credits matched actual official HTML. This is a non-positive-law compilation, with no title-wide enactment assertion. Three pure literal Revised Statutes credits and two composite Revised Statutes plus later-Act credits remain as observed. Do not infer an undated Revised Statutes enactment date from a later Act date. XML creation, release, retrieval, individual enactment, amendment and commencement are distinct.</p><p>The 103 empty status blocks are not reconstructed. No normative media is omitted from the 59 own bodies. Notes, figures, tables and formulas are omitted at marked source positions where present. Original English differs from separately labeled LLM machine translations. No national completeness, individual current-force, current medical applicability, current-funding, human-review, government endorsement, indexing or ad-delivery guarantee.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 24 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title 24',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==5449;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==63;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections': 5420, 'distinctSourceIdentifiers': 5420, 'sourceSnapshotRecords': 5420, 'sourceTitlePackages': 5, 'codeTitlePackages': 5, 'positiveLawTitlePackages': 1, 'nonPositiveLawTitlePackages': 4, 'appendixPackages': 0, 'compiledActSections': 0, 'federalCourtRules': 0, 'localNormativeBodyDocuments': 5411, 'sourceExcerptDocuments': 9, 'tableExcerptDocuments': 9, 'figureExcerptDocuments': 0, 'localLawDocuments': 5420, 'localHtmlPages': 5449, 'sitemapUrls': 5449, 'immutableReleaseSitemapURLs': 5440, 'noteContainedSectionsNotCounted': 681, 'emptyStatusOnlySourceBlocksNotCounted': 1192, 'ruleReferencePlaceholdersNotCounted': 0, 'externalScheduleReferencesNotCounted': 0}
publication={**release['previousPublication'],'sourceFamily':release['sourceFamily'],'sourceFamilies':release['sourceFamilies'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':59,'codeSectionSnapshots':59,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':63}],'sourceScope':'5,420 original English code snapshots from five packages. Titles 20, 21, 22 and 24 are non-positive-law compilations; Title 23 is a positive-law title. Preserve credits, editions, contexts, fiscal periods, original wording and history. Nine earlier pages omit tables and are partial. No completeness, individual current-force, current-funding, human-review, indexing or ad-delivery certification.','newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-04','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==5449 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':5449,'sourceSnapshots':5420,'newSourceSnapshots':59,'newFixedSitemapURLs':63,'protectedFilesUnchanged':10788,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
