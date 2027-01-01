"""Static, crawlable landing pages for search engines and Pinterest (the store itself is a hash-routed single-page app,
so before this only one URL was indexable). Writes store/dogs/*.html, store/sitemap.xml. Run at deploy after market_images.py.
One page per breed x product (198), one hub per breed (33), one index. Each product page: title, description, canonical,
Open Graph image, schema.org Product with price/shipping, design photos, and a deep link into the designer."""
import json,os,html,datetime
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=f"{ROOT}/store"; U="https://alphadogstyles.com"
cat=json.load(open(f"{S}/data/catalog.json")); plan=json.load(open(f"{S}/data/market_plan.json")); imgs=json.load(open(f"{S}/data/market_images.json"))
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from etsy_seo import KW
BR={b["slug"]:b for b in cat["breeds"]}; PR={p["id"]:p for p in cat["products"]}; PL={l["id"]:l for l in plan["listings"]}
COV={}
for lid,v in imgs.items():
    if lid in PL:
        for k,f in v["bd"].items():
            b,d=k.split("|"); COV.setdefault((PL[lid]["prod"],b),{}).setdefault(d,f)
P={"tee":("shirt","Shirt","T-Shirt","tee","tee","Bella+Canvas 3001 unisex jersey tee, 100% Airlume combed cotton, soft and true to size. Sizes S to 3XL."),
   "hoodie":("hoodie","Hoodie","Hoodie","hoodie","hoodie","Gildan 18500 heavy blend hooded sweatshirt, warm and roomy, with a front pouch pocket. Sizes S to 3XL."),
   "wtank":("womens-tank-top","Women's Tank Top","Women's Racerback Tank","wtank","wtank","Next Level 1533 lightweight racerback tank with a flattering fit. Sizes XS to 2XL."),
   "tank":("tank-top","Tank Top","Unisex Tank Top","tank","tank","Bella+Canvas 3480 unisex jersey tank, soft and breathable. Sizes XS to 2XL."),
   "polo":("polo-shirt","Polo Shirt","Polo Shirt","polo","polo","JERZEES 443M classic pique polo with a small chest emblem. Sizes S to 3XL."),
   "cap":("hat","Hat","Dad Hat and Trucker Cap","cap_dad","cap_dad","Low-profile dad hats, foam truckers and mesh-back trucker caps, one size with an adjustable strap.")}
ORDER=["tee","hoodie","cap","polo","wtank","tank"]
slug=lambda b:b.replace("_","-")
def prices(pk):
    ids=["cap_dad","cap_foam","cap_mesh"] if pk=="cap" else [P[pk][3]]
    v=[x/100 for i in ids for x in PR[i]["price"].values()]; return min(v),max(v)
price=lambda pk:prices(pk)[0]
E=html.escape
CSS="""*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1c1c1c;background:#fffdf9}
a{color:#c2410c}header{display:flex;align-items:center;gap:10px;padding:14px 20px;border-bottom:1px solid #eee}header img{width:36px;height:36px}
header a{font-weight:800;text-decoration:none;color:#1c1c1c;font-size:19px}main{max-width:1040px;margin:0 auto;padding:20px}
h1{font-size:30px;line-height:1.2;margin:10px 0}h2{font-size:21px;margin:28px 0 8px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}
.g img{width:100%;height:auto;border-radius:12px;background:#f3f1ec;display:block}.g a{text-decoration:none;color:inherit;font-weight:600}
.cta{display:inline-block;background:#FF6B35;color:#fff;font-weight:800;padding:14px 26px;border-radius:999px;text-decoration:none;font-size:18px;margin:14px 0}
.price{font-size:22px;font-weight:800}.muted{color:#555}.pill a{display:inline-block;margin:4px 6px 4px 0;padding:6px 12px;border:1px solid #ddd;border-radius:999px;text-decoration:none;color:#1c1c1c;font-size:14px}
footer{padding:26px 20px;color:#666;font-size:14px;border-top:1px solid #eee;margin-top:30px}"""
def page(path,title,desc,body,img=None,ld=None):
    can=f"{U}/dogs/{path}" if path else f"{U}/dogs/"
    h=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{can}">
