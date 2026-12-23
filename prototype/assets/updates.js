/* Discovery reads metadata only; downloading starts with an explicit button press. */
window.LetterUpdates=(()=>{
  let dialog,offer=null,downloading=false,pending=null,nativeVersion=0,fullFallback=false;
  const byId=id=>document.getElementById(id);
  const terminal=new Set(['available','current','check-error','busy']);
  function show(){if(!dialog.open)dialog.showModal();}
  function amount(bytes){return bytes<1024*1024?(bytes/1024).toFixed(0)+' KB':(bytes/1024/1024).toFixed(1)+' MB';}
  function renderAvailable(message=''){
    fullFallback=false;
    byId('update-heading').textContent='Đã có bản cập nhật mới.';
    byId('update-status').textContent=message||(offer?.nativeRequired?'Cần cài phiên bản ứng dụng mới.':'');
    byId('update-progress').hidden=true;byId('update-later').disabled=false;
    const button=byId('update-install');button.disabled=false;button.textContent=message?'thử lại':offer?.nativeRequired?'tải bản ứng dụng mới':'cập nhật';
    show();
  }
  function receive(event){
    const data=event.detail;if(!data||typeof data!=='object')return;
    nativeVersion=data.nativeVersion||nativeVersion;
    if(data.version)offer=data;
    if(data.phase==='available'){if(!downloading)renderAvailable();}
    else if(['downloading','fallback','verifying','installing'].includes(data.phase)){
      if(data.phase==='fallback')fullFallback=true;
      downloading=true;show();byId('update-heading').textContent='Đang cập nhật…';
      const percent=data.total>0?Math.max(0,Math.min(100,Math.floor(data.loaded*100/data.total))):0;
      const track=byId('update-progress');track.hidden=false;track.setAttribute('aria-valuenow',String(percent));track.firstElementChild.style.width=percent+'%';
      byId('update-status').textContent=data.phase==='verifying'?'Đang kiểm tra gói cập nhật…':data.phase==='installing'?'Đang áp dụng bản cập nhật…':(fullFallback?'Đang tải gói đầy đủ · ':'')+percent+'%'+(data.total>0?' · '+amount(data.loaded)+' / '+amount(data.total):'');
      byId('update-install').disabled=true;byId('update-later').disabled=true;
    }else if(data.phase==='download-error'){
      downloading=false;renderAvailable(data.message||'Chưa tải được bản cập nhật. Thử lại nhé.');
    }else if(data.phase==='current'){
      downloading=false;offer=null;if(dialog.open)dialog.close();
    }
    if(pending&&terminal.has(data.phase)){
      clearTimeout(pending.timer);const task=pending;pending=null;
      if(data.phase==='check-error')task.reject(new Error(data.message));else task.resolve(data);
    }
  }
  function init(){
    document.body.insertAdjacentHTML('beforeend',`<dialog id="app-update-dialog" class="app-update-dialog" aria-labelledby="update-heading"><h2 id="update-heading">Đã có bản cập nhật mới.</h2><p id="update-status" role="status" aria-live="polite"></p><div id="update-progress" class="update-progress" role="progressbar" aria-label="Tiến độ tải cập nhật" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" hidden><span></span></div><div class="update-actions"><button id="update-later" type="button">để sau</button><button id="update-install" type="button" class="primary">cập nhật</button></div></dialog>`);
    dialog=byId('app-update-dialog');window.addEventListener('letter-update-state',receive);
    dialog.addEventListener('cancel',event=>{if(downloading)event.preventDefault();});
    byId('update-later').onclick=()=>{if(!downloading)dialog.close();};
    byId('update-install').onclick=()=>{
      if(!offer||downloading)return;
      if(offer.nativeRequired){location.href=offer.apkUrl;return;}
      if(nativeVersion<9){byId('update-status').textContent='Cần cài phiên bản ứng dụng mới.';return;}
      downloading=true;byId('update-install').disabled=true;byId('update-later').disabled=true;
      byId('update-progress').hidden=false;byId('update-progress').setAttribute('aria-valuenow','0');byId('update-progress').firstElementChild.style.width='0%';byId('update-status').textContent='0%';
      window.LetterNative.postMessage('install-update:'+offer.version);
    };
  }
  function check(){
    if(!window.LetterNative)return Promise.resolve({phase:'current'});
    if(downloading)return Promise.resolve({phase:'busy'});
    if(pending)return pending.promise;
    let resolve,reject;const promise=new Promise((yes,no)=>{resolve=yes;reject=no;});
    const timer=setTimeout(()=>{if(pending?.promise===promise){pending=null;reject(new Error('Chưa kiểm tra được bản cập nhật. Thử lại nhé.'));}},45000);
    pending={promise,resolve,reject,timer};
    try{LetterNative.postMessage('check-update');}catch(error){clearTimeout(timer);pending=null;reject(error);}
    return promise;
  }
  function back(){if(!dialog?.open)return false;if(!downloading)dialog.close();return true;}
  return {init,check,back,get busy(){return downloading;}};
})();
