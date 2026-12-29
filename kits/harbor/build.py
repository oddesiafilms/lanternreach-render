import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
import layout as L, mats as MT
t0=time.time()
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def rocks(coll,names=('entrance','west','great','coast','isle','stack')):
    import numpy as np
    for n in names:
        d=np.load(f'{ROOT}/out/rock_{n}.npz'); V,F=d['v'],d['f']; me=bpy.data.meshes.new('rock_'+n); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*3); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.materials.append(MT.rock('far' if n=='coast' else 'near')); me.update(calc_edges=True); me.set_sharp_from_angle(angle=.62); 
        if n in('isle','stack'): me.use_fake_user=True; continue
        o=bpy.data.objects.new('rock_'+n,me); coll.objects.link(o)
ROOT=os.environ.get('HARBOR','/home/claude/harbor')
if __name__=='__main__':
    clear(); S=bpy.context.scene; C={}
    for n in('rock','town','plants','props','boats','life'): C[n]=bpy.data.collections.new(n); S.collection.children.link(C[n])
    parts=(sys.argv[1] if len(sys.argv)>1 else 'all').split(',')
    if parts==['all']: parts='rock,scan,town,sea,plants,props,life'.split(',')
    if 'rock' in parts: rocks(C['rock'])
    if 'scan' in parts: import scans; scans.build(C['rock'])
    if 'town' in parts: import town; town.build(C['town'])
    if 'sea' in parts: import sea,town; sea.floor(C['rock']); town.corals(C['rock'])
    if 'plants' in parts: import plants,town; plants.build(C['plants'],town.REG,np.load(f'{ROOT}/out/shore.npz')['H'])
    if 'props' in parts: import props; props.build(C['props']); props.boats(C['boats'])
    if 'life' in parts:
        import life; life.build(C['life']); S['banners']=np.array([q[:3] for q in life.banner_spec()]).ravel().tolist()
    print('tris',sum(len(m.loops)-2*len(m.polygons) for m in bpy.data.meshes),'objs',len(bpy.data.objects),'%.0fs'%(time.time()-t0))
    bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/out/scene.blend',compress=False); print('saved %.0fs'%(time.time()-t0))