<meta property="og:type" content="{'product' if ld else 'website'}"><meta property="og:site_name" content="AlphaDog Styles"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{can}">{f'<meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">' if img else ''}
<link rel="icon" href="/logo.png"><style>{CSS}</style>{f'<script type="application/ld+json">{json.dumps(ld)}</script>' if ld else ''}</head><body>
<header><img src="/logo.png" alt="AlphaDog Styles logo" width="36" height="36"><a href="/">AlphaDog Styles</a></header><main>{body}</main>
<footer>AlphaDog Styles - Wear your best friend. Made to order and printed in the USA. <a href="/">Shop all</a> · <a href="/dogs/">All dog breeds</a> · <a href="/#/page/faq">Help</a></footer></body></html>"""
    fn=f"{S}/dogs/{path or 'index'}.html"; open(fn,"w").write(h); return can
def main():
    os.makedirs(f"{S}/dogs",exist_ok=True); urls=[]
    ship=cat["shipping"]; shiptxt=f"US shipping ${ship['flat']/100:.2f}, free over ${ship['free_over']/100:.0f}. Made to order: 2-5 business days to print, then 3-7 in transit, tracking included."
    for b,B in BR.items():
        name=B["name"]; k=KW[b]; nick=(k[1] if len(k)>1 else k[0]).title()
        if nick.lower()==name.lower(): nick=name
        cards=[]
        for pk in ORDER:
            cov=COV.get((pk,b));
            if not cov: continue
            sl,noun,long,pid,deep,spec=P[pk]; pth=f"{slug(b)}-{sl}"; pics=[cov[d] for d in sorted(cov)]
            im=[f"{U}/mk/{f}" for f in pics]; pr=price(pk)
            title=f"{name} {noun} - Line Art {nick} {long} for Dog Moms and Dads | AlphaDog Styles"
            if len(title)>70: title=f"{name} {noun} - Line Art Dog {long} | AlphaDog Styles"
            desc=f"{name} {noun.lower()} with minimalist line art or geometric {name} artwork. A gift for {nick} moms and dads. From ${pr:.2f}, made to order in the USA, {len(PR[pid]['colors'])} colors."
            link=f"/#/design?breed={b}&prod={deep}"
            ld={"@context":"https://schema.org","@type":"Product","name":f"{name} {noun}","description":desc,"image":im[:6],"brand":{"@type":"Brand","name":"AlphaDog Styles"},
                "sku":f"{pk}-{b}","category":"Apparel & Accessories > Clothing","offers":{"@type":"AggregateOffer","url":f"{U}/dogs/{pth}","priceCurrency":"USD","lowPrice":f"{pr:.2f}","highPrice":f"{prices(pk)[1]:.2f}","offerCount":len(PR[pid]["colors"]),
                "availability":"https://schema.org/InStock","itemCondition":"https://schema.org/NewCondition",
                "shippingDetails":{"@type":"OfferShippingDetails","shippingRate":{"@type":"MonetaryAmount","value":f"{ship['flat']/100:.2f}","currency":"USD"},
                  "shippingDestination":{"@type":"DefinedRegion","addressCountry":"US"},
                  "deliveryTime":{"@type":"ShippingDeliveryTime","handlingTime":{"@type":"QuantitativeValue","minValue":2,"maxValue":5,"unitCode":"DAY"},"transitTime":{"@type":"QuantitativeValue","minValue":3,"maxValue":7,"unitCode":"DAY"}}}}}
            others="".join(f'<a href="/dogs/{slug(b)}-{P[o][0]}">{E(name)} {E(P[o][1])}</a>' for o in ORDER if o!=pk and COV.get((o,b)))
            body=f"""<p class="muted"><a href="/dogs/">Dog breeds</a> › <a href="/dogs/{slug(b)}">{E(name)}</a> › {E(noun)}</p>
