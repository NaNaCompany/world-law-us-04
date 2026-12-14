"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-04/'
RELEASE='source-releases/us-title20-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
assert len(docs)==1564 and registry['documents']==docs and registry['distinctRetainedBodyHashes']==1556
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='17afec9891bf7880a4fb9c904946872f697559dddadc3eba720de634b827459e'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title20.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title20-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
pages={}
for j,d in enumerate(docs):
 assert d['codeTitle']==20 and d['repository']=='world-law-us-04' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 20 source release</a>'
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
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)




languages={'ko':('','미국 법령'),'en':('en/','United States legal texts'),'zh':('zh/','美国法律资料'),'es':('es/','Textos jurídicos de Estados Unidos')}
scopes={
'ko':'Title 20 영어 원문 조문·판본 1,564건. Non-positive-law 편집본이며 편 전체의 제정일·개별 시행일·현재 예산을 추정하지 않습니다. 표 9개를 생략한 4페이지는 부분 재현입니다. 본문 없는 상태 465블록과 주석 내 조문 92개는 본문 수에서 제외합니다. 원문의 조문 번호·연도·회계기간·출처 인용을 보존합니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 전수 수록이나 현재 효력을 보증하지 않습니다.',
'en':'1,564 original English Title 20 snapshots from a non-positive-law compilation. No title-wide enactment, individual commencement or current appropriation is inferred. Nine omitted tables make four pages partial reproductions. The 465 empty status blocks and 92 note-contained sections are not own body pages. Original numbers, credits and fiscal periods remain. Notes and media are omitted at marked positions. No completeness or current-force certification.',
'zh':'第20编英语原文1,564份，属于非实定法汇编。不推定全编制定日、各条生效日或现行拨款。9张表格被省略，4页标为部分再现。465个空状态区块及注释内92条不计正文。保留原始编号、引文及财政期间。注释和媒体在标示位置省略。不保证完整收录或当前效力。',
'es':'1.564 textos originales en inglés del Título 20, compilación no promulgada como título completo. No se infieren promulgación de todo el título, vigencia individual ni asignaciones actuales. Nueve tablas omitidas hacen parciales cuatro páginas. Los 465 bloques de estado sin texto y 92 secciones en notas no cuentan como texto propio. Se conservan números, citas y períodos fiscales. Notas y medios se omiten en posiciones marcadas. Sin garantía de cobertura completa ni vigencia actual.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English'+(' · Partial reproduction' if d['officialSourceExcerpt'] else '')+'</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">'+scopes[lang]+'</p><p>Interface language does not translate original English legal bodies.</p><p><a href="'+BASE+RELEASE+path+'">Title 20 · Education · Online@119-154</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a></p><ol>'+items+'</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2,12–15</a> · <a href="https://nanalab.kr/world-law-us-03/">Titles 16–19 and Title 18 Appendix</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 20 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title20-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate original English legal bodies. XML created 2026-04-17T11:13:45; release current-through label 2026-12-02. Neither is an independently certified commencement date. Nine literal R.S. credits have no invented dates or references. Source fiscal periods do not certify current funding.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities, credits and editions are retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title 20 source and reuse</h1><p>1,564 original English code snapshots from OLRC Online@119-154. This non-positive-law compilation is not asserted an enacted whole title. Individual credits, XML creation, release, retrieval, commencement and current funding are distinct. Nine literal R.S. credits contain no date or XML ref; none is invented.</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and <a href="https://www.govinfo.gov/about/policies">government publication policies</a> were checked for federal legislative wording. Government hosting alone does not license covered-author, contractor, private or transferred-copyright works. Private textbooks, instructional materials, certificates, accessible-format copies, student data, manufacturing data, private works and transferred rights are not copied or licensed. Statutory Department authority to acquire private rights is not a public license for underlying works.</p><p>Original qualified tags, numbers, item/subitem hierarchy and the operative section5510(c) proviso are preserved.154 observed official address aliases retain en-dash source identifiers and numbers. Seventeen bounded factual history fields have18 comparison-only references, including one separately identified renumbering citation; all original characters and operative context remain unchanged. SourceCredit comparisons are separate. Nine normative tables in four records are omitted at original positions and explicitly partial. Notes and media are omitted and marked.465 empty status blocks and92 note-contained sections are not reconstructed bodies.</p><p>Six same-prose groups and one cross-old appropriation group preserve distinct credits, statutory purposes and program/fiscal periods.1,555 exact retained wordings are new to the prior US directory; this is not1,564 independent whole Acts. Source fiscal periods, including2005–2010 and2009plus-five-years, do not certify current appropriations. Eligible enacted notes remain separate intake candidates. Original English differs from separately labeled LLM machine translations. No national completeness, current legal force, current appropriation, government endorsement, human legal/translation review, indexing or advertising delivery is certified.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 20 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title 20',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==1573;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==1568;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':1564,'distinctSourceIdentifiers':1564,'sourceSnapshotRecords':1564,'sourceTitlePackages':1,'codeTitlePackages':1,'appendixPackages':0,'compiledActSections':0,'federalCourtRules':0,'localNormativeBodyDocuments':1560,'sourceExcerptDocuments':4,'tableExcerptDocuments':4,'figureExcerptDocuments':0,'localLawDocuments':1564,'localHtmlPages':1573,'sitemapUrls':1573,'immutableReleaseSitemapURLs':1568,'noteContainedSectionsNotCounted':92,'emptyStatusOnlySourceBlocksNotCounted':465,'ruleReferencePlaceholdersNotCounted':0,'externalScheduleReferencesNotCounted':0}
publication={'repository':'world-law-us-04','counts':counts,'asOf':release['asOf'],'sourceFamily':registry['sourceFamily'],'sourceFamilies':registry['sourceFamilies'],'immutableReleaseDirectories':[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':1564,'codeSectionSnapshots':1564,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':1568}],'sourceScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-04','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()]
assert len(pages)==1573 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':1573,'sourceSnapshots':1564,'newFixedSitemapURLs':1568,'candidateBytesBeforeValidator':sum(sizes),'largestFileBytes':max(sizes),'projectGuardBytes':700000000,'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
