import csv,sys,json,pathlib,urllib.parse
root=pathlib.Path(__file__).resolve().parents[1];base=sys.argv[1].rstrip('/') if len(sys.argv)>1 else ''
if urllib.parse.urlparse(base).scheme!='https' or not urllib.parse.urlparse(base).netloc:raise SystemExit('Usage: python3 scripts/media-csv.py https://public-media-host/path')
products={p['handle']:p for p in json.loads((root/'catalog/products.json').read_text())}
with (root/'catalog/shopify-products.csv').open() as f:reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
with (root/'catalog/shopify-products-with-media.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();last=None
 for row in rows:
  if last is not None and last!=row['Handle']:
   p=products[last];writer.writerow({'Handle':last,'Image Src':base+'/'+p['images'][1].split('/')[-1],'Image Position':'2','Image Alt Text':p['title']+' — detail crop'})
  if row['Handle']!=last:
   p=products[row['Handle']];row['Image Src']=base+'/'+p['images'][0].split('/')[-1];row['Image Position']='1';row['Image Alt Text']=p['featured_image']['alt']
  writer.writerow(row);last=row['Handle']
 if last:
  p=products[last];writer.writerow({'Handle':last,'Image Src':base+'/'+p['images'][1].split('/')[-1],'Image Position':'2','Image Alt Text':p['title']+' — detail crop'})
print('Created catalog/shopify-products-with-media.csv. Verify the URLs before importing.')