<h1>{E(name)} {E(noun)}</h1><p>Wear your best friend. A {E(name)} {E(long.lower())} with clean line art or bold geometric artwork of the breed ({E(B['desc'])}). Pick a small chest emblem with a full-body print on the back, a big front portrait, a heart frame or the sunglasses version. It is the gift {E(nick)} moms and dads actually wear.</p>
<p class="price">From ${pr:.2f}</p><a class="cta" href="{link}">Pick your design and color</a>
<h2>{E(name)} designs</h2><div class="g">{''.join(f'<a href="{link}"><img loading="lazy" src="/mk/{f}" alt="{E(name)} {E(noun.lower())}, design {i+1}" width="600" height="600"></a>' for i,f in enumerate(pics))}</div>
<h2>Fabric, fit and shipping</h2><p>{E(spec)} {len(PR[pid]['colors'])} colors. {E(shiptxt)}</p>
<h2>More for {E(name)} lovers</h2><p class="pill">{others}</p>"""
            urls.append(page(pth,title,desc,body,im[0],ld)); cards.append((pth,noun,pics[0],pr))
        title=f"{name} Shirts, Hoodies and Hats - Gifts for {nick} Lovers | AlphaDog Styles"
        if len(title)>70: title=f"{name} Shirts, Hoodies and Hats | AlphaDog Styles"
        desc=f"{name} line art tees, hoodies, polos, tanks and hats for {nick} moms and dads. Minimalist and geometric designs, made to order in the USA."
        body=f"""<p class="muted"><a href="/dogs/">Dog breeds</a> › {E(name)}</p><h1>{E(name)} shirts, hoodies and hats</h1>
<p>Gifts for {E(name)} lovers: minimalist line art and geometric artwork of the {E(name)} ({E(B['desc'])}) on tees, hoodies, polos, tanks and caps. {E(shiptxt)}</p>
<div class="g">{''.join(f'<a href="/dogs/{p}"><img loading="lazy" src="/mk/{f}" alt="{E(name)} {E(n.lower())}" width="600" height="600">{E(name)} {E(n)} · from ${pr:.2f}</a>' for p,n,f,pr in cards)}</div>
<a class="cta" href="/#/design?breed={b}">Design your {E(name)} gear</a>"""
        urls.append(page(slug(b),title,desc,body,f"{U}/mk/{cards[0][2]}"))
    body=f"""<h1>Dog breed shirts, hoodies and hats</h1><p>Pick your breed. Every design is line art or geometric artwork of the breed, printed to order in the USA on tees, hoodies, polos, tanks and caps.</p>
