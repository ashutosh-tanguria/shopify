import json,csv, re, pathlib, os
from PIL import Image, ImageOps, ImageFilter
root=pathlib.Path(__file__).resolve().parents[1]
# Source sheet order, left to right then top to bottom.
rows=[
('Heavy Cotton Tee','Basics','Ivory',59,0,'unisex','100% cotton','Relaxed, boxy cut'),('Contour Cotton Tee','Basics','Black',55,0,'women','100% cotton','Close, shaped fit'),('Everyday Jersey Tee','Basics','Olive',49,0,'men','100% cotton','Regular fit'),('Ribbed Tank','Basics','Ivory',39,0,'women','95% cotton, 5% elastane','Close fit'),('Long Sleeve Jersey','Basics','Taupe',69,0,'unisex','100% cotton','Relaxed fit'),('Piqué Polo','Basics','Charcoal',85,0,'men','100% cotton','Straight fit'),
('Boxy Cotton Overshirt','Shirts','Espresso',139,0,'unisex','100% cotton','Boxy, dropped shoulder'),('Clean Poplin Shirt','Shirts','White',109,0,'women','100% cotton','Relaxed fit'),('Striped Oxford Shirt','Shirts','Blue',119,0,'men','100% cotton','Regular fit'),('Washed Linen Shirt','Shirts','Olive',125,0,'unisex','100% linen','Easy fit'),('Fluid Satin Shirt','Shirts','Black',149,0,'women','100% viscose','Fluid fit'),('Sand Knit Crew','Knitwear','Sand',149,0,'unisex','80% wool, 20% nylon','Relaxed fit'),
('Merino Rib Knit','Knitwear','Oat',179,0,'women','100% merino wool','Generous fit'),('Brushed Studio Hoodie','Knitwear','Charcoal',119,0,'unisex','85% cotton, 15% polyester','Oversized fit'),('Loopback Sweatshirt','Knitwear','Ivory',99,0,'unisex','100% cotton','Relaxed fit'),('Soft Wool Cardigan','Knitwear','Espresso',185,0,'women','80% wool, 20% nylon','Relaxed fit'),('Linen Tailored Trouser','Trousers','Sand',159,199,'women','100% linen','Wide straight leg'),('Straight Black Denim','Trousers','Black',129,159,'unisex','100% cotton','Straight leg'),
('Pleated Wool Trouser','Trousers','Charcoal',189,0,'men','70% wool, 30% polyester','Relaxed tapered leg'),('Vintage Straight Jean','Trousers','Blue',139,0,'unisex','100% cotton','Straight leg'),('Wide Utility Trouser','Trousers','Olive',145,0,'women','100% cotton','Wide leg'),('Oversized Wool Blazer','Outerwear','Charcoal',289,0,'women','70% wool, 30% polyester','Oversized tailoring'),('Structured Overcoat','Outerwear','Camel',429,0,'men','80% wool, 20% nylon','Long relaxed fit'),('Textured Work Jacket','Outerwear','Navy',249,0,'men','100% cotton','Boxy fit'),
('Long Wrap Coat','Outerwear','Grey',469,0,'women','80% wool, 20% nylon','Belted long fit'),('Bias Slip Dress','Dresses & Tops','Black',189,0,'women','100% viscose','Bias-cut midi'),('Draped Wrap Blouse','Dresses & Tops','Ivory',129,0,'women','100% viscose','Draped fit'),('Sculpted Midi Dress','Dresses & Tops','Olive',219,0,'women','97% cotton, 3% elastane','Fitted waist'),('Studio Leather Belt','Accessories','Espresso',79,0,'unisex','100% leather','Adjustable fit'),('Canvas Carryall','Accessories','Sand',69,0,'unisex','100% cotton canvas','One size')]
hexes={'Ivory':'#e8e2d2','Black':'#292927','Olive':'#77764f','Taupe':'#938276','Charcoal':'#454541','Espresso':'#74513c','White':'#f5f3ec','Blue':'#64829e','Sand':'#c8b89b','Oat':'#c2b49d','Camel':'#a28156','Navy':'#303b4b','Grey':'#8b8883'}
source=os.environ.get('VELMONT_SHEET') or (str(root/'catalog/media/generated-contact-sheet.png') if (root/'catalog/media/generated-contact-sheet.png').exists() else None)
if source:
 im=Image.open(source).convert('RGB'); w,h=im.size
