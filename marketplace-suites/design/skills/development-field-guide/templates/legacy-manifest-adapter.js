// Data-only adapter: the renderer consumes the validated portable manifest.
export function adaptManifest(manifest){
 const sections=new Map(),sets=[];
 for(const s of manifest.sets){
  const menuImages={},categoryIds=new Set();
  for(const c of s.captures){
   const groupId=encodeURIComponent(s.id)+'--'+encodeURIComponent(c.id);
   if(!sections.has(c.category_id))sections.set(c.category_id,{id:c.category_id,name:c.category_name,subtitle:'Verified screen references',groups:[]});
   const section=sections.get(c.category_id);categoryIds.add(c.category_id);
   section.groups.push({id:groupId,name:c.screen_name,short:c.screen_name,terms:c.elements.map(e=>({id:e.id,title:e.name,desc:e.description,bounds:e.bounds}))});
   menuImages[groupId]={file:c.asset,alt:c.screen_name,caption:[s.environment+' · '+s.version,c.capture_kind,c.viewport.width+'×'+c.viewport.height,c.viewport.input,c.provenance,c.fixture_notice].filter(Boolean).join(' · '),capture:c};
  }
  const note=[s.verification_note,s.identity_note,s.feature_gates&&Object.entries(s.feature_gates).map(([k,v])=>k+': '+String(v)).join(' · '),s.coverage_gaps?.length?'Coverage gaps: '+s.coverage_gaps.join('; '):''].filter(Boolean).join(' · ');
  // Unavailable environments remain explicit, even if no capture is available.
  if(!categoryIds.size){const id='unavailable-'+s.id;sections.set(id,{id,name:'Unavailable',subtitle:'No verified captures',groups:[]});categoryIds.add(id)}
  sets.push({...s,label:s.environment+' · '+s.version+(s.status==='example'?' · EXAMPLE':s.status==='unavailable'?' · Unavailable':''),detail:'Build: '+s.build_id+' · Source: '+(s.source_revision||'not available')+' · Artifact: '+(s.artifact_digest||'not available'),note,sections:[...categoryIds],images:{},menuImages});
 }
 return {defaultSet:manifest.default_set_id,currentSets:manifest.current_set_ids,sets,sections:[...sections.values()]};
}
