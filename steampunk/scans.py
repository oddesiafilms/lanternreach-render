"""Extra dressing with scanned real objects (Poly Haven CC0, Khronos sample assets on GitHub), set down on whatever is under them"""
from lib import *
import bmesh,sys
def under(x,y,z0):
    """height of the first surface below z0"""
    dg=bpy.context.evaluated_depsgraph_get();ok,loc,*_=bpy.context.scene.ray_cast(dg,V((x,y,z0)),V((0,0,-1)));return loc.z if ok else 0.
def put(n,x,y,yaw=0,s=1,z=None,top=None,**k):
    """z: fixed height. top: look for a table or shelf below this height"""
    zz=z if z is not None else (under(x,y,top)+.001 if top else 0.);return ph(n,(x,y,zz),yaw,s,**k)
def lean(n,x,y,z,tilt,yaw,s=1,**k): return ph(n,(x,y,z),0,s,rot=(tilt,0,yaw),**k)
def khr(n,x,y,z,yaw,h):
    """a GitHub sample model, scaled to its real height"""
    p=f'{PH}/khr/{n}.glb'
    if not os.path.exists(p): return None
    e=glb(p,n);P=[o.matrix_world@V(c) for o in e.children_recursive if o.type=='MESH' for c in o.bound_box];lo=V([min(q[i] for q in P) for i in range(3)]);hi=V([max(q[i] for q in P) for i in range(3)]);k=h/(hi.z-lo.z);e.scale=(k,)*3;e.rotation_euler=(0,0,yaw);c=(lo+hi)/2;m=Matrix.Rotation(yaw,3,'Z')@V((c.x*k,c.y*k,lo.z*k));e.location=V((x,y,z))-m;return e
def street():
    w=.15
    for x,y,s in ((3.95,27.3,1.9),(3.72,27.72,1.9),(4.02,28.05,1.75),(4.30,10.9,1.9),(4.05,11.25,1.8)): put('metal_jug',x,y,R.random()*6,s,z=w,mul=(.55,.53,.50))
    for x,y,a in ((-4.30,25.2,PI/2),(3.95,22.6,PI/2+.06),(4.36,12.4,PI/2)): put('planter_box_02',x,y,a,1,z=w,mul=(.7,.62,.55))
    put('painted_wooden_bench',-4.32,28.6,PI/2,1.15,z=w,mul=(.55,.50,.48));put('hand_truck',3.92,19.6,-PI/2+.2,1,z=w,mul=(.45,.40,.38));put('wooden_barrels_01',-4.1,21.9,.4,1,z=w,mul=(.6,.52,.46));put('wine_barrel_01',-4.05,20.6,0,1,z=w,mul=(.6,.5,.45));put('wine_barrel_01',4.15,5.3,1.,1,z=w,mul=(.6,.5,.45))
    put('wooden_military_crate',3.9,24.9,PI/2+.1,1,z=w,mul=(.6,.55,.5));put('old_military_crate',-4.05,18.6,PI/2,1.1,z=w,mul=(.42,.36,.30));put('wooden_ladder_02',3.75,30.3,.3,1.1,z=w,mul=(.6,.55,.5));put('wooden_bucket_02',-4.2,23.4,.3,1,z=w,mul=(.6,.55,.5));lean('wooden_broom',-4.45,24.1,w+.13,-.20,PI/2,1.05,mul=(.6,.55,.5));put('wooden_crate_02',-3.95,30.6,.3,1,z=w,mul=(.6,.5,.42));put('wooden_crate_01',-4.1,31.4,-.2,1,z=w,mul=(.6,.5,.42))
    esc=('modular_fire_escape_platform','modular_fire_escape_railing','modular_fire_escape_stairs')
    for x,y,z,a in ((3.62,25.6,7.6,-PI/2),(-4.02,23.4,7.6,PI/2),(3.62,38.0,7.6,-PI/2)): ph('modular_fire_escape',(x,y,z),a,1,hide=('ladder',),mul=(.5,.48,.46))
    for y in (6.72,9.28): box((4.12,y-.20,.15),(4.52,y+.20,.62),M('stone'),.02);put('lion_head',4.32,y,-PI/2,1.15,z=.62,mul=(.75,.65,.5))
    for y in (6.2,9.75): put('planter_pot_clay',4.42,y,R.random()*6,1.3,z=w,mul=(.6,.55,.5))
    put('wooden_barrels_01',-3.45,47.6,2.1,1,z=w,mul=(.6,.52,.46));put('wine_barrel_01',-2.1,49.2,.5,1,z=0,mul=(.6,.5,.45));put('wine_barrel_01',-1.35,49.3,1.9,1,z=0,mul=(.55,.46,.42));put('wooden_crate_02',-3.45,43.6,.2,1,z=w,mul=(.6,.5,.42));put('wooden_crate_01',2.2,49.2,.3,1.1,z=0,mul=(.6,.5,.42));put('old_military_crate',3.1,45.2,PI/2,1.,z=w,mul=(.42,.36,.30));put('metal_jug',1.35,49.4,1.,1.9,z=0,mul=(.55,.53,.50));put('hand_truck',.35,49.5,.2,1,z=0,mul=(.45,.40,.38))
    sys.modules['sets3'].lantern((-.05,49.62,4.6),60)
    for a,b,y in ((-4.1,-4.7,30),(4.7,4.3,17),(4.3,3.4,31)): wall((a,y),(b,y),14.7,sys.modules['sets'].brick('out'))      # return walls where the house fronts step in
