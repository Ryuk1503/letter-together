/* Delivery timing is saved with the draft; the server performs scheduled delivery. */
window.LetterSchedule=(()=>{
  const byId=id=>document.getElementById(id);
  let scheduledAt=null,dialog,mode='now',initialized=false;
  const format=value=>new Date(value).toLocaleString('vi-VN',{hour:'2-digit',minute:'2-digit',day:'2-digit',month:'2-digit',year:'numeric'});
  function restore(value){scheduledAt=Number.isSafeInteger(value)&&value>0?value:null;if(initialized)render();}
  function render(){
    const button=byId('compose-schedule');button.classList.toggle('has-schedule',!!scheduledAt);
    button.title=scheduledAt?'Gửi lúc '+format(scheduledAt):'Gửi ngay lập tức';button.setAttribute('aria-label','Chọn thời gian gửi: '+button.title);
  }
  function select(value){
    mode=value;byId('schedule-fields').hidden=mode==='now';byId('schedule-date').disabled=mode==='now';byId('schedule-time').disabled=mode==='now';
    for(const button of dialog.querySelectorAll('[data-delivery-mode]')){const active=button.dataset.deliveryMode===mode;button.setAttribute('aria-checked',String(active));button.classList.toggle('selected',active);}
    byId('schedule-status').textContent='';
  }
  function open(){
    if(activeScreen!=='write'||composeStep!=='writing'||dialog.open)return;
    closeComposeChoices();document.activeElement?.blur();
    const date=new Date(scheduledAt||Math.ceil((Date.now()+5*60000)/60000)*60000),pad=value=>String(value).padStart(2,'0');
    byId('schedule-date').value=`${date.getFullYear()}-${pad(date.getMonth()+1)}-${pad(date.getDate())}`;
    byId('schedule-time').value=`${pad(date.getHours())}:${pad(date.getMinutes())}`;
    select(scheduledAt?'later':'now');dialog.showModal();
  }
  function close(){if(dialog?.open)dialog.close();}
  function back(){if(!dialog?.open)return false;close();return true;}
  function init(){
    if(initialized)return;initialized=true;
    const button=document.createElement('button');button.id='compose-schedule';button.type='button';button.className='letter-schedule-button';button.innerHTML='<svg class="icon" aria-hidden="true"><use href="#clock"/></svg>';button.onclick=open;byId('compose-page-gesture').append(button);
    document.body.insertAdjacentHTML('beforeend',`<dialog id="schedule-dialog" class="schedule-dialog" aria-labelledby="schedule-heading"><form id="schedule-form"><div class="dialog-top"><h2 id="schedule-heading">gửi thư lúc nào?</h2><button type="button" class="dialog-close" id="schedule-close" aria-label="Đóng hẹn giờ">×</button></div><div class="schedule-options" role="radiogroup" aria-label="Thời gian gửi"><button type="button" role="radio" data-delivery-mode="now" aria-checked="true">gửi ngay lập tức</button><button type="button" role="radio" data-delivery-mode="later" aria-checked="false">hẹn giờ</button></div><div id="schedule-fields" class="schedule-fields" hidden><label>ngày, tháng, năm<input id="schedule-date" type="date" aria-label="Ngày gửi"></label><label>giờ<input id="schedule-time" type="time" step="60" aria-label="Giờ gửi"></label></div><p id="schedule-status" role="status"></p><div class="schedule-actions"><button type="submit" class="primary">chọn thời gian này</button></div></form></dialog>`);
    dialog=byId('schedule-dialog');byId('schedule-close').onclick=close;
    dialog.querySelectorAll('[data-delivery-mode]').forEach(button=>button.onclick=()=>select(button.dataset.deliveryMode));
    dialog.querySelector('.schedule-options').onkeydown=event=>{if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key)){event.preventDefault();select(mode==='now'?'later':'now');dialog.querySelector(`[data-delivery-mode="${mode}"]`).focus();}};
    byId('schedule-form').onsubmit=event=>{
      event.preventDefault();let value=null;
      if(mode==='later'){
        const date=byId('schedule-date').value,time=byId('schedule-time').value;value=date&&time?new Date(date+'T'+time).getTime():NaN;
        if(!Number.isSafeInteger(value)||value<=Date.now()){byId('schedule-status').textContent='chọn thời gian gửi trong tương lai.';return;}
      }
      restore(value);saveDraft();close();byId('compose-schedule').focus({preventScroll:true});
    };
    render();
  }
  return {init,restore,get:()=>scheduledAt,format,close,back};
})();
