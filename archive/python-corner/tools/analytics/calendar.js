(range=>{
  if(!location.pathname.startsWith('/tiktokstudio/analytics'))return false;
  const label=()=>[...document.querySelectorAll('span')].findLast(e=>/^[A-Z][a-z]+ 20[0-9]{2}$/.test(e.innerText)&&e.offsetWidth&&e.parentElement.querySelectorAll('button').length===2);
  if(!label())return false;
  window.__reelCalendar='loading';
  (async()=>{
    const pause=()=>new Promise(resolve=>setTimeout(resolve,375));
    for(const [month,day] of range){
      let tries=0;
      while(label()&&label().innerText!==month&&tries++<5){
        const h=label();
        h.parentElement.querySelectorAll('button')[Date.parse('1 '+h.innerText)>Date.parse('1 '+month)?0:1].click();
        await pause();
      }
      if(label()?.innerText!==month)throw Error('month');
      const btn=[...document.querySelectorAll('button[data-tux-datepicker-date-option]')].filter(e=>e.innerText.trim()===String(day)&&e.offsetWidth&&!e.disabled);
      if(btn.length!==1)throw Error('day');
      btn[0].click();
      await pause();
    }
    const apply=[...document.querySelectorAll('button')].findLast(e=>e.innerText.trim()==='Apply'&&e.offsetWidth&&!e.disabled);
    if(!apply)throw Error('apply');
    apply.click();
    window.__reelCalendar='ok';
  })().catch(()=>window.__reelCalendar='failed');
  return true;
})