def lobby():
    put('gallinera_chair',1.25,.46,PI,1.,mul=(.6,.52,.46));ph('side_table_tall_01',(4.56,.52,0),.3,.95);put('antique_ceramic_vase_01',4.56,.52,.4,.72,top=1.2,mul=(.75,.72,.66));put('wooden_bucket_02',.45,.62,.2,.8,mul=(.6,.52,.45))
def stairs():
    put('metal_jug',.42,-.75,1.,1.7,mul=(.5,.48,.45));put('metal_jug',.78,-.98,2.,1.6,mul=(.5,.48,.45));put('wooden_crate_02',4.75,-.85,.2,1,mul=(.6,.5,.42));put('painted_wooden_bench',4.0,-1.28,PI,1.1,mul=(.5,.46,.44))
def hallway():
    for x,y,s in ((1.93,5.42,1.15),(1.86,5.72,1.0)): put('metal_jug',x,y,R.random()*6,s,mul=(.62,.60,.56))
    put('painted_wooden_stool',.28,3.05,.2,1,mul=(.55,.50,.44));put('wooden_lantern_01',.28,3.05,2.6,.62,top=.9,mul=(.7,.6,.5));put('wooden_military_crate',.33,4.85,PI/2,.9,mul=(.6,.52,.46));put('wooden_crate_01',.33,4.80,.2,.55,top=1.2,mul=(.6,.52,.46));put('wooden_ladder_02',.42,6.7,.1,1,mul=(.6,.52,.46));put('planter_pot_clay',1.96,3.98,.0,1.15,mul=(.6,.52,.46))
def living():
    ph('round_wooden_table_02',(3.52,.52,0),.2,.62,mul=(.6,.5,.44));put('chess_set',3.52,.52,.35,.86,top=1.1);ph('side_table_tall_01',(4.27,.36,0),.0,1.15);put('marble_bust_01',4.27,.36,.6,.95,top=1.2,mul=(.80,.76,.68));put('Ottoman_01',3.30,3.55,.5,.78,mul=(.5,.42,.38));put('horse_statue_01',4.14,3.36,1.2,1.15,top=1.6,mul=(.8,.74,.62));put('ornate_medieval_dagger',4.10,2.30,.4,.9,top=1.5) if 0 else None
def kitchen():
    put('wooden_bucket_02',.42,4.08,.4,.95,mul=(.62,.54,.47));put('metal_jug',.32,2.22,.4,1.7,mul=(.55,.52,.48));put('metal_jug',1.62,.34,1.4,1.6,mul=(.55,.52,.48));put('painted_wooden_stool',1.22,.36,.3,1,mul=(.6,.54,.47));lean('wooden_broom',1.86,.10,.13,.10,PI,1.,mul=(.7,.6,.52))
    put('painted_wooden_bench',3.86,.31,PI,.98,mul=(.62,.54,.48));put('wicker_basket_01',3.62,.33,.4,.7,top=.75);put('wooden_bowl_02',4.12,.30,0,1.6,top=.75)
    for n,x,y,a,s in (('wooden_bowl_02',2.30,2.25,0,2.1),('croissant',2.62,1.86,.7,1.),('croissant',2.70,1.96,2.1,.95),('CheeseBox_01',2.05,1.75,.5,1.)): put(n,x,y,a,s,top=1.4,mul=(.85,.76,.66))
def bedroom():
    put('Rockingchair_01',2.95,.78,2.5,1.,z=-.09,mul=(.6,.5,.44));put('wooden_lantern_01',3.25,1.75,2.,.7,mul=(.7,.6,.5));put('Ottoman_01',2.55,2.35,.1,.62,mul=(.5,.42,.38)) if 0 else None
def workshop():
    ph('worn_metal_rack',(3.98,.34,0),0,.92,mul=(.62,.56,.50));K=dict(mul=(.72,.64,.55))
    for n,x,y,z,a,s in (('can_rusted',3.68,.32,2.4,.4,1.2),('can_rusted',3.84,.40,2.4,1.9,1.1),('wooden_lantern_01',4.20,.32,2.6,PI,.72),('hand_plane_no4',3.72,.30,1.42,.3,1.),('old_military_crate',4.10,.34,1.42,0,.30),('can_rusted',3.70,.40,.98,1.,1.25),('wooden_crate_01',4.12,.32,.98,.05,.34),('wooden_bucket_02',3.86,.34,.5,0,.62)): put(n,x,y,a,s,top=z,**K)
    lean('wooden_hammer_01',4.45,.50,.16,1.35,.4,1.3);put('metal_stool_01',4.72,3.62,.3,.72,mul=(.6,.5,.44));khr('AntiqueCamera',.46,1.02,0,.9,1.46);put('vintage_binocular',2.62,1.78,.6,1.,top=1.4)
def dress(name):
    bpy.context.view_layer.update();st=R.getstate();R.seed(91)
    f=globals().get(name)
    if f: f()
    R.setstate(st)
