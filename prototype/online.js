/* Device identity, server-backed mailbox and recipient lookup. No login form. */
window.LetterService=(()=>{
  const config=window.LETTER_CONFIG||{},enabled=config.mode==='online';
  const keyName='letter-together-device-key-v1',pendingKey='letter-together-pending-send-v1';
  let ready=false,poll=0,people=[],searchTimer=0,lastQuery=null,searchGeneration=0,syncing=null;
  const apiBase=(config.apiBase||'').replace(/\/$/,'');
  function errorText(error){return error instanceof Error?error.message:'Chưa kết nối được máy chủ. Thử lại nhé.';}
  function deviceKey(create=false){
    let key=localStorage.getItem(keyName);
    if(!key&&create){const bytes=crypto.getRandomValues(new Uint8Array(32));key=btoa(String.fromCharCode(...bytes)).replaceAll('+','-').replaceAll('/','_').replace(/=+$/,'');localStorage.setItem(keyName,key);}
    return key;
  }
  async function request(path,method='GET',body){
    const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),20000);
    try{
      const response=await fetch(apiBase+path,{method,headers:{'X-Device-Key':deviceKey()||'',...(body?{'Content-Type':'application/json'}:{})},...(body?{body:JSON.stringify(body)}:{}),signal:controller.signal,cache:'no-store'});
      const payload=await response.json().catch(()=>({}));
      if(!response.ok)throw new Error(typeof payload.detail==='string'?payload.detail:response.status===422?'Kiểm tra lại thông tin trước khi gửi nhé.':'Chưa hoàn tất thao tác. Thử lại nhé.');
      return payload;
    }catch(error){if(error.name==='AbortError'||error instanceof TypeError)throw new Error('Chưa kết nối được máy chủ. Thử lại nhé.');throw error;}
    finally{clearTimeout(timeout);}
  }
  function applyProfile(value){profile={name:value.name,username:value.username,avatar:value.avatar||''};saveProfile();renderProfile();people=[{id:profile.username,name:profile.name,self:true},...people.filter(p=>p.id!==profile.username)];}
  async function allLetters(folder){const records=[];let offset=0;while(true){const page=await request(`/letters?folder=${folder}&offset=${offset}&limit=200`);records.push(...page.items);if(!page.hasMore)return records;offset+=page.items.length;if(!page.items.length)throw new Error('Chưa tải được hộp thư.');}}
  async function sync(){
    if(!ready)return;if(syncing)return syncing;
    syncing=(async()=>{const [received,sent]=await Promise.all([allLetters('received'),allLetters('sent')]);
      inboxLetters.splice(0,inboxLetters.length,...received.map(record=>({...deliveredLetter(record),read:record.read,favorite:record.favorite,remote:true})));
      localSentLetters=sent.slice().reverse();renderInbox();if(activeScreen==='statistics'&&!statisticsDrag&&!statisticsFrame)renderStatistics();
    })();try{await syncing;}finally{syncing=null;}
  }
  async function register(name){deviceKey(true);const person=await request('/devices','POST',{name});applyProfile(person);ready=true;localSessionActive=true;try{localStorage.removeItem(sessionKey);}catch{};await sync();}
  async function start(){
    if(!enabled)return;
    inboxLetters.splice(0);localSentLetters=[];renderInbox();$('nav-write').disabled=true;
    if(!poll)poll=setInterval(()=>{if(ready&&!document.hidden&&activeScreen!=='write'&&!mailDelete&&!pageTurnLayer)sync().catch(()=>{});},30000);
    try{
      if(!deviceKey()){localSessionActive=false;showScreen('welcome');$('welcome-username').value='';return;}
      const person=await request('/me');applyProfile(person);ready=true;localSessionActive=true;await sync();
    }catch(error){localSessionActive=false;showScreen('welcome');$('welcome-username').value=profile.name;$('welcome-status').textContent=errorText(error);}
    finally{$('nav-write').disabled=false;}

  }
  async function updateProfile(changes){const value=await request('/me','PATCH',changes);applyProfile(value);lastQuery=null;return value;}
  function suggest(query){
    if(!enabled||!ready||query===lastQuery)return;lastQuery=query;clearTimeout(searchTimer);const generation=++searchGeneration;
    searchTimer=setTimeout(async()=>{try{const result=await request('/users?q='+encodeURIComponent(query));if(generation!==searchGeneration)return;const existing=new Map(people.map(p=>[p.id,p]));for(const person of result)existing.set(person.username,{id:person.username,name:person.name,self:person.username===profile.username});people=[...existing.values()].slice(-200);if(document.activeElement===$('compose-recipient-id'))showRecipientSuggestions();}catch{$('compose-status').textContent='Chưa tìm được người nhận. Kiểm tra kết nối nhé.';lastQuery=null;}},180);
  }
  async function send(record){
    if(!ready)throw new Error('Chưa kết nối được máy chủ.');
    const body={toId:record.toId,subject:record.subject,body:record.body,style:record.style,envelopeId:record.envelopeId,waxColor:record.waxColor};
    const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(body))));const hash=Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('');
    let pending;try{pending=JSON.parse(localStorage.getItem(pendingKey)||'null');}catch{}
    if(pending?.hash!==hash){pending={hash,clientId:crypto.randomUUID()};localStorage.setItem(pendingKey,JSON.stringify(pending));}
    const result=await request('/letters','POST',{...body,clientId:pending.clientId});await sync();localStorage.removeItem(pendingKey);return result;
  }
  const state=(id,changes)=>request('/letters/'+encodeURIComponent(id)+'?folder=received','PATCH',changes);
  const remove=(id,folder)=>request('/letters/'+encodeURIComponent(id)+'?folder='+folder,'DELETE');
  return {enabled,get ready(){return ready;},get people(){return people;},start,register,sync,updateProfile,suggest,send,state,remove,errorText};
})();
