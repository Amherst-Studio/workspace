"""Build Mac only: write the outline file of the 2018 Science Center for add_extra.py, from the model's own RING."""
import json,re,ast
s=open('landmarks/cloud_extra_science_center.py').read();i=s.index('RING=[')+5;j=s.index(')]',i)+2
ring=ast.literal_eval(s[i:j].replace('\n',''))
json.dump({'model':'cloud_extra_science_center','origin_of':'toa-8981','outline':[list(p) for p in ring],
 'outline_source':'(c) OpenStreetMap contributors, ODbL 1.0',
 'gone':['toa-8979','toa-17042','toa-17046','toa-19464','toa-8981','toa-16992','toa-17027']},open('out/science-center-outline.json','w'))