<p class="pill">{''.join(f'<a href="/dogs/{slug(b)}">{E(B["name"])}</a>' for b,B in BR.items())}</p>"""
    urls.append(page("","Dog Breed Shirts, Hoodies and Hats by Breed | AlphaDog Styles","Line art and geometric dog breed apparel for 33 breeds: tees, hoodies, polos, tanks and hats, made to order in the USA.",body))
    day=datetime.date.today().isoformat()
    sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+f"<url><loc>{U}/</loc><lastmod>{day}</lastmod></url>\n"+"".join(f"<url><loc>{u}</loc><lastmod>{day}</lastmod></url>\n" for u in urls)+"</urlset>\n"
    open(f"{S}/sitemap.xml","w").write(sm); print("SEO pages",len(urls),"sitemap urls",len(urls)+1)
    pins_feed()
DESIGN={"1":"line art","2":"geometric sunglasses","3":"line art heart","4":"geometric","5":"line art sunglasses","6":"geometric heart"}
def pin_graphic(f,name,noun,pr):
    """1000x1500 (2:3) Pinterest image: product photo on top, breed + product headline and price below. Returns path under store/ or None."""
    try:
        from PIL import Image,ImageDraw,ImageFont
        src=f"{S}/mk/{f}"
        if not os.path.exists(src): return None
        out=f"pins/{f.rsplit('.',1)[0].replace('/','-')}.jpg"; os.makedirs(f"{S}/pins",exist_ok=True)
        fp=next((x for x in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"] if os.path.exists(x)),None)
        if not fp: return None
        W,H=1000,1500; im=Image.new("RGB",(W,H),(255,253,249)); ph=Image.open(src).convert("RGB").resize((1000,1000),Image.LANCZOS); im.paste(ph,(0,0))
        d=ImageDraw.Draw(im); d.rectangle([0,1000,W,H],fill=(28,28,28))
        def fit(t,size,maxw):
            while size>30:
                ft=ImageFont.truetype(fp,size)
                if d.textlength(t,font=ft)<=maxw: return ft
                size-=4
            return ImageFont.truetype(fp,30)
        y=1050
        for t,sz,col in [(name.upper(),92,(255,255,255)),(noun.upper(),92,(255,107,53)),("Gift for dog moms and dads",46,(230,230,230)),(f"From ${pr:.2f} - alphadogstyles.com",40,(200,200,200))]:
            ft=fit(t,sz,W-100); w=d.textlength(t,font=ft); d.text(((W-w)/2,y),t,font=ft,fill=col); y+=ft.size+26
        im.save(f"{S}/{out}","JPEG",quality=86,optimize=True); return out
    except Exception as e:
        print("pin graphic skipped",f,e); return None
def pins_feed():
    """RSS for Pinterest auto-publish (Settings > Bulk create Pins > Auto-publish from RSS). Drips PER_DAY new image pins a day,
    each a different breed/product/design photo linking to its landing page, so the account gets fresh keyworded pins daily."""
    from email.utils import format_datetime
    START=datetime.date(2026,12,29); PER_DAY=8; order=[]
    for d in "123456":
        bl=list(BR)
        for i in range(len(bl)):
            for j,pk in enumerate(ORDER):   # every run of 6 pins = 6 products x 6 different breeds
                bb=bl[(i+j*5)%len(bl)]; f=COV.get((pk,bb),{}).get(d)
                if f: order.append((bb,pk,d,f))
    seen=set(); order=[x for x in order if not (x[3] in seen or seen.add(x[3]))]
    n=min(len(order),PER_DAY*max(1,(datetime.datetime.now(datetime.timezone.utc).date()-START).days+1)); items=[]
    for i in range(n-1,max(-1,n-80),-1):
        b,pk,d,f=order[i]; name=BR[b]["name"]; sl,noun,long,pid,deep,spec=P[pk]; k=KW[b]; nick=(k[1] if len(k)>1 else k[0]).title()
        day=START+datetime.timedelta(days=i//PER_DAY); dt=datetime.datetime(day.year,day.month,day.day,15,(i%PER_DAY)*5,tzinfo=datetime.timezone.utc)
        t=f"{name} {noun}, {DESIGN.get(d,'line art').title()} Dog Mom and Dog Dad Gift"[:100]
        desc=f"{name} {noun.lower()} with {DESIGN.get(d,'line art')} artwork, a gift idea for {nick} moms, {nick} dads and every {name} lover. Made to order in the USA, from ${price(pk):.2f}. #{name.lower().replace(' ','')} #doglovergift #dogmom #dogdad"
        link=f"{U}/dogs/{slug(b)}-{sl}?utm_source=pinterest&amp;utm_medium=social&amp;utm_campaign=rss"
        g=pin_graphic(f,name,noun,price(pk)); img=f"{U}/{g}" if g else f"{U}/mk/{f}"
        items.append(f"<item><title>{E(t)}</title><link>{link}</link><guid isPermaLink=\"false\">pin-{pk}-{b}-{d}</guid><pubDate>{format_datetime(dt)}</pubDate><description>{E(desc)}</description><enclosure url=\"{img}\" type=\"image/jpeg\" length=\"0\"/></item>")
    rss=f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>AlphaDog Styles - Dog Breed Apparel</title><link>{U}/dogs/</link><description>Dog breed line art tees, hoodies, polos, tanks and hats.</description>\n'+"\n".join(items)+"\n</channel></rss>\n"
    open(f"{S}/pins.xml","w").write(rss); print("pins feed items",len(items),"released",n,"of",len(order))
if __name__=="__main__": main()
