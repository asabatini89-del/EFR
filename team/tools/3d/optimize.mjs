// node optimize.mjs in.glb out.glb (npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer)
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {weld,simplify,dedup,prune,meshopt,simplifyPrimitive} from '@gltf-transform/functions';import {MeshoptSimplifier,MeshoptEncoder} from 'meshoptimizer';
await MeshoptSimplifier.ready;await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder});
const d=await io.read(process.argv[2]);await d.transform(dedup(),weld());
let t=0;for(const m of d.getRoot().listMeshes()){const n=m.getName();for(const p of m.listPrimitives()){const c=p.getIndices().getCount()/3;
 const r=/paint/.test(n)?.42:/glass/.test(n)?.6:/trim|inner|lamp|led|tail/.test(n)?.3:/_black|_alu|_steel|_spring/.test(n)?.75:1;
 if(c>1500&&r<1)simplifyPrimitive(p,{simplifier:MeshoptSimplifier,ratio:r,error:/glass/.test(n)?.0006:/shell/.test(n)?.0012:.002});const c2=p.getIndices().getCount()/3;t+=c2;if(c>8000)console.log(n,c,c2)}}
console.log('tris',t);await d.transform(prune({keepAttributes:true,keepLeaves:true}),meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:14,quantizeNormal:10}));await io.write(process.argv[3],d);
