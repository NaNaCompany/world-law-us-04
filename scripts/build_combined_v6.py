"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-04/'
RELEASE='source-releases/us-title25-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==1184 and len(olddocs)==5420 and registry['documents']==olddocs+docs and registry['totalDocuments']==6604 and registry['distinctRetainedBodyHashes']==6583
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='ae0d10fe09b216bb4b1b53bd980baa574d894648860790e3c52ef06b9d1372b9'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title25.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title25-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files']
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
import base64
oldmanifest=__import__('json').loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==25 and d['repository']=='world-law-us-04' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 25 source release</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata, not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}

 if d['ownSourceCreditAbsent']:
  support=d['separateUnderlyingActAuthority'];assert d['sourceIdentifier']=='/us/usc/t25/s5807' and d['sourceCredit']=='' and support['publicLaw']=='116-174' and support['section']=='8' and not d['originalSourceCreditInventedOrRestored']
  facts['Original legislative citation']='Not provided in the original official XML or HTML; no credit is invented or restored.'
  facts['Separate underlying Act evidence (not original source credit)']='Public Law 116-174, section 8, October 20, 2020, 134 Stat. 847; original fiscal years 2020 through 2024 remain historical.'
  facts['Separate official Act source']=support['officialHTTP']['url']
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k in ['Official source','Separate official Act source'] else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">'+escape(d['ownSectionEnactmentScope'])+'</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d.get('embeddedStatutoryModel'):context+='<p class="scope">The statutory model contract remains within section 5329. Its embedded SECTION 1 and original identifier are preserved; they do not create a second Code section 1 page. No executed contract or actual funding attachments are reproduced.</p>'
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
'ko':'Title 25 영어 원문 조문·판본 1,184건. non-positive-law compilation입니다. 표를 생략한 §5502는 부분 재현입니다. 본문 없는 상태 1,215블록과 주석 내 조문 95개는 본문 수에서 제외합니다. §5329의 법정 표준계약서는 그 조문 안에 보존하며 내부 SECTION 1을 별도 법전 조문으로 세지 않습니다. §5807 원본에는 출처 인용이 없으므로 복원하지 않고 공식 원법 확인 근거를 별도 표시합니다.',
'en':'1,184 original English non-positive-law Title 25 snapshots. Section 5502 is partial because one table is omitted. The 1,215 empty status blocks and 95 note-contained sections are not body pages. The statutory model remains within section 5329; its embedded SECTION 1 is not a separate Code section. Section 5807 has no own source credit in either official XML or HTML: preserve the absence and label separate official underlying Act evidence.',
'zh':'第25编英语原文1,184份，属于非整编制定的法律汇编。第5502条因省略一张表而属于部分再现。1,215个空状态区块及注释内95条不计正文。第5329条内的法定合同范本及其SECTION 1保持在该条内，不另算一条法典。第5807条官方XML和HTML均无本条出处引文，保留缺失状态，并单独标注经官方核对的原法证据。',
'es':'1.184 textos originales en inglés del Título 25, una compilación no promulgada íntegramente como derecho positivo. La sección 5502 es parcial por una tabla omitida. Los 1.215 bloques vacíos y las 95 secciones en notas no son páginas de texto propio. El modelo legal queda dentro de la sección 5329; su SECTION 1 no es otra sección del Código. La sección 5807 carece de cita propia en XML y HTML oficiales: se conserva esa ausencia y se indica por separado la ley de origen verificada.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English · Non-positive-law compilation'+(' · Partial: table omitted' if d['officialSourceExcerpt'] else '')+'</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==5
packages=[('source-releases/us-title20-pl119-154-20261215/','Title 20 · Education · Non-positive-law compilation',1564),('source-releases/us-title21-pl119-154-20261215/','Title 21 · Food and Drugs · Non-positive-law compilation',664),('source-releases/us-title22-pl119-154-20261215/','Title 22 · Foreign Relations and Intercourse · Non-positive-law compilation',2984),('source-releases/us-title23-pl119-154-20261215/','Title 23 · Highways · Positive-law title',149),('source-releases/us-title24-pl119-154-20261215/','Title 24 · Hospitals and Asylums · Non-positive-law compilation',59),(RELEASE,'Title 25 · Indians · Non-positive-law compilation',1184)]
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">6,604 original English code-section snapshots, 6,583 retained body hashes, Online@119-154. Titles 20, 21, 22, 24 and 25 are non-positive-law compilations; Title 23 is a positive-law title. Ten pages are partial because tables are omitted. Interface language does not translate original legal bodies. Preserve original credits, editions, hierarchy and historical fiscal periods. No completeness, individual current-force, current-funding or current-applicability certification.</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+escape(title)+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2, 12–15</a> · <a href="https://nanalab.kr/world-law-us-03/">Titles 16–19 and Title 18 Appendix</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title 25 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 25 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title25-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate original English bodies. XML created 2026-05-06T11:43:48; release current-through label 2026-12-02. These dates differ from individual commencement. Original identities, qualified hierarchy, legislative credits, fiscal periods and statutory contexts remain.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities, credits and editions retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title 25 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and <a href="https://www.govinfo.gov/about/policies">government publication policies</a> apply to the retained federal legislative wording only. Government hosting does not license private images, designs, marks, executed contracts, attachments, tribal regulations, clinical/personal records, confidential mineral data or other underlying private works. The Board-specific nonprofit image license and public-domain land language do not grant rights to such materials.</p><p>The <a href="https://uscode.house.gov/us/usc/119-154/t25/s5329/">section 5329 statutory model</a> remains within its original Code section. Its embedded SECTION 1 is not another Code page. <a href="https://uscode.house.gov/us/usc/119-154/t25/s5807/">Section 5807</a> has no own source credit in official XML or HTML. No credit is invented or restored. Separate <a href="https://www.govinfo.gov/content/pkg/PLAW-116publ174/html/PLAW-116publ174.htm">Public Law 116-174 section 8</a> evidence matches its actual body; the Act approval and historical fiscal years do not certify current appropriations or commencement.</p><p>All 1,184 own bodies and headings and 1,183 provided source credits matched actual official HTML. Preserve 36 pure R.S. credits and nine composite credits, including an explicitly identified 1946 Reorganization Plan. No undated R.S. date is inferred. One independently matched normative table in section 5502 is omitted at its original position; that page is partial. Notes and media are omitted at marked positions. Original English differs from separately labeled LLM machine translations. No completeness, individual current-force, current-funding, human-review, government endorsement, indexing or ad-delivery guarantee.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 25 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title 25',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==6638;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==1188;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections': 6604, 'distinctSourceIdentifiers': 6604, 'sourceSnapshotRecords': 6604, 'sourceTitlePackages': 6, 'codeTitlePackages': 6, 'positiveLawTitlePackages': 1, 'nonPositiveLawTitlePackages': 5, 'appendixPackages': 0, 'compiledActSections': 0, 'federalCourtRules': 0, 'localNormativeBodyDocuments': 6594, 'sourceExcerptDocuments': 10, 'tableExcerptDocuments': 10, 'figureExcerptDocuments': 0, 'localLawDocuments': 6604, 'localHtmlPages': 6638, 'sitemapUrls': 6638, 'immutableReleaseSitemapURLs': 6628, 'noteContainedSectionsNotCounted': 776, 'emptyStatusOnlySourceBlocksNotCounted': 2407, 'embeddedModelSectionsNotSeparatePages': 1, 'ruleReferencePlaceholdersNotCounted': 0, 'externalScheduleReferencesNotCounted': 0}
publication={**release['previousPublication'],'sourceFamily':release['sourceFamily'],'sourceFamilies':release['sourceFamilies'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':1184,'codeSectionSnapshots':1184,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':1188}],'sourceScope':'6,604 original English code snapshots from six packages. Titles 20, 21, 22, 24 and 25 are non-positive-law compilations; Title 23 is a positive-law title. Preserve credits and explicit original absences, editions, source-unit boundaries, contexts, fiscal periods, wording and history. Ten pages omit tables and are partial. No completeness, individual current-force, current-funding, human-review, indexing or ad-delivery certification.','newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-04','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==6638 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':6638,'sourceSnapshots':6604,'newSourceSnapshots':1184,'newFixedSitemapURLs':1188,'protectedFilesUnchanged':10923,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
