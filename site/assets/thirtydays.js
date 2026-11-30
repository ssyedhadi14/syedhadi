/* 30 Days series: live status by date (IST), today pointer, and per-device task ticks. */
(function(){
  var KEY='td_done_2026';
  function load(){try{return JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){return []}}
  function save(a){try{localStorage.setItem(KEY,JSON.stringify(a))}catch(e){}}
  // today in India time
  var now=new Date(Date.now()+(330+new Date().getTimezoneOffset())*60000);
  var y=now.getFullYear(),m=now.getMonth(),d=now.getDate();
  var today=(y>2026||(y===2026&&m===11&&d>30))?31:(y===2026&&m===11)?d:0;
  var done=load();
  function paint(){
    document.querySelectorAll('[data-day]').forEach(function(el){
      var n=+el.getAttribute('data-day');
      el.classList.toggle('is-live',n<=today);
      el.classList.toggle('is-today',n===today);
      el.classList.toggle('is-done',done.indexOf(n)>-1);
      var st=el.querySelector('[data-status]');
      if(st)st.textContent=n===today?'Today':(n<today?'Out now':'Inbox Dec '+n);
    });
    var mine=document.querySelector('[data-mine]');if(mine)mine.textContent=done.length;
    document.querySelectorAll('[data-phase-prog]').forEach(function(el){
      var r=el.getAttribute('data-phase-prog').split('-'),a=+r[0],b=+r[1],c=0;
      done.forEach(function(x){if(x>=a&&x<=b)c++});
      el.textContent=c?('You have finished '+c+' of '+(b-a+1)+' tasks in this block.'):'';
    });
    document.querySelectorAll('[data-done]').forEach(function(cb){cb.checked=done.indexOf(+cb.getAttribute('data-done'))>-1});
  }
  document.querySelectorAll('[data-done]').forEach(function(cb){
    cb.addEventListener('change',function(){var n=+cb.getAttribute('data-done');done=done.filter(function(x){return x!==n});if(cb.checked)done.push(n);save(done);paint()});
  });
  var box=document.querySelector('[data-today]');
  if(box&&today>0){
    var h=box.querySelector('[data-today-h]'),p=box.querySelector('[data-today-p]'),a=box.querySelector('[data-today-a]');
    if(today>30){h.textContent='All 30 days are out';p.textContent='The full series is here. Work through it at your own pace, one task a day.';a.textContent='Start at Day 1'}
    else{var t=document.querySelector('.td-track [data-day="'+today+'"]');
      h.textContent='Today is Day '+today+' of 30';
      if(t){p.textContent=t.getAttribute('title');a.href=t.getAttribute('href')}
      a.textContent='Read Day '+today}
  }
  paint();
})();
