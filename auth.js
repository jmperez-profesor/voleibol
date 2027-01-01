const invite=location.hash.includes('type=invite')
const endpoint='https://gvlgepkfsotstyscbkhc.supabase.co',publicKey='sb_publishable_Auuxfs4jRXOY-SlEvvjDuw_t0JAa2kf'
function message(text){$('msg').textContent=text}
if(!endpoint||!publicKey||!window.supabase){
 message('Conexión con Supabase pendiente.');$('login').hidden=true
}else{
 const client=window.supabase.createClient(endpoint,publicKey,{auth:{persistSession:false}})
 const table=()=>client.from('vv_projects')
 let recovery=false
 client.auth.onAuthStateChange((event,session)=>{
  if(event==='SIGNED_OUT') location.replace(location.pathname)
  if(event==='PASSWORD_RECOVERY'||(['INITIAL_SESSION','SIGNED_IN'].includes(event)&&session&&invite)){
   recovery=true;$('login').hidden=true;$('reset').hidden=false;message('Elige al menos 12 caracteres.')
  }
 })
 message('Acceso reservado al equipo técnico.')
 $('recover').onclick=async()=>{
  if(!$('email').reportValidity())return
  const {error}=await client.auth.resetPasswordForEmail($('email').value,{redirectTo:location.origin+location.pathname})
  message(error?'No se pudo solicitar la recuperación.':'Si la cuenta existe, recibirás un enlace por correo.')
 }
 $('reset').onsubmit=async e=>{
  e.preventDefault()
  const {error}=await client.auth.updateUser({password:$('newpass').value})
  if(error)return message('Comprueba la contraseña o solicita otro enlace.')
  await logout()
 }
 async function logout(){await client.auth.signOut({scope:'local'});location.replace(location.pathname)}
 $('logout').onclick=logout
 async function refresh(){
  const {data:list,error}=await table().select('id,fecha').is('datos->0->>vvReport',null).order('fecha',{ascending:false})
  if(error)return $('notice').textContent='Error al consultar versiones.'
  $('versions').replaceChildren(...list.map(v=>new Option(new Date(v.fecha).toLocaleString('es-ES'),v.id)))
  $('openCloud').disabled=$('remove').disabled=!list.length
  if(!list.length)$('notice').textContent='Todavía no hay versiones compartidas.'
 }
 $('login').onsubmit=async e=>{
  e.preventDefault()
  const {data:session,error}=await client.auth.signInWithPassword({email:$('email').value,password:$('password').value})
  $('password').value=''
  if(error)return message('No se pudo iniciar sesión. Revisa el correo y la contraseña.')
  const {data:member}=await client.from('vv_members').select('perfil').eq('id',session.user.id).single()
  if(!member||recovery){message('Cuenta sin perfil autorizado.');return}
  $('role').textContent=member.perfil==='admin'?'Administrador':'Carlos · Entrenador'
  $('remove').hidden=member.perfil!=='admin'
  $('auth').hidden=true;$('workspace').hidden=false;await refresh()
  const reportRows=()=>table().select('datos').eq('datos->0->>vvReport',reportId).order('fecha',{ascending:false}).limit(1)
  readPE=async()=>{
   const {data:records,error}=await reportRows()
   if(error)throw error
   const value=records?.[0]?.datos?.[0]?.access
   return /^[0-9a-f]{64}$/.test(value)?value:''
  }
  if(member.perfil==='admin'&&accessPE){
   const enable=$('peEnable'),status=$('peAccess')
   enable.hidden=false
   enable.onclick=async()=>{
    enable.disabled=true
    try{
     await unlockPE()
     if(!unlocked){status.textContent='Abre el enlace privado original para activar el informe.';return}
     if(await readPE()!==accessPE){
      const {error}=await table().insert({datos:[{vvReport:reportId,access:accessPE}]})
      if(error||await readPE()!==accessPE)throw Error()
     }
     status.textContent='Informe activo para el cuerpo técnico.'
     enable.hidden=true
    }catch{status.textContent='No se pudo confirmar la activación. Vuelve a intentarlo.'}
    finally{enable.disabled=false}
   }
   readPE().then(value=>{if(value===accessPE){enable.hidden=true;status.textContent='Informe activo para el cuerpo técnico.'}}).catch(()=>{})
  }
  const catalogRows=fields=>client.from('vv_videos').select(fields).order('pos')
  const fields='pos,archivo,equipos,drive_id'
  let {data:videos,error:problem}=await catalogRows(fields+',nas_url')
  if(problem)({data:videos,error:problem}=await catalogRows(fields))
  library=videos||[]
  if($('versions').value)await $('openCloud').onclick()
  else openProject([])
  if(problem)$('notice').textContent='No se pudo consultar la biblioteca de Drive.'
 }
 $('share').onclick=async()=>{
  if(namespace==='demo'||!snapshot().length)return $('notice').textContent='Abre un proyecto real para compartirlo.';if(!confirm('¿Compartir los datos de todos los partidos del proyecto con el cuerpo técnico? El MP4 no se copia a Supabase.'))return
  const {error}=await table().insert({datos:snapshot()})
  $('notice').textContent=error?'No se guardó la versión.':'Versión compartida.'
  if(!error)await refresh()
 }
 $('openCloud').onclick=async()=>{
  const {data:v}=await table().select('datos').eq('id',$('versions').value).single()
  if(!v||!valid(v.datos))return $('notice').textContent='Versión no disponible o incompatible.'
  openProject(v.datos);$('notice').textContent='Versión cargada.'
 }
 $('remove').onclick=async()=>{
  if(!confirm('¿Eliminar definitivamente la versión seleccionada?'))return
  const {data:r}=await table().delete().eq('id',$('versions').value).select('id')
  $('notice').textContent=r?.length?'Versión eliminada.':'No se pudo eliminar.'
  await refresh()
 }
}
