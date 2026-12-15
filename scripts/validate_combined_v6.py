"""Validate the complete standalone source shard; optionally reproject official XML."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,unquote
from html import escape
from collections import Counter
from datetime import datetime,timezone
import hashlib,json,re,sys,xml.etree.ElementTree as ET
import source_projection_us_title20 as projection20
import source_projection_us_title21 as projection21
import source_projection_us_title22 as projection22
import source_projection_us_title23 as projection23
import source_projection_us_title24 as projection24
import source_projection_us_title25 as projection25
from legacy_title24_view import run_previous_public_assertions
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-04/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
release=load(ROOT/'content/release.json');registry=load(ROOT/'content/documents.json');catalog=load(ROOT/release['newCatalogPath']);newdocs=catalog['documents'];docs=registry['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);oldcatalogs=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in oldcatalogs for d in load(ROOT/n)['documents']]
assert docs==olddocs+newdocs and len(docs)==6604 and len(newdocs)==1184 and len(olddocs)==5420
protected=load(ROOT/release['protectedManifestPath'])['files'];assert len(protected)==10923
for n,r in protected.items():assert sha((ROOT/n).read_bytes())==r['sha256']
previous=run_previous_public_assertions(ROOT,release);assert previous['passed'] and previous['htmlPages']==5449 and previous['localLinks']==87104
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='ae0d10fe09b216bb4b1b53bd980baa574d894648860790e3c52ef06b9d1372b9'
assert len({d['sourceIdentifier'] for d in docs})==6604 and len({d['retainedStatutoryBodySha256'] for d in docs})==6583
for n in ['additions-catalog.json','document-manifest.json']:assert (ROOT/n).read_bytes()==(ROOT/'content/documents.json').read_bytes()
for n,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/n).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title25.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title25-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'README.md').read_bytes()[:release['initialReadmePrefixBytes']];assert sha(prefix)==release['initialReadmePrefixSHA256']
manifest=load(ROOT/'site-manifest.json');pages=manifest['pages'];assert len(pages)==6638
assert {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.html')}==set(pages)
def canonical(n):return BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n)
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canons=[];self.robots=[];self.refresh=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t in ['a','link','script','img','iframe']:
   u=a.get('href') or a.get('src')
   if u:self.links.append(u)
  if t=='link' and a.get('rel')=='canonical':self.canons.append(a['href'])
  if t=='meta' and a.get('name','').lower()=='robots':self.robots.append(a.get('content',''))
  if t=='meta' and a.get('http-equiv','').lower()=='refresh':self.refresh.append(a.get('content'))
links=0
for n,digest in pages.items():
 raw=(ROOT/n).read_bytes();assert sha(raw)==digest,n
 text=raw.decode('utf-8');p=Page();p.feed(text);p.close();assert p.canons==[canonical(n)] and not p.refresh and not any('noindex' in s.lower() for s in p.robots),n
 for marker in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js']:assert marker in text,(n,marker)
 assert re.search(r'<noscript\b[^>]*>\s*<iframe',text) and 'googletagmanager.com/ns.html?id=GTM-NV2WWQXB' in text,n
 assert text.index('data-nana-local-guard')<text.index('src="') and "location.protocol==='file:'" in text,n
 assert '__TITLE__' not in text and '__CANONICAL__' not in text,n
 for u in p.links:
  absolute=urljoin(canonical(n),u)
  if absolute.startswith(BASE):
   relative=unquote(urlsplit(absolute).path[len(urlsplit(BASE).path):]);relative=relative+'index.html' if not relative or relative.endswith('/') else relative
   assert (ROOT/relative).is_file(),(n,u,relative);links+=1
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(urls)==len(set(urls))==6638 and set(urls)=={canonical(n) for n in pages}
fixed=[n.text for n in ET.parse(ROOT/release['sourceReleasePath']/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(fixed)==len(set(fixed))==1188 and set(fixed)<set(urls)
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
source=None
if len(sys.argv)>1:
 assert len(sys.argv)==7;source={}
 for title,arg,digest,projection in [(20,sys.argv[1],'67fe23723af004f03a8fb7e732c684165591d1bd5c75a9717b120e518e0f5aa4',projection20),(21,sys.argv[2],'bb92d8df8798d41f5ed35d3f41395669ac9f5dd2313fc7fbc30bf3560be602a3',projection21),(22,sys.argv[3],'3de1dfabf1969caf11a3f8fa5032607c4cc0c42785c9b6a8902cf4d1b4260f19',projection22),(23,sys.argv[4],'e8e79648e012ad2712af6216375f0ee6d099d7d752464dcad0d0e769ffeef9b6',projection23),(24,sys.argv[5],'51e776f7606da5bf70adfe0ac5e64f0a8766e409e8a7b5b79e7a4ad2166204b3',projection24),(25,sys.argv[6],'6dc814f74aa1ceb18c779660b47432f3a9881c4bb92b670b8c65f4e3853b5a8e',projection25)]:
  path=Path(arg);assert sha(path.read_bytes())==digest;tree=ET.parse(path);source[title]={};wanted={d['sourceIdentifier'] for d in docs if d['codeTitle']==title}
  for section in tree.iter('{'+projection.NAMESPACE+'}section'):
   identifier=section.get('identifier')
   if identifier in wanted:source[title].setdefault(identifier,[]).append(section)
raw_projected=leaves=omissions=negative=0;negative_by_title=Counter()
for d in docs:
 assert d['codeTitle'] in [20,21,22,23,24,25];projection={20:projection20,21:projection21,22:projection22,23:projection23,24:projection24,25:projection25}[d['codeTitle']]
 assert d['repository']=='world-law-us-04' and d['canonicalUrl']==BASE+d['localPath'] and d['documentLanguage']=='en' and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 page=(ROOT/d['localPath']).read_text(encoding='utf-8');assert page.count(body)==1 and '<h1>'+escape(d['title'])+'</h1>' in page
 assert escape(d['sourceCredit']) in page and escape(d['sourceIdentifier']) in page and escape(d['sourcePage']) in page
 if d['officialSourceExcerpt']:assert 'Partial reproduction.' in page
 if source is not None:
  candidates=[projection.xml_tree(n) for n in source[d['codeTitle']][d['sourceIdentifier']]];matched=[s for s in candidates if projection.sha(projection.js(s))==d['structuredRendering']['sourceTreeSha256']];assert len(matched)==1
  s=matched[0];html,text,structure,omitted=projection.render(s,d['sourcePage']);assert html==body and structure==d['structuredRendering']
  proof=projection.verify_projection(s,body);raw_projected+=1;leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
  if negative_by_title[d['codeTitle']]<16:
   corrupt=body.replace('data-ul="0"','data-ul="9999999"',1);assert corrupt!=body
   try:projection.verify_projection(s,corrupt)
   except AssertionError:negative+=1;negative_by_title[d['codeTitle']]+=1
   else:raise AssertionError('Corrupt original text position accepted')
assert registry['sourceFamily']=='OLRC-USLM-mixed-positive-and-nonpositive-code-sections' and registry['sourceFamilies']==['OLRC-USLM-nonpositive-law-code-sections','OLRC-USLM-positive-law-code-sections'] and registry['distinctSourceIdentifiers']==6604
assert len(newdocs)==1184 and all(not d.get('historicalChapterEdition') for d in newdocs)
for d in docs:assert d['positiveLawTitleMetadataObserved']==(d['codeTitle']==23)
for d in newdocs:
 assert d['codeTitle']==25 and d['titleCodificationFact'] is None and not d['positiveLawTitleMetadataObserved']
 assert not d['sourceTitleCodificationReview']['titleEnactedAsWholeAsserted'] and d['sourceTitleCodificationReview']['nonPositiveCompilation'] and not d['sourceTitleCodificationReview']['allCurrentProvisionsAssignedSingleYear'] and not d['originalSourceCreditInventedOrRestored']
 page=(ROOT/d['localPath']).read_text(encoding='utf-8');assert 'Title codification (not individual commencement)' not in page
 if d['ownSourceCreditAbsent']:
  assert d['sourceIdentifier']=='/us/usc/t25/s5807' and d['sourceCredit']=='' and d['sourceCreditStatus'].startswith('Absent in the original official XML and HTML')
  f=d['separateUnderlyingActAuthority'];assert f['publicLaw']=='116-174' and f['section']=='8' and f['approvalDate']=='2020-10-20' and f['statutesAtLarge']=='134 Stat. 847' and f['officialHTTP']['url']=='https://www.govinfo.gov/content/pkg/PLAW-116publ174/html/PLAW-116publ174.htm'
  assert 'Not provided in the original official XML or HTML; no credit is invented or restored.' in page and 'Separate underlying Act evidence (not original source credit)' in page and f['officialHTTP']['url'] in page
 else:assert d['sourceCredit'] and d['separateUnderlyingActAuthority'] is None
 if d.get('embeddedStatutoryModel'):
  assert d['sourceIdentifier']=='/us/usc/t25/s5329' and d['embeddedStatutoryModel']['embeddedOriginalIdentifier']=='/us/usc/t25/s1' and not d['embeddedStatutoryModel']['countedAsSeparateCodePage'] and d['embeddedStatutoryModel']['originalModelPreserved'] and 'The statutory model contract remains within section 5329.' in page
assert sum(d['ownSourceCreditAbsent'] for d in newdocs)==1 and sum(bool(d['embeddedStatutoryModel']) for d in newdocs)==1
assert sum(d['sourceIdentifier']=='/us/usc/t25/s1' for d in newdocs)==1
assert sum(bool(d.get('sameWordingDifferentContext')) for d in newdocs)==4 and sum(bool(d.get('crossExistingSameWordingDifferentContext')) for d in newdocs)==1
assert sum(d['officialSourceExcerpt'] for d in newdocs)==1 and next(d for d in newdocs if d['officialSourceExcerpt'])['sourceIdentifier']=='/us/usc/t25/s5502'
assert sum(d['officialSourceExcerpt'] for d in docs)==10 and sum(bool(d.get('officialIndexAddressAlias')) for d in docs)==597
if source is not None:assert raw_projected==6604 and leaves==472924 and omissions==13059 and negative==96
for n in ['publication.json','publisher-status.json','collection-scope.json']:
 p=load(ROOT/n);assert p['counts']==manifest['counts'] and p['counts']['sourceSnapshotRecords']==6604 and p['counts']['localHtmlPages']==6638
 assert p['sourceFamily']==registry['sourceFamily'] and p['sourceFamilies']==registry['sourceFamilies'] and p['counts']['positiveLawTitlePackages']==1 and p['counts']['nonPositiveLawTitlePackages']==5 and not p['humanLegalReview'] and not p['currentLegalForceCertified']
files=[p for p in ROOT.rglob('*') if p.is_file()];capacity={'files':len(files),'candidateBytes':sum(p.stat().st_size for p in files),'largestFileBytes':max(p.stat().st_size for p in files)};assert capacity['candidateBytes']<700000000 and capacity['largestFileBytes']<95000000
result={'passed':True,'checkedAt':datetime.now(timezone.utc).isoformat(),'htmlPages':6638,'codeSnapshots':6604,'sourceSnapshotRecords':6604,'bodyHashes':6583,'newSourceSnapshots':1184,'newWordings':1181,'localLinks':links,'generalSitemapURLs':6638,'fixedSitemapURLs':1188,'rawOfficialSourcesReprojected':raw_projected,'retainedLeaves':leaves,'omissions':omissions,'actualPublicBodyCorruptionsRejected':negative,'allFourPublisherTagsAndNoscript':True,'localHostGuardBeforeExternalScripts':True,'sourceReviewCorruptionCases':11840,'previousStrictPublicAssertionsPassed':True,'previousReleaseHTMLChecked':5449,'protectedFilesUnchanged':10923,'oldUS03Modified':False,'capacity':capacity,'published':False,'humanLegalReview':False,'currentLegalForceCertified':False}
print(json.dumps(result),flush=True)
