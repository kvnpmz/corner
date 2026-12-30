(cfg=>{
  const {mode,cutoff,metric,expected}=cfg;
  const path={profile:'/realkevbase/',reels:'/realkevbase/reels/',metrics:'/accounts/insights/content/'}[mode];
  if(!path||location.pathname!==path)return false;
  const data=window.__reelRead={rows:cfg.resume ? window.__reelRead.rows : {},done:false};
  function* fibers(e){
    let f=e?.[Object.keys(e||{}).find(k=>k.startsWith('__reactFiber'))];
    for(let n=0;n<38&&f;n++,f=f.return){yield f;if(f.alternate)yield f.alternate}
  }
  function* snaps(f){
    for(let h=f?.memoizedState;h;h=h.next){
      const d=h.memoizedState?.snapshot?.data;
      if(d)yield d;
    }
  }
  function profile(){
    const links=document.querySelectorAll('main a[href*="/reel/"],main a[href*="/p/"]');
    for(const f of fibers(links[links.length-1])){
      const m=f.memoizedProps?.media;
      if(!Array.isArray(m)||!m[0]?.taken_at)continue;
      for(const v of m)if(v.code&&v.taken_at)data.rows[v.code]=[v.code,String(v.pk),v.taken_at,v.product_type,v.caption?.text,v.like_count,v.comment_count];
      return m.slice(4).filter(v=>v.taken_at<cutoff).length>=3;
    }
  }
  function reels(){
    for(const a of document.querySelectorAll('main a[href*="/reel/"]')){
      const code=a.pathname.split('/').at(-2);
      const x=[...a.querySelectorAll('span')].findLast(e=>!e.childElementCount&&/^[0-9]/.test(e.innerText?.trim()));
      if(!x||!code)continue;
      scan:for(const f of fibers(x))for(const v of snaps(f))if(v.play_count!=null){
        data.rows[code]=[code,v.play_count,v.like_count,v.comment_count,v.taken_at,String(v.pk??''),v.caption?.text];
        break scan;
      }
    }
    return Object.keys(data.rows).length>=expected;
  }
  function metrics(){
    const images=document.querySelectorAll('main img');
    for(const f of fibers(images[images.length-1])){
      const p=f.memoizedProps;
      if(p?.timeframe!=90||p.mediaType!=='reels'||p.sortBy!==(cfg.sort||'highest')||String(p.metric).toLowerCase()!==metric)continue;
      for(const d of snaps(f)){
        const m=d.user?.business_manager?.medias;
        if(!m?.edges?.length)continue;
        for(const {node:v} of m.edges)if(v.shortcode)data.rows[v.shortcode]=[v.shortcode,v.inline_insights_node?.metric_single_value_query?.results?.[0]?.total_value,v.creation_time,String(v.instagram_media_id??'')];
        data.more=m.page_info?.has_next_page;
        return data.more===false;
      }
    }
  }
  let last=-1,same=0,n=0;
  function step(){
    if(location.pathname!==path||document.querySelector('input[type=password],iframe[src*="captcha"]')){data.error='signin';return}
    const stop=({profile,reels,metrics})[mode]();
    const size=Object.keys(data.rows).length;
    if(document.hidden){setTimeout(step,1300);return}
    same=size===last?same+1:0;last=size;
    if(stop||same>=12||++n>170){data.done=true;return}
    scrollTo(0,same>0 && same%4===0 ? document.documentElement.scrollHeight-2*innerHeight : document.documentElement.scrollHeight);
    setTimeout(step,950);
  }
  step();
  return true;
})