products=[]
for i,(title,kind,color,price,compare,gender,fabric,fit) in enumerate(rows):
 handle=re.sub('[^a-z0-9]+','-',title.lower()).strip('-'); name=f'product-{handle}.jpg'; path=root/'theme/assets'/name
 if source:
  x,y=i%6,i//6; tile=im.crop((round(x*w/6),round(y*h/5),round((x+1)*w/6),round((y+1)*h/5)))
  # Fill the frame width, extending the outer rows smoothly to preserve the full silhouette.
  tile=tile.resize((560,round(tile.height*560/tile.width)),Image.Resampling.LANCZOS)
  canvas=Image.new('RGB',(560,700)); top=(700-tile.height)//2
  if top>0:
   canvas.paste(tile.crop((0,0,560,1)).resize((560,top)),(0,0))
   canvas.paste(tile.crop((0,tile.height-1,560,tile.height)).resize((560,700-top-tile.height)),(0,top+tile.height))
  canvas.paste(tile,(0,top)); canvas.save(path,quality=91,optimize=True)
  # A clearly labeled close-up crop, not a separately photographed angle.
  canvas.crop((128,180,432,560)).resize((560,700),Image.Resampling.LANCZOS).save(root/'theme/assets'/f'product-{handle}-detail.jpg',quality=90,optimize=True)
 tags=[gender, re.sub('[^a-z0-9]+','-',kind.lower()).strip('-')]; tags+=['men','women'] if gender=='unisex' else []; tags+=['new-arrivals'] if i%3==1 else ['best-sellers'] if i%3==0 else []; tags+=['sale'] if compare else []
 sizes=['One size'] if kind=='Accessories' and i==29 else ['S','M','L'] if kind=='Accessories' else ['XS','S','M','L','XL']; variants=[]
 for j,size in enumerate(sizes):
  qty=0 if (i+j)%11==0 else 5+(i*3+j)%17
  variants.append(dict(id=10001+i*10+j,title=f'{color} / {size}',option1=color,option2=size,options=[color,size],sku=f'VS-{i+1:03}-{j+1:02}',price=price*100,compare_at_price=compare*100,available=qty>0,inventory_quantity=qty,weight=200 if kind=='Basics' else 850 if kind=='Outerwear' else 450))
 desc=f'{title} in {color.lower()}, designed around a clean silhouette and considered proportions. {fit}. Made from {fabric.lower()} for a tactile, understated finish. Pair with contrasting textures from the studio edit.'
 products.append(dict(id=i+1,handle=handle,title=title,type=kind,description=desc,price=price*100,compare_at_price=compare*100,tags=tags,url='/products/'+handle,color=color,color_hex=hexes[color],fabric=fabric,fit=fit,care='Follow the care label; wash gently or professionally clean wool and leather. Air dry away from direct heat.',seo_title=title+' | VELMONT STUDIO',seo_description=desc,featured_image={'src':'/assets/'+name,'alt':title+' in '+color,'width':560,'height':700},images=['/assets/'+name,'/assets/product-'+handle+'-detail.jpg'],variants=variants,available=any(v['available'] for v in variants),related=[(i+1)%30+1,(i+5)%30+1,(i+10)%30+1]))
(root/'catalog/products.json').write_text(json.dumps(products,indent=2))
cols={'all':'All pieces','women':'Womenswear','men':'Menswear','unisex':'Unisex','new-arrivals':'New arrivals','best-sellers':'Best sellers','sale':'Sale','basics':'Basics','shirts':'Shirts & overshirts','knitwear':'Knitwear','trousers':'Trousers & denim','outerwear':'Outerwear','dresses-tops':'Dresses & tops','accessories':'Accessories'}
(root/'catalog/collections.json').write_text(json.dumps(cols,indent=2))
fields=['Handle','Title','Body (HTML)','Vendor','Type','Tags','Published','Option1 Name','Option1 Value','Option2 Name','Option2 Value','Variant SKU','Variant Grams','Variant Inventory Tracker','Variant Inventory Qty','Variant Inventory Policy','Variant Fulfillment Service','Variant Price','Variant Compare At Price','Variant Requires Shipping','Variant Taxable','Image Src','Image Position','Image Alt Text','SEO Title','SEO Description','Status']
base=os.environ.get('VELMONT_MEDIA_BASE','').rstrip('/')
with open(root/'catalog/shopify-products.csv','w',newline='') as f:
 out=csv.DictWriter(f,fieldnames=fields);out.writeheader()
 for p in products:
  for j,v in enumerate(p['variants']):
   d=dict(zip(fields,[p['handle'],p['title'] if not j else '',f'<p>{p["description"]}</p><p>Fabric: {p["fabric"]}. Fit: {p["fit"]}. Care: {p["care"]}</p>' if not j else '','VELMONT STUDIO' if not j else '',p['type'] if not j else '',', '.join(p['tags']) if not j else '','TRUE' if not j else '', 'Color',v['option1'],'Size',v['option2'],v['sku'],v['weight'],'shopify',v['inventory_quantity'],'deny','manual',f'{v["price"]/100:.2f}',f'{v["compare_at_price"]/100:.2f}' if v['compare_at_price'] else '','TRUE','TRUE',base+'/'+p['featured_image']['src'].split('/')[-1] if base and not j else '',1 if base and not j else '',p['featured_image']['alt'] if not j else '',p['seo_title'] if not j else '',p['seo_description'] if not j else '','active' if not j else '']))
   out.writerow(d)
