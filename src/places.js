// Each stop is on a road or approach, looking toward the place to explore.
export const stops=[
  ['Cherry Lane','North Amherst',660,-1045,-.88,'Cherry Lane','The long loop at the end of the street. Walk up the driveway or take another lap.'],
  ['Puffer’s Pond','South Beach',-177,-2840,0,'State Street','Follow the sandy path north from State Street. Take a minute at the water’s edge.'],
  ['Wildwood Elementary','Strong Street',148,239,2.56,'','Back on Strong Street, just across from the cemetery.'],
  ['Regional Middle School','Chestnut Street',357,710,.31,'','From the Chestnut Street side, head toward the school and the fields.'],
  ['Regional High School','Amherst',171,1123,0,'Regional High School Drive','One more trip around the high school drive.'],
  ['Town Common','Downtown Amherst',-347,1650,0,'South Pleasant Street','Town Hall and Main Street are just up ahead.'],
  ['Dickinson Homestead','Main Street',50,1567,0,'Main Street','A quiet spot on Main Street, just east of the center of town.'],
  ['Amherst College','Johnson Chapel',-250,2113,-1.58,'Quadrangle','Step out for a walk across the quad.'],
  ['UMass Amherst','Old Chapel & Campus Pond',-1155,80,1.55,'','Look for the tall brick library, then walk east toward the pond.'],
  ['Hampshire Mall','Hadley',-2690,3490,3.12,'','An old Route 9 errand, with all afternoon to spare.'],
  ['Hadley','Russell Street',-7650,5540,-1.38,'Russell Street','Follow Route 9 west through Hadley.'],
  ['Atkins Reservoir','Cushman Road',2480,-3450,.55,'Cushman Road','Take the long bend along the reservoir.'],
  ['Amethyst Brook','Pelham Road',2375,1511,0,'Pelham Road','A stop by the trailhead, east of downtown.'],
  ['Hawley Reservoir','Pelham',5965,1576,2.93,'Amherst Road','Here the road climbs through the woods of Pelham.'],
  ['Hill Reservoir','Pelham',6330,1067,-1.08,'','Leave the car and head northwest to the water.'],
  ['Quabbin Reservoir','Winsor Dam',14404,11534,-1.18,'Winsor Dam Road','The long drive ends at Winsor Dam. Look north across the water.']
]
export function places(geo){
  return stops.map(([name,area,x,z,h,road,note],id)=>({...geo.snap(x,z,road),name,area,h,note,id}))
}
export function district(x,z){
  if(x>10500)return 'Quabbin Valley'
  if(x>3530&&z<4600)return z< -2960?'Shutesbury':'Pelham'
  if(x>5500)return 'Belchertown'
  if(z< -4700)return x<450?'North Amherst':'Leverett'
  if(x< -2350||x< -1600&&z>2200)return 'Hadley'
  if(z< -960)return 'North Amherst'
  if(x< -485&&z<820)return 'UMass Amherst'
  if(x>1100&&z<2700)return 'East Amherst'
  if(z>1900&&z<2900&&Math.abs(x)<650)return 'Amherst College'
  if(z>3400)return 'South Amherst'
  if(Math.hypot(x+310,z-1450)<585)return 'Downtown Amherst'
  return 'Amherst'
}
