(cutoff => {
  if (location.pathname !== '/@realkevbase' || !document.body.innerText.includes('Edit profile')) return false;
  const counts = ['followers-count','following-count','likes-count'].map(k =>
    document.querySelector('[data-e2e="'+k+'"]')?.innerText);
  const data = window.__reelRead = {counts, rows:{}, done:false};
  function card(e) {
    let f=e[Object.keys(e).find(k=>k.startsWith('__reactFiber'))];
    for(let i=0;i<20&&f;f=f.return,i++) for(let h=f.memoizedState;h;h=h.next){
      const o=h.memoizedState;
      for(const v of [o,o?.[0],o?.current,o?.value,o?.item,o?.[0]?.value,o?.[0]?.item]){
        if(!v?.createTime || !v.stats || !e.pathname.endsWith('/'+v.id) || (v.author?.uniqueId && v.author.uniqueId !== 'realkevbase')) continue;
        const t=v.stats;
        data.rows[v.id]=[e.pathname,String(v.id),v.createTime,v.desc,v.imagePost?'Photo':'Video',
          t.playCount,t.diggCount,t.commentCount,t.shareCount,t.collectCount,v.video?.duration];
        return;
      }
    }
  }
  let previous = -1, same = 0, loops = 0;
  function scan(){
    if (location.pathname !== '/@realkevbase' || [...document.querySelectorAll('input[type=password],[role=dialog]')].some(e =>
      e.checkVisibility() && e.offsetWidth && (e.matches('input[type=password]') || /verify|captcha|security check|log in|sign up/i.test(e.innerText || '')))) {
      data.error='dialog';return;
    }
    document.querySelectorAll('a[href*="/@realkevbase/video/"],a[href*="/@realkevbase/photo/"]').forEach(card);
    const rows=Object.values(data.rows);
    loops++;
    if(!rows.length && (document.body.innerText.includes('Something went wrong') || loops>=30)) {
      data.error='load';return;
    }
    same = rows.length === previous ? same+1 : 0;
    previous = rows.length;
    if((rows.length && (rows.filter(v=>Number(v[2])<cutoff).length>=4 || same>=8)) || loops>120) {
      data.done=true;return;
    }
    scrollTo(0,document.scrollingElement.scrollHeight);
    setTimeout(scan,1150);
  }
  scan();
  return true;
})
