"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-04/'
RELEASE='source-releases/us-title21-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==664 and len(olddocs)==1564 and registry['documents']==olddocs+docs and registry['totalDocuments']==2228 and registry['distinctRetainedBodyHashes']==2218
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='d6d60e1ea1952c6e06eb5d1e016705ef05df9b21aee7ba1edfebe5680df1ae12'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title21.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title21-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files']
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
import base64
oldmanifest=__import__('json').loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==21 and d['repository']=='world-law-us-04' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 21 source release</a>'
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
'ko':'Title 21 영어 원문 조문·판본 664건. Non-positive-law 편집본이며 편 전체 제정일·개별 시행일·현행 의료/규제 적용을 추정하지 않습니다. 표 2개를 생략한 2페이지는 부분 재현입니다. 표 안의 각주 5문단도 생략합니다. 본문 없는 상태 93블록과 주석 내 조문 39개는 본문 수에서 제외합니다. 원문 번호·출처·계층을 보존합니다. 실제 사적 약전·ISO 기준·제출 자료·비밀 정보는 복제하지 않습니다.',
'en':'664 original English Title 21 snapshots from a non-positive-law compilation. No title-wide enactment,individual commencement or current medical/regulatory applicability is certified. Two tables make two pages partial;five source-bound table-footer paragraphs are omitted with their table. The93empty status blocks and 39note-contained sections are not body pages. Original numbers,credits and hierarchy remain. No actual private compendia,ISO standards,submissions or confidential data are reproduced.',
'zh':'第21编英语原文664份，非整编制定法汇编。不推定整编制定日、各条生效日或现行医疗及监管适用。省略2张表格，2页标为部分再现；表内5段脚注一并省略。93个空状态区块及注释内39条不计正文。保留原始编号、引文及层级。不复制实际私人药典、ISO标准、申报资料或机密数据。',
'es':'664 textos originales en inglés del Título21,compilación no promulgada como título completo. No se certifican promulgación de todo el título,vigencia individual ni aplicación médica oregulatoria actual. Dos tablas omitidas hacen parciales dos páginas;cinco notas de tabla también se omiten. Los93bloques vacíos y39secciones en notas no son páginas de texto propio. Se conservan números,citas yjerarquía. No se copian compendios privados,normasISO,expedientes nidatos confidenciales.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English'+(' · Partial reproduction' if d['officialSourceExcerpt'] else '')+'</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==1
packages=[('source-releases/us-title20-pl119-154-20261215/','Title 20 · Education',1564),(RELEASE,'Title 21 · Food and Drugs',664)]
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">2,228 original English code-section snapshots from two non-positive-law title packages:Title 20 and Title 21 · Online@119-154. 2,218 retained body hashes. Six pages are partial because tables are omitted. Interface language does not translate original legal bodies. Original credits,editions,hierarchy andhistorical fiscal periods remain. No completeness,current-force,current funding or current medical/regulatory applicability certification.</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+title+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2,12–15</a> · <a href="https://nanalab.kr/world-law-us-03/">Titles 16–19 and Title 18 Appendix</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title 21 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 21 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title21-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate original English legal bodies. XML created 2026-11-05T02:00:09;release current-through label 2026-12-02. These dates are distinct from individual commencement. Original source identity,credits and context remain;the compilation is not certified an enacted whole title.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities,credits and editions retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title 21 source and reuse</h1><p>664 original English federal code snapshots from OLRC Online@119-154. Non-positive-law compilation. No title-wide enactment,individual commencement,current medical/regulatory applicability or current appropriation is certified. Original enactment credits,XMLcreation,release,retrieval andindividual legal operation remain distinct.</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and <a href="https://www.govinfo.gov/about/policies">government publication policies</a> were checked for the federal legislative wording. Government hosting is not a blanket license for private works. Statutory references to USP/Homoeopathic Pharmacopoeia/National Formulary,ISO quality standards,master files,clinical submissions,licensing,trademarks,trade secrets or confidential information do not reproduce or license those underlying works,data,standards,monographs,testmethods,labels orsubmissions.</p><p>Original qualified tags,numbers,195items,39subitems,11level containers and two operative provisos remain. Ninety-four observed official address aliases retain original en-dash identifiers andnumbers. Nineteen bounded factual history fields contain20comparison-only references,including one amendment citation. A range-repeal heading retains source footnote ref2 while the attached editorial note is omitted at its own source position. Parent containers,operative siblings,continuations and tails remain unchanged.</p><p>Two normative tables in two pages are wholly omitted at their source positions. One XML table has five footer paragraphs which official HTML places after the table;their exact source/HTMLbindings were independently compared and the full source table including footer is omitted. These pages are explicitly partial. Notes,figures,tables andformulas are omitted and marked. Ninety-three empty status blocks and 39note-contained sections are not reconstructed body pages. Eligible enacted notes remain separate intake candidates.</p><p>Two same-prose groups and two cross-old groups preserve distinct legislative credits andstatutory contexts;660exact wordings are new to the prior US directory,not664independent whole Acts. Original English differs from separately labeled LLM machine translations. No national completeness,current force,current funding,human legal/translation review,government endorsement,indexing or advertising delivery guarantee.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 21 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S.Code Title 21',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==2242;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==668;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':2228,'distinctSourceIdentifiers':2228,'sourceSnapshotRecords':2228,'sourceTitlePackages':2,'codeTitlePackages':2,'appendixPackages':0,'compiledActSections':0,'federalCourtRules':0,'localNormativeBodyDocuments':2222,'sourceExcerptDocuments':6,'tableExcerptDocuments':6,'figureExcerptDocuments':0,'localLawDocuments':2228,'localHtmlPages':2242,'sitemapUrls':2242,'immutableReleaseSitemapURLs':2236,'noteContainedSectionsNotCounted':131,'emptyStatusOnlySourceBlocksNotCounted':558,'ruleReferencePlaceholdersNotCounted':0,'externalScheduleReferencesNotCounted':0}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':664,'codeSectionSnapshots':664,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':668}],'sourceScope':'2228originalEnglishcode snapshots from two non-positive-law packages,Title20andTitle21. Credits,versions,contexts,fiscal periods andsource-language wording remain. Six pages omit tables andare partial. No national completeness,currentforce,current medical/regulatory applicability,current appropriation,humanreview,indexing orad-delivery certification.','newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-04','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==2242 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':2242,'sourceSnapshots':2228,'newSourceSnapshots':664,'newFixedSitemapURLs':668,'protectedFilesUnchanged':3143,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
