(ids=>{
  if(!location.pathname.startsWith('/tiktokstudio/analytics') || !ids.every(k=>/^[0-9]{15,23}$/.test(k))) return false;
  const state=window.__reelPanels={rows:{},failed:[],done:false};
  const delay=n=>new Promise(resolve=>setTimeout(resolve,n));
  (async()=>{
    const queue=[...ids], retried=new Set();
    for (const id of queue){
      const f=document.createElement('iframe');
      f.width=960;f.height=680;
      f.style.cssText="position:fixed;top:0;right:0;z-index:99999";
      const path='/tiktokstudio/analytics/'+id+'/overview';
      f.src=path;
      document.body.prepend(f);
      let seen=false;
      for(let tick=0;tick<20;tick++){
        await delay(850);
        const d=f.contentDocument;
        if(!d)continue;
        const t=d.body?.innerText||'';
        if(/captcha|verify your identity|log in to tiktok|complete the puzzle/i.test(t.slice(0,130))||d.querySelector('input[type=password],iframe[src*="captcha"]')){
          state.error='signin';return;
        }
        if(d.location.pathname!==path||!t.includes('New followers')||!t.includes('Posted on '))continue;
        if(!seen){seen=true;continue}
        const report=t.split('Posted on ').at(-1).split('Retention rate')[0].split('Chart shows')[0].slice(0,360);
        const sources=t.split('Traffic source\n')[1]?.split('Search queries')[0].slice(0,450);
        state.rows[id]=[report,t.match(/Updated on ([0-9/]+)/)?.[1],sources];
        break;
      }
      f.remove();
      if(!state.rows[id]){
        if(!retried.has(id)&&retried.size<2){
          retried.add(id);
          queue.push(id);
        }else state.failed.push(id);
      }
      if(state.failed.length>=3){state.error='missing panels';return}
      await delay(500);
    }
    state.done=true;
  })().catch(()=>state.error='panel error');
  return true;
})
