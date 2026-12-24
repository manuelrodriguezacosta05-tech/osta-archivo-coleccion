-- Prueba de los mods en la copia aislada: entra en casa y en un mapa de excavacion con una copia de la partida.
-- Cada linea del resultado es BIEN o FALLO; lo que los mods escriben en su registro lo revisa salud.py.
local UI,Guide,Ops,Panel=...
local H=require('UEHelpers');local Maps=require('mapas')
local Piezas,Datos,Analisis=require('OstaUI.piezas'),require('OstaUI.datos'),require('OstaUI.analisis')
local file='__OUT__'
local function w(s) local f=io.open(file,'a');f:write(s..'\n');f:close() end
local function try(name,fn)
    local ok,e=pcall(fn);w((ok and 'BIEN ' or 'FALLO ')..name..(ok and '' or ': '..tostring(e):gsub('\n',' ')))
end
local function map() return H.GetWorld():GetFName():ToString() end
local casco
local function go(name) H.GetGameInstance().CurrentSave=1
    StaticFindObject('/Script/Engine.Default__KismetSystemLibrary'):ExecuteConsoleCommand(H.GetWorld(),'open '..name,nil) end
local function panels()
    local old=Panel.view
    for i,v in ipairs(Panel.views) do Panel.view=i;local s=Panel.spec(Ops);assert(s and s.title,'vista '..v.title) end
    Panel.view=old
end
local function placas() local P=require('placas');assert(P.armas==0 or P.puestas==P.armas or P.puestas>0 and next(P.sin_sitio)~=nil,'hay '..P.armas..' armas expuestas y '..P.puestas..' placas') end
local function espanol()
    local list,n,mal=Datos.get().nombres,0,nil
    for _,a in ipairs(FindAllOf('ItemParent_C') or {}) do if a:IsValid() then
        local es=list[a:GetClass():GetFullName():match(' (.+)$')];if es then n=n+1;if a.ItemName:ToString()~=es then mal=a.ItemName:ToString() end end end end
    assert(n>20 and not mal,'sin traducir: '..tostring(mal));assert(require('idioma').textos>50 and not require('idioma').fallo,'los menús siguen en inglés')
end
-- El modo de entrada que manda en el menu de inicio: si el ultimo no es el nuestro, alli no llegan ni el raton ni las teclas.
local entrada;for k,v in pairs({SetInputMode_UIOnlyEx='interfaz',SetInputMode_GameAndUIEx='los dos',SetInputMode_GameOnly='juego'}) do pcall(RegisterHook,'/Script/UMG.WidgetBlueprintLibrary:'..k,function() entrada=v end) end
local dig
local steps={
 [7]=function()
    try('ratón y teclas en el menú de inicio',function() assert(require('pausa')._s().modo=='inicio' and UI.IsOpen(),'no sale nuestro menú');assert(entrada=='juego','el último modo puesto es '..tostring(entrada)) end)
    UI.Set('casa','placas',true)
    UI.Set('lamparas','serie',true)
    UI.Set('maps','tiempo',true)
    UI.Set('maps','hojas',true)
    for _,k in ipairs({'noche','reloj','luciernagas'}) do UI.Set('maps',k,true) end
    UI.Set('casa','idioma',true);for _,k in ipairs({'estaciones','cielo','aves','lluvia'}) do UI.Set('maps',k,true) end;for _,k in ipairs({'colocar','llaves','estufa','radio'}) do UI.Set('hogar',k,true) end;UI.Set('casa','letras',true);require('estacion').fijo=4
    go('Home')
 end,
 [19]=function()
    try('entrar en casa',function() assert(map()=='Home',map()) end)
    try('leer los datos de la colección',function() assert(Datos.get(),'sin datos') end)
    try('contar lo que hay en casa',function()
        local n=0;for path in pairs(Datos.get().items) do local c=Piezas.count(path);if c and c.casas[1] and c.here then n=n+1 end end
        assert(n>20,'solo '..n..' clases') end)
    try('reconocer objetos',function()
        local n=0;for _,a in ipairs(FindAllOf('ItemParent_C') or {}) do
            if n<25 and a:IsValid() and a.IsPart~=true and not a:IsA('/Game/Items/CrateParent.CrateParent_C') then
                local d=Analisis.describe(a);assert(d and d.name,'objeto sin nombre');Piezas.spec(d,a);n=n+1 end end
        assert(n>5,'solo '..n..' objetos') end)
    try('panel de la guía',panels)
    try('dinero y necesidades',function() local g=H.GetGameInstance();assert(tonumber(g.Satiation) and tonumber(g.Hydration),'han cambiado') end)
    try('abrir F8',UI.Open)
 end,
 [47]=function() local C=require('coche');COCHE_={C.faros,C.interior};C.faros,C.interior=true,true;local M=require('mascotas');MASCOTAS_=M.state;M.state={};M.pon({t='casper',x=2440,y=2660,z=180.1,yaw=170});M.pon({t='yaki',x=2385,y=2660,z=180.1,yaw=190}) end,
 [48]=function() try('coger un objeto',function() casco=H.GetWorld():SpawnActor(StaticFindObject('/Game/Items/Helmets/SSh60.SSh60_C'),{X=2500,Y=2540,Z=330},{Pitch=0,Yaw=0,Roll=0})
    H.GetPlayer():K2_SetActorLocation({X=2500,Y=2540,Z=290},false,{},true);H.GetPlayer():SetGrabbedItem(casco);assert(H.GetPlayer().ItemInHand:IsValid(),'no se puede');H.GetPlayerController():SetControlRotation({Pitch=-35,Yaw=40,Roll=0}) end) end,
 [49]=function() local C,M=require('cartel'),require('museo');MUSEO_=C.state;C.state={};UI.Set('hogar','museo',true);C.pon({t='cartel_e1',x=2925,y=2782,z=268,yaw=-90})
    try('abrir y cerrar el museo',function() assert(#C.TIPOS==9,'faltan carteles');local a=M.abierto('Home');M.on=true;M.cosas()[1].usar();assert(M.abierto('Home')~=a,'la F no lo cambia');if a then M.cosas()[1].usar() end;assert(#M.rueda().opciones==6 and M.estado().title,'sin horario') end) end,
 [53]=function() try('historias de los hallazgos',function() local S,T,P=require('historias'),require('historias_textos'),require('recuerdos');local antes=S.state;S.state={};local ok,e=pcall(function() S.ritmo='A menudo';assert(#T.LISTA==26,'faltan historias')
        local J='/Game/Items/Junk/';local h=S.POR.jaan;local e={m='Birch',d=1,fin=1,p={['1']={p=J..'Horseshoe.Horseshoe_C',n='x',m='Birch',d=1},['2']={p=J..'Hammer.Hammer_C',n='x',m='Birch',d=1}}};S.casilla().h.jaan=e;S.casilla().rec={jaan=true}
        assert(S.vale(h.p[1][1],e.p['1'].p) and not S.vale(h.p[1][1],e.p['2'].p),'no reconoce las piezas');local arma=false;for p in pairs(Datos.get().items) do arma=arma or S.vale({'arma:URSS / Rusia<1946'},p) end;assert(arma,'no reconoce armas por país')
        assert(S.hoja('jaan').fin and #S.rueda().opciones==1,'sin expediente');assert(S.foto('Horseshoe'),'sin fotos');local l=P.tipos();assert(#l==1 and #P.zeta({t='rec_jaan',x=0,y=0,z=0,yaw=0}).geos()>2,'sin recuerdo') end);S.state=antes;P.tipos();assert(ok,e) end) end,
 [51]=function() try('visitas del museo',function() local C,M=require('cartel'),require('museo');assert(C._p() and C._p().k=='si','el cartel no se ve');for _,k in ipairs({'llaman','timbre','paso','museo','cerrojo','pomo'}) do assert(require('grabado').hay(k),'sin sonido '..k) end
        local e=M._ficha('Home');local f=M.nuevo();f.l=e.l;f.marcha,f.t=true,0;f.vista={k=30,c=4,d=20,t=3,co=1,me=1,an=2,h=1,p={Francia=3},y={arma=20,casco=0,medalla=5,chaleco=0}};local n=0;for d=1,13 do M._pasa('Home',f,d*1440+1439,true);n=n+f.hoy.n end;assert(n>0 and f.fama>=0 and f.fama<=100,'no viene nadie') end);require('cartel').state=MUSEO_ end,
 [50]=function() try('modo colocar',function() local C=require('colocar');C.tecla('R');C.tick(true);assert(C.activo() and casco.bHidden,'no empieza');C.tick(true);assert(C.estado().donde,'no encuentra dónde ponerlo');assert(C.estado().puntos>=30,'no palpa la forma del objeto')
        C.tecla('X');C.tick(true);assert(not C.activo() and not casco.bHidden,'no se cancela');C.tecla('R');C.tick(true);C.tick(true);C.tecla('R');C.tick(true)
        if C.puestos then assert(not casco.RootMesh:IsSimulatingPhysics(FName('None')),'no se queda quieto') else C.tecla('X');C.tick(true);H.GetPlayer():DropItemInHand() end end);if casco and casco:IsValid() then casco:K2_DestroyActor() end end,
 [52]=function() -- unos segundos despues, para que le de tiempo a colocarlas
    try('placas de las armas expuestas',placas)
    try('reloj del día',function() local r=require('reloj');assert(r.reloj(),'no está en la pared');assert(r.texto():find('^Día %d+ · '),r.texto()) end)
    try('juego en español',espanol)
    try('menú F8',function() assert(UI.IsOpen(),'no se abre');UI.Toggle() end)
    try('carteles del mercado',function()
        local k=StaticFindObject('/Game/StaticInteractables/RandomQuestPoster.RandomQuestPoster_C')
        if not k:IsValid() then LoadAsset('/Game/StaticInteractables/RandomQuestPoster.RandomQuestPoster');k=StaticFindObject('/Game/StaticInteractables/RandomQuestPoster.RandomQuestPoster_C') end
        assert(k:IsValid(),'no encuentro el cartel');local r=k:GetCDO():Reflection()
        for _,x in ipairs({'WantedItem','RewardPrice','Completed','ItemNameText'}) do assert(r:GetProperty(x):IsValid(),'ya no tiene '..x) end
        assert(H.GetPlayer():Reflection():GetProperty('LookedAtObject'):IsValid(),'ya no se sabe qué miras') end)
    try('menú de controles en español',function() local k=StaticFindObject('/Game/Menus/KeybindMenu/KeybindSlot.KeybindSlot_C');assert(k:IsValid(),'ya no existe');assert(k:GetCDO():Reflection():GetProperty('DisplayName'):IsValid(),'ha cambiado') end)
    try('acostarse',function() local b=FindFirstOf('Bed_C');b:Interacted(b.RootMesh) end)
 end,
 [54]=function() try('confirmar que duermes',function() FindFirstOf('ConfirmSleep_C')['BndEvt__ConfirmQuitToMenu_YesButton_K2Node_ComponentBoundEvent_2_OnButtonClickedEvent__DelegateSignature'](FindFirstOf('ConfirmSleep_C')) end) end,
 [65]=function()
    try('resumen del día al dormir',function() assert(require('dia').noches==1,'no se entera de que has dormido');assert(require('visitas').spec,'sin libro de visitas') end)
    try('interruptores',function() local L=require('interruptores');local a,b=L.n();assert(a>0 and b>0,'hay '..a..' y '..b..' lámparas')
        local x;for _,q in ipairs(L.cosas()) do if q.texto:find('el salón',1,true) then x=q end end;assert(x,'falta el del salón')
        local antes=L.sala(1);x.usar();assert(L.sala(1)~=antes,'el salón no cambia');x.usar();if L.sala(1)~=antes then for _,q in ipairs(L.cosas()) do if q.texto:find('el salón',1,true) then q.usar() end end end;assert(L.sala(1)==antes,'el salón no vuelve') end)
    try('encender una lámpara suelta',function() local L=require('interruptores');local function una() for _,q in ipairs(L.cosas()) do if q.lampara then return q end end end
        local x=una();local antes=x.texto;x.usar();assert(una().texto~=antes,'no cambia');una().usar();assert(una().texto==antes,'no vuelve') end)
    try('panel flotante',function() local F,E,R=require('flotante'),require('estufa'),require('radio');F.show(E.panel());assert(F.on(),'no sale el de la estufa')
        local r=FindFirstOf('VEF202_C');if r:IsValid() then F.show(R.panel(r));assert(F.on(),'no sale el de la radio') end;F.show(nil);assert(not F.on(),'no se quita') end)
    try('clic de cada casa',function() local S=require('sonido');for _,k in ipairs({'Estonia','Francia','Afganistán','mando','puerta'}) do S.clic(k) end end)
    try('letras de época',function() local L=require('letras');assert(L.textos>0,'no ha cambiado ninguna');assert(require('modelo').get('/Game/Materials/BeyondRepairParent.BeyondRepairParent'):IsValid(),'no hay material para las etiquetas');local n=0
        for _,t in ipairs(FindAllOf('TextRenderComponent') or {}) do if t:IsValid() and t:GetFullName():find('PersistentLevel',1,true) and t.Font:IsValid() and t.Font:GetFName():ToString():find('^OstaLetra_') then n=n+1 end end;assert(n>0,'los textos siguen con la del juego')
        local f=StaticFindObject('/Game/Fonts/ZTNature-Regular_Font.ZTNature-Regular_Font').CompositeFont.DefaultTypeface.Fonts[1].Font.FontFaceAsset;assert(f:IsValid() and f:GetFName():ToString():find('^OstaCara_'),'los menús siguen con la del juego') end)
    try('estufa',function() local E=require('estufa');assert(E.sitio(),'no está');local v=E.encendida;E.usar();assert(E.encendida~=v,'no cambia');E.usar() end)
    try('objetos fijos en casa',function() local P=require('rendimiento');assert(P.enganchado(),'no puede avisar al guardar');local a=P.cuantos();assert(a>100,'solo hay '..a..' fijos') end)
    try('piezas originales con las flechas',function() local A,O,Q=require('OstaUI.analisis'),require('opciones'),require('operations');local g;for _,a in ipairs(FindAllOf('ItemParent_C') or {}) do if a:IsValid() and a:GetClass():GetFullName():find('/Receivers/') and #A.slots(a)>1 then g=a;break end end
        assert(g,'ningún arma tiene huecos');local v=Q.aim_target;Q.aim_target=function() return g end;O.flecha('abajo');O.paso(true);assert(O.abierto() and #O.spec().title>1,'no se abre');O.flecha('abajo');O.paso(true);local a=O.abierto() and O.spec();O.paso(false);Q.aim_target=v;assert(a and #a.rows>1 and #a.title>1,'no enseña las piezas') end)
    try('buzón, cartas y periódico',function() local B,P,E=require('buzon'),require('papel'),require('expediciones');assert(#B.cosas()==1,'no está el buzón')
        for _,x in ipairs({{t='hola'},{t='carta',id='arvo1'},require('periodico').redacta(1,8,require('periodico').semana(),nil,1)}) do P.pon(B._hoja(x),'x');assert(P.viva(),'no se ve: '..x.t) end;P.quita()
        local g=E.gran_historia();if g then assert(#g.caps==10 and g.gran==true and g.caps[10][4],'la gran expedición no llega entera') end end)
    try('decorar por Navidad',function() local N,C,O=require('navidad'),require('correo'),require('operations');local v,st=N.forzar,N.state;N.forzar={12,24};N.state={};N.tick(1)
        local l=H.GetPlayer():K2_GetActorLocation();for i,d in ipairs(N.TIPOS) do assert(not N.pon({t=d.t,x=l.X+i*60,y=l.Y+900,z=l.Z+200,yaw=0,e=d.e and d.e[2],c=2,b=d.donde=='tendido' and {l.X+300,l.Y+900,l.Z+260} or nil}),d.t) end
        for _,x in ipairs(N.hechos().l) do x.k=#N.zeta(x).pasos end;N.tick(1);assert(N.puesto()>=#N.TIPOS,'no se ven los adornos: '..N.puesto())
        N.saca(N.hechos().l[1]);N.tick(1);assert(#N.hechos().l==#N.TIPOS-1,'no se quitan');local guardado=N.state;N.state={};N.load(guardado);assert(#N.hechos().l==#N.TIPOS-1,'no se guardan')
        for _,q in pairs(C.navidad) do for _,c in ipairs(q) do if c.regalo then O.class(c.regalo) end;for _,r in ipairs(c.r or {}) do assert(C.sigue[r[2]],c[1]) end end end
        N.forzar={7,1};N.tick(1);assert(N.puesto()==0,'no se recoge');N.forzar,N.state=v,st end)
    try('menú radial y construcción',function() local R,K=require('radial'),require('construir');R.abre(R.raiz(),true);local w=R._w();assert(w and w.root:IsInViewport() and w.n>=5,'no se abre');for i=1,w.n do assert(w.ico[i].i:IsValid(),'falta un icono') end
        R._apunta(1);R.tick(true,.016);assert(select(2,R._w())==1,'no elige con el ratón');R.cierra();assert(not R.abierto and not R._w(),'no se cierra');K.empieza(require('navidad').TIPOS[1]);assert(K.activo(),'no empieza a construir');K.acaba();assert(not K.activo()) end)
    try('contestar cartas',function() local B,P,C,O=require('buzon'),require('papel'),require('correo'),require('operations');local n=0
        for k,s in pairs(C.sigue) do if s.regalo then assert(O.class(s.regalo),k) end;for _,r in ipairs(s.r or {}) do n=n+1;assert(C.sigue[r[2]],k..' no lleva a ninguna carta') end end;assert(n>10,'faltan respuestas')
        local h=B._hoja({t='carta',id='arvo1'});P.pon(h,'x');P.marca(h,2,'x');assert(#h.r==3 and P.viva(),'no salen las respuestas');P.quita() end)
    try('portadas en español',function() local M=require('portadas');for _,k in ipairs({'Books/AKBook.AKBook','Food/LemonadeBottle.LemonadeBottle','Books/AR15Book.AR15Book'}) do
        local l=H.GetPlayer():K2_GetActorLocation();local a=H.GetWorld():SpawnActor(require('operations').class('/Game/Items/'..k..'_C'),{X=l.X,Y=l.Y,Z=l.Z+2500},{Pitch=0,Yaw=0,Roll=0});M._repasa(a.RootMesh);local si=false
        for i=0,a.RootMesh:GetNumMaterials()-1 do si=si or a.RootMesh:GetMaterial(i):GetFName():ToString():find('^OstaPortada')~=nil end;a:K2_DestroyActor();assert(si,'sigue la original: '..k) end end)
    try('radio',function() local R=require('radio');R.leer();assert(StaticFindObject('/Script/MediaAssets.MediaPlayer'):IsValid() and StaticFindObject('/Script/MediaAssets.MediaSoundComponent'):IsValid(),'el motor ya no trae el reproductor')
        local f=io.open(R.carpeta..'\\.lista\\lista.lua');if f then local s=f:read('a');f:close();if s:find('{f=',1,true) then local e;for _,x in ipairs(R.emisoras) do e=e or x.t and x end;assert(e,'no lee las emisoras propias');local i,t=R.ahora(e);assert(i>=1 and t>=0 and t<e.t[i].s,'la emisora se pierde') end end
        local D=require('emisoras');for _,p in ipairs({'Estonia','Francia','Balcanes','Afganistan'}) do assert(D[p] and #D[p]>=5,'faltan emisoras: '..p) end;assert(R.emisoras[1].u,'no salen las del país') end)
    try('radio de los coches',function() local R,C=require('radio'),require('radiocoche');for k in ('LadaNiva LadaNivaLight LadaNivaLong LadaNivaLongBlack LadaNivaLongWhite LadaPickup LadaPickupBlack LadaPickupBlue PlayerCar PlayerCarTan UAZ469 VolgaBlue VolgaCheap GAZTruck'):gmatch('%S+') do LoadAsset('/Game/StaticInteractables/Vehicles/PlayerCars/'..k..'.'..k);assert(StaticFindObject('/Game/StaticInteractables/Vehicles/PlayerCars/'..k..'.'..k..'_C'):IsValid() and C.coches[k..'_C'],'coche sin radio: '..k) end
        local n=0;for _,x in ipairs(R._aparatos()) do if x.tipo=='coche' then n=n+1;assert(R.panel(x.a),'no sale su panel') end end;assert(n==1,'coches con radio: '..n) end)
    try('lista del panel a mano',function() local v=Panel.view;Panel.on=true;Panel.view=2;local a=Panel.spec(Ops).status;Panel.pasa(1);local b=Panel.spec(Ops).status;Panel.pasa(-1);local c=Panel.spec(Ops).status;Panel.view=v;assert(a==nil or a~=b and a==c,tostring(a)..' '..tostring(b)..' '..tostring(c)) end)
    try('coche: faros, luz, figuritas y mapa',function() local C=require('coche');local c;for _,x in pairs(C._coches()) do c=x end;assert(c and not c.p and c.a:IsValid(),'sin montar');assert(c.faros and c.foco:IsValid() and c.interior and c.techo:IsValid(),'sin luces');C.faros,C.interior=COCHE_[1],COCHE_[2]
        assert(c.puntos.faros and c.puntos.interior and c.puntos.mapa and #C.cosas()>=3,'faltan mandos');local h=C.hoja();assert(#h.sitios==10 and h.mapa=='estonia' and h.nota~='','el mapa está vacío');local P=require('papel');P.mapa(h,'Doblar');local v=P.viva();P.quita();assert(v,'no se abre el mapa') end)
    try('viajar solo mirando al volante',function() local C=require('coche');local n=0;for _,c in pairs(C._coches()) do n=n+1;assert(c.v and #c.tipos>0,'coche sin volante');assert(c.visto==false,'el menú de viaje se abre sin mirar al volante');for _,q in ipairs(c.tipos) do assert(q[1]:GetCollisionObjectType()==4) end;local l=H.GetPlayer():K2_GetActorLocation();local x,y=l.X,l.Y;assert(C.sienta(c) and C.sentado,'no se sienta');C.levanta();l=H.GetPlayer():K2_GetActorLocation();assert(not C.sentado and math.abs(l.X-x)+math.abs(l.Y-y)<5 and H.GetPlayer().CharacterMovement.MovementMode==1,'no se levanta bien') end;assert(n>0,'sin coche') end)
    try('modelos nuevos en su sitio',function() local A=require('aspecto');assert(A.cuantos()>=5,'solo hay '..A.cuantos()..' vestidos');local n=0;for _,a in ipairs(FindAllOf('ItemRack_C') or {}) do if a:IsValid() and a:GetFullName():find('PersistentLevel',1,true) then assert(not a.RootMesh:IsVisible() and A.visto(a.RootMesh),'se ve el panel del juego');n=n+1 end end;assert(n>0,'sin paneles') end)
    try('arma en su soporte',function() local So,Co=require('soporte'),require('colocar');local mide;for i=1,80 do local k,v=debug.getupvalue(Co.tick,i);if not k then break end;if k=='mide' then mide=v end end;local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1500
        local s=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/Furniture/WoodSingleGunMount.WoodSingleGunMount_C'),p,{Pitch=0,Yaw=0,Roll=0});s.RootMesh:SetSimulatePhysics(false);s:K2_SetActorLocationAndRotation(p,{Pitch=0,Yaw=0,Roll=0},false,{},true);local ok,e=pcall(function() local function prueba(k) for _,a in ipairs(FindAllOf(k) or {}) do if a:IsValid() and a:GetFullName():find('PersistentLevel',1,true) and a.RootMesh:IsVisible() then return So.calcula(a,{a=s,t=So.TIPOS.WoodSingleGunMount_C,fila=1},mide,false) end end;error('no hay '..k) end
            local d,no=prueba('M1Garand_C');assert(d and math.abs(d.grados)<=8,'no cabe un Garand: '..tostring(no));d,no=prueba('M59JNA_C');assert(not d and no:find('corta'),'una pistola cabe') end);s:K2_DestroyActor();assert(ok,e) end)
    try('detectores con su lectura',function() local De,p=require('detector'),H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1500;local L={};local function crea(r,z) local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/'..r..'.'..r:match('[^/]+$')..'_C'),{X=p.X,Y=p.Y,Z=p.Z+z},{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);L[#L+1]=a;return a end
        local ok,e=pcall(function() for _,k in ipairs({'IMP-1','OrangeMetalDetector','ModernMetalDetector'}) do local a=crea('Tools/'..k,0);local r=De.viste(a,nil,false);assert(r and r.fijo:IsValid() and not a.RootMesh:IsVisible(),'sin modelo: '..k);assert(De.siente(a)==0,k..' marca en el aire');local o=a.DetectionOrigin:K2_GetComponentToWorld().Translation;local c=crea('Helmets/M35',0);c:K2_SetActorLocation({X=o.X,Y=o.Y,Z=o.Z-14},false,{},true);local s,id=De.siente(a);assert(s>.5 and id<30,k..' no nota un casco');c:K2_DestroyActor();a:K2_DestroyActor() end end);for _,a in ipairs(L) do if a:IsValid() and a.bActorIsBeingDestroyed~=true then a:K2_DestroyActor() end end;assert(ok,e) end)
    try('estanterías y vitrinas',function() local E,As=require('estantes'),require('aspecto');local n=0;local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800
        for k,f in pairs(E.modelo) do n=n+1;local q=f();local v=0;for _,x in ipairs(q) do v=v+#x[1].t/3;for _,i in ipairs(x[1].t) do assert(i>=0 and i<#x[1].v,'cara rota en '..k) end end;assert(v>150 and v<6000,k..' tiene '..v..' caras') end;assert(n==15,'hay '..n)
        for _,k in ipairs({'TwistShelf','Crates/DisplayCase'}) do local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/'..k..'.'..k:match('[^/]+$')..'_C'),p,{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);local r=As.viste(a);assert(r and r.c:IsValid() and not a.RootMesh:IsVisible(),'no se viste '..k)
            if a.Lid and k:find('Case') then assert(r.t and r.t.c:IsValid() and r.t.c:GetAttachParent():GetAddress()==a.Lid:GetAddress(),'la tapa va suelta') end;a:K2_DestroyActor() end end)
    try('botes y herramientas',function() local E=require('envases');local J={FuelCanister=1,Hammer=1,Hammer2=1,Mallet=1,Sawblade=1,LargeSawblade=1};local As=require('aspecto');local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800;local n=0;for k,f in pairs(E.modelo) do n=n+1;local c=k:gsub('_C$','');local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/'..(J[c] and 'Junk/' or 'Tools/')..c..'.'..k),p,{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);local mn,mx={},{};a.RootMesh:GetLocalBounds(mn,mx)
        local lo,hi={X=1e9,Y=1e9,Z=1e9},{X=-1e9,Y=-1e9,Z=-1e9};local g=f();local v=0;for _,x in ipairs(g) do v=v+#x[1].t/3;for _,i in ipairs(x[1].t) do assert(i>=0 and i<#x[1].v,'cara rota en '..k) end;for _,q in ipairs(x[1].v) do for _,e in ipairs({'X','Y','Z'}) do assert(q[e]==q[e],'punto sin numero en '..k);lo[e]=math.min(lo[e],q[e]);hi[e]=math.max(hi[e],q[e]) end end end;assert(v>300 and v<3000,k..' tiene '..v..' caras')
        for _,e in ipairs({'X','Y','Z'}) do assert(math.abs(lo[e]-mn[e])<.6 and math.abs(hi[e]-mx[e])<.6,k..' no mide lo mismo en '..e) end;local r=As.viste(a);assert(r and r.c:IsValid() and r.c:GetNumSections()==#g,'no se viste '..k)
        if g.rotulado then for _,t in ipairs(a:K2_GetComponentsByClass(StaticFindObject('/Script/Engine.TextRenderComponent'))) do t=t.get and t:get() or t;assert(t:GetFName():ToString()=='PriceText' or not t:IsVisible(),'letrero suelto en '..k) end end;a:K2_DestroyActor() end;assert(n==16,'hay '..n)
        for _,k in ipairs({'aceite-m','aceite-s','aceite-l','aceite-l-b','aceite-j','linaza','linaza-b','oxido','oxido-b','super','super-b','tinte'}) do local z=io.open(debug.getinfo(As.viste,'S').source:gsub('^@',''):gsub('[^/\\\\]+$','')..'../datos/letras/hoja-env-'..k..'.png','rb');assert(z,'falta la etiqueta '..k);z:close() end end)
    try('comida nueva',function() local C=require('comida');local As=require('aspecto');local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800;local n=0;for k,f in pairs(C.modelo) do n=n+1;local c=k:gsub('_C$','');local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/Food/'..c..'.'..k),p,{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);local mn,mx={},{};a.RootMesh:GetLocalBounds(mn,mx);local g=f();local lo,hi={X=1e9,Y=1e9,Z=1e9},{X=-1e9,Y=-1e9,Z=-1e9};local v=0
        for _,x in ipairs(g) do v=v+#x[1].t/3;for _,i in ipairs(x[1].t) do assert(i>=0 and i<#x[1].v,'cara rota en '..k) end;for _,q in ipairs(x[1].v) do for _,e in ipairs({'X','Y','Z'}) do assert(q[e]==q[e],'punto sin numero en '..k);lo[e]=math.min(lo[e],q[e]);hi[e]=math.max(hi[e],q[e]) end end end;assert(v>300 and v<3500,k..' tiene '..v..' caras')
        for _,e in ipairs({'X','Y','Z'}) do assert(math.abs(lo[e]-mn[e])<.7 and math.abs(hi[e]-mx[e])<.7,k..string.format(' no mide lo mismo en %s: %.2f..%.2f, y era %.2f..%.2f',e,lo[e],hi[e],mn[e],mx[e])) end;local r=As.viste(a);assert(r and r.c:IsValid() and r.c:GetNumSections()==#g and not a.RootMesh:IsVisible(),'no se viste '..k);As.quita(r);a:K2_DestroyActor() end;assert(n==35,'hay '..n) end)
    try('teclas del juego',function() local C=require('controles');local t=C.lee();for _,k in ipairs({'MoveForward+','Jump','PickUpItem','RotateRight-','Backpack'}) do assert(t[k],'no encuentro '..k) end;assert((LoadAsset('/Game/Menus/PauseMenu/ControlsMenu.ControlsMenu_C')):IsValid(),'falta la pantalla de controles') end)
    try('avisos y viajes con nuestro aspecto',function() local P=require('pantallas');local W=StaticFindObject('/Script/UMG.Default__WidgetBlueprintLibrary');for _,k in ipairs({'PauseMenu/ConfirmSleep','TravelMenus/PlayerCarTravelMenu'}) do local x=W:Create(H.GetWorld(),(LoadAsset('/Game/Menus/'..k..'.'..k:match('[^/]+$')..'_C')),H.GetPlayerController());x:AddToViewport(0);assert(x:GetVisibility()==1,'se ve la del juego: '..k);P.tick();assert(UI.IsOpen() and UI.solo and #UI.solo.filas()>=2,'no sale la nuestra: '..k);UI.solo.cierra();assert(not UI.IsOpen() and not x:IsInViewport(),'no se cierra '..k) end end)
    try('ninguna tecla trabaja en otro hilo',function() local T=require('OstaUI.teclas');assert(T.n==14,'hay '..T.n..' teclas');local D=debug.getinfo(T.tick,'S').source:gsub('^@',''):gsub('[^/\\\\]+$','')..'../../'
        for _,p in ipairs({'OstaCheatMenu/Scripts/main.lua','OstaCheatMenu/Scripts/menu.lua','OstaAutoIdentify/Scripts/main.lua'}) do local f=assert(io.open(D..p,'rb'),'no encuentro '..p);local s=f:read('a');f:close();assert(not s:find('RegisterKeyBind(',1,true) and not s:find('LoopAsync(',1,true),p..' usa el otro hilo') end end)
    try('cajones y cajas de cartón',function() local C=require('cajas');local As=require('aspecto');local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800;local n=0;for k,f in pairs(C.modelo) do n=n+1;local c=k:gsub('_C$','');local d=c:find('Crate$') and c~='FruitCrate' and 'Crates/' or c=='FruitCrate' and 'Junk/' or c=='ShippingBox' and '' or 'UXO/';local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/'..d..c..'.'..k),p,{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);local g=f()
        for w,x in ipairs({{g,a.RootMesh},{g.tapa,a.Lid}}) do if x[1] then local mn,mx={},{};x[2]:GetLocalBounds(mn,mx);local lo,hi={X=1e9,Y=1e9,Z=1e9},{X=-1e9,Y=-1e9,Z=-1e9};local v=0;for _,s in ipairs(x[1]) do v=v+#s[1].t/3;for _,i in ipairs(s[1].t) do assert(i>=0 and i<#s[1].v,'cara rota en '..k) end;for _,q in ipairs(s[1].v) do for _,e in ipairs({'X','Y','Z'}) do assert(q[e]==q[e],'punto sin numero en '..k);lo[e]=math.min(lo[e],q[e]);hi[e]=math.max(hi[e],q[e]) end end end;assert(v>300 and v<4000,k..' tiene '..v..' caras')
            for _,e in ipairs({'X','Y','Z'}) do assert(math.abs(lo[e]-mn[e])<.7 and math.abs(hi[e]-mx[e])<.7,k..(w==2 and ' (tapa)' or '')..string.format(' no mide lo mismo en %s: %.2f..%.2f, y era %.2f..%.2f',e,lo[e],hi[e],mn[e],mx[e])) end end end
        local r=As.viste(a);assert(r and r.c:IsValid() and r.c:GetNumSections()==#g and not a.RootMesh:IsVisible(),'no se viste '..k);if g.tapa then assert(r.t and r.t.c:IsValid() and r.t.c:GetNumSections()==#g.tapa and not a.Lid:IsVisible() and r.t.c:GetAttachParent():GetAddress()==a.Lid:GetAddress(),'la tapa no va con la suya en '..k) end;As.quita(r);assert(a.RootMesh:IsVisible(),'no vuelve la del juego en '..k);a:K2_DestroyActor() end;assert(n==12,'hay '..n) end)
    try('lo que sale de la tierra',function() local C=require('chatarra');local As=require('aspecto');local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800;local n=0;for k,f in pairs(C.modelo) do n=n+1;local c=k:gsub('_C$','');local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/Junk/'..c..'.'..k),p,{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);local mn,mx={},{};a.RootMesh:GetLocalBounds(mn,mx)
        local lo,hi={X=1e9,Y=1e9,Z=1e9},{X=-1e9,Y=-1e9,Z=-1e9};local g=f();local v=0;for _,x in ipairs(g) do v=v+#x[1].t/3;for _,i in ipairs(x[1].t) do assert(i>=0 and i<#x[1].v,'cara rota en '..k) end;for _,q in ipairs(x[1].v) do for _,e in ipairs({'X','Y','Z'}) do assert(q[e]==q[e],'punto sin numero en '..k);lo[e]=math.min(lo[e],q[e]);hi[e]=math.max(hi[e],q[e]) end end end;assert(v>300 and v<3000,k..' tiene '..v..' caras')
        for _,e in ipairs({'X','Y','Z'}) do assert(math.abs(lo[e]-mn[e])<.6 and math.abs(hi[e]-mx[e])<.6,k..' no mide lo mismo en '..e) end;local r=As.viste(a);assert(r and r.c:IsValid() and r.c:GetNumSections()==#g and not a.RootMesh:IsVisible(),'no se viste '..k)
        local met=false;for i=0,a.RootMesh:GetNumMaterials()-1 do met=met or a.RootMesh.StaticMesh:GetMaterial(i):GetFName():ToString()=='Metal' end;if met then a:CorrodeMetals();As.materiales(r);local si=false;for i=0,r.c:GetNumSections()-1 do si=si or r.c:GetMaterial(i):GetFName():ToString()=='MetalCorroded' end;assert(si,k..' no enseña el oxido') end;As.quita(r);a:K2_DestroyActor() end;assert(n==16,'hay '..n) end)
    try('mesas, sillas y cama',function() local Mu=require('muebles');local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800;local n=0;local B={Bookshelf={202,164,126,88,50,12},Furniture_Cube_015={68.8,50.8,30.8,11.8},WoodLowShelves={80,48.5,20},WoodHighShelves={183,146,112,80,48.5,20},Furniture_Cube_019={72},Furniture_Cube_020={72},Furniture_Cylinder_008={75.5}}
        for k in pairs(Mu.piezas) do n=n+1;local cama=k=='Bed';local a=H.GetWorld():SpawnActor(cama and (LoadAsset('/Game/StaticInteractables/Bed.Bed_C')) or StaticFindObject('/Script/Engine.StaticMeshActor'),p,{Pitch=0,Yaw=0,Roll=0});local c=cama and a.RootMesh or a.StaticMeshComponent;if not cama then local m=(LoadAsset('/Game/Meshes/Furniture/'..k..'.'..k));assert(m and m:IsValid(),'el juego ya no trae '..k);c:SetMobility(2);c:SetStaticMesh(m) end
            local mn,mx={},{};c:GetLocalBounds(mn,mx);for s=1,3 do local g=Mu.haz(k,s*97,s*31,s,nil);local lo,hi={X=1e9,Y=1e9,Z=1e9},{X=-1e9,Y=-1e9,Z=-1e9};local z={};for _,x in ipairs(g) do for _,i in ipairs(x[1].t) do assert(i>=0 and i<#x[1].v,'cara rota en '..k) end;for i,q in ipairs(x[1].v) do if x[1].n[i].Z>.9 then z[math.floor(q.Z*10+.5)]=true end;for _,e in ipairs({'X','Y','Z'}) do assert(q[e]==q[e],'punto sin numero en '..k);lo[e]=math.min(lo[e],q[e]);hi[e]=math.max(hi[e],q[e]) end end end
                for _,e in ipairs({'X','Y','Z'}) do assert(math.abs(lo[e]-mn[e])<1 and math.abs(hi[e]-mx[e])<1,k..' no mide lo mismo en '..e) end;for _,t in ipairs(B[k] or {}) do assert(z[math.floor(t*10+.5)],k..' sin balda a '..t) end end
            local r=Mu.viste(c,k);assert(r and r.o:IsValid() and c.bHiddenInGame and require('aspecto').visto(c),'mal puesto '..k);a:K2_DestroyActor() end;assert(n==16,'hay '..n) end)
    try('libros y papelería',function() local L=require('libros');local As=require('aspecto');local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800;local n,lib,vis=0,0,{};for k,f in pairs(L.modelo) do n=n+1;local c=k:gsub('_C$','');local car=c:find('Poster$')~=nil;local otro=({BoxOfBooks=1,TatteredBoxOfBooks=1,ToiletPaper=1,PaperTowel=1})[c]
        local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/'..(car and 'Furniture/' or otro and 'Junk/' or 'Books/')..c..'.'..k),p,{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);local mn,mx={},{};a.RootMesh:GetLocalBounds(mn,mx);local g=f();local lo,hi={X=1e9,Y=1e9,Z=1e9},{X=-1e9,Y=-1e9,Z=-1e9}
        for _,x in ipairs(g) do for _,i in ipairs(x[1].t) do assert(i>=0 and i<#x[1].v,'cara rota en '..k) end;for _,q in ipairs(x[1].v) do for _,e in ipairs({'X','Y','Z'}) do assert(q[e]==q[e],'punto sin numero en '..k);lo[e]=math.min(lo[e],q[e]);hi[e]=math.max(hi[e],q[e]) end end end
        for _,e in ipairs(car and {'Y','Z'} or {'X','Y','Z'}) do assert(math.abs(lo[e]-mn[e])<.6 and math.abs(hi[e]-mx[e])<.6,k..' no mide lo mismo en '..e) end;local r=As.viste(a);assert(r and r.c:IsValid() and r.c:GetNumSections()==#g,'no se viste '..k);assert(a.RootMesh:IsVisible()==car,'mal tapado '..k)
        if not car and not otro then lib=lib+1;local m=r.c:GetMaterial(0);assert(m:GetFName():ToString():find('^OstaLibro_'),'sin cubierta '..k);assert(not vis[m:GetAddress()],'cubierta repetida en '..k);vis[m:GetAddress()]=true end;As.quita(r);a:K2_DestroyActor() end;assert(lib==36 and n==59,'hay '..lib..' libros y '..n..' en total') end)
    try('lo nuevo se oxida',function() local As=require('aspecto');local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800;local function mats(c,k) local t={};for i=0,k-1 do local q=c:GetMaterial(i);t[q:IsValid() and q:GetFName():ToString() or '-']=true end;return t end
        for _,q in ipairs({'Junk/Hammer','Junk/FuelCanister','Junk/LargeSawblade','Tools/Toolbox','MetalHouseShelf','Crates/DisplayCase'}) do local k=q:match('[^/]+$');local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/'..q..'.'..k..'_C'),p,{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);local r=As.viste(a);assert(r,'no se viste '..k);pcall(function() a:CorrodeMetals() end);As.materiales(r);local s=mats(r.c,r.c:GetNumSections());for m in pairs(mats(a.RootMesh,a.RootMesh:GetNumMaterials())) do assert(m~='MetalCorroded' or s[m],k..' no enseña el oxido') end
            if r.t then assert(As.visto(a.Lid) and not a.Lid:IsVisible(),'la tapa de '..k..' no cuenta');As.quita(r);assert(a.Lid:IsVisible() and a.RootMesh:IsVisible(),'al quitarlo no vuelve '..k) end;a:K2_DestroyActor() end end)
    try('muebles con su medida',function() local E=require('estantes');local p=H.GetPlayer():K2_GetActorLocation();p.Z=p.Z+1800;for k,f in pairs(E.modelo) do local c=k:gsub('_C$','');local d=c:find('Case') and 'Crates/' or '';local a=H.GetWorld():SpawnActor(LoadAsset('/Game/Items/'..d..c..'.'..k),p,{Pitch=0,Yaw=0,Roll=0});a.RootMesh:SetSimulatePhysics(false);local mn,mx={},{};a.RootMesh:GetLocalBounds(mn,mx);a:K2_DestroyActor()
        local lo,hi={X=1e9,Y=1e9,Z=1e9},{X=-1e9,Y=-1e9,Z=-1e9};for _,x in ipairs(f()) do for _,v in ipairs(x[1].v) do for _,e in ipairs({'X','Y','Z'}) do lo[e]=math.min(lo[e],v[e]);hi[e]=math.max(hi[e],v[e]) end end end
        for _,e in ipairs({'X','Y','Z'}) do assert(math.abs(lo[e]-mn[e])<1.2 and math.abs(hi[e]-mx[e])<1.2,string.format('%s, en %s: %.1f..%.1f y el del juego %.1f..%.1f',k,e,lo[e],hi[e],mn[e],mx[e])) end end end)
    try('cada uno con su papel',function() local C,P,B=require('correo'),require('papel'),require('papeles');local D=debug.getinfo(P.pon,'S').source:gsub('^@',''):gsub('[^/\\]+$','')..'../datos/papeles/papel-';local n,k=0,{}
        local function mira(f,t) local q,p=B.de(f);k[q]=true;n=n+1;local _,l=P.cabe(t,p.l[1],p.l[2],p.l[4],p.c[3],p.c[4]);assert(l,'no cabe en '..q..': '..t:sub(1,40)) end
        for _,l in ipairs({C,C.fuera.FrenchHotel,C.fuera.AfghanHotel,C.navidad.Home,C.navidad.FrenchHotel,C.navidad.AfghanHotel,C.fiestas.Home,C.fiestas.FrenchHotel,C.fiestas.AfghanHotel}) do for _,c in ipairs(l) do mira(c[2],c[4]) end end;for _,s in pairs(C.sigue) do mira(s[1],s[3]) end
        for q in pairs(B.P) do local f=io.open(D..q..'.png','rb');assert(f,'falta el papel '..q);f:close() end;local m=0;for _ in pairs(k) do m=m+1 end;assert(n>=190 and m>=35,n..' cartas en '..m..' papeles')
        P.pon({firma='Yaki',texto='Hola.',r={{'Hola.'}}},'Guardar');assert(P.viva(),'no se abre');P.marca({r={{'Hola.'}}},1,'Guardar');P.quita() end)
    try('detectores como los de verdad',function() local O=require('oido');local S,A=O.senal,O.a;local g={A.naranja.disc,A.naranja.sens,A.moderno.disc,A.moderno.sens,O.pin};local i={A.imp.a,A.imp.b,A.imp.da,A.imp.db};A.imp.a,A.imp.b,A.imp.da,A.imp.db=0,0,0,0
        local function c(x,m,id) return {{x=x,y=0,m=m,id=id}} end;local lado,centro,otro=S('imp',c(22,50,5),1,60).nivel,S('imp',c(0,50,5),1,60).nivel,S('imp',c(-22,50,5),1,60).nivel;assert(centro<lado*.2 and centro<otro*.2,'el IMP no calla encima');A.imp.da=.3;assert(S('imp',{},1,60).nivel>.05,'el IMP no se desajusta')
        A.naranja.sens=8;for _,q in ipairs({{0,5,true},{4,5,false},{4,50,true},{5,50,false},{6,63,false},{6,70,true},{8,70,false},{10,91,true}}) do A.naranja.disc=q[1];assert((S('naranja',c(0,20,q[2]),1,60).nivel>0)==q[3],'DISC '..q[1]..' con '..q[2]) end
        O.pin=nil;A.moderno.disc,A.moderno.sens=0,8;for id,f in pairs({[5]=202,[50]=518,[70]=644,[91]=725}) do local s=S('moderno',c(0,20,id),1,60);assert(s.hz==f and s.nivel>0,'tono de '..id);assert(S('moderno',c(0,20,id),0,60).nivel==0,'canta quieto') end;O.pin=true;local a,b=S('moderno',c(0,20,5),0,60),S('moderno',c(25,20,5),0,60);assert(a.hz>b.hz and a.nivel>b.nivel,'no centra')
        A.naranja.disc,A.naranja.sens,A.moderno.disc,A.moderno.sens,O.pin=g[1],g[2],g[3],g[4],g[5];A.imp.a,A.imp.b,A.imp.da,A.imp.db=i[1],i[2],i[3],i[4]
        local P=require('papel');for _,k in ipairs({'imp','naranja','moderno'}) do P.manual(k,'Guardar');assert(P.viva(),'manual '..k);P.quita() end;assert(StaticFindObject('/Game/Sound/BeepSound.BeepSound').Volume>0,'el pitido del juego se ha quedado callado') end)
    try('viajes con su tiempo',function() local T,R=require('trayecto'),require('reloj');for a in pairs(T.LUGAR) do for b in pairs(T.LUGAR) do local x,y=T.DONDE[a],T.DONDE[b];if a~=b and x==y and x then local m,k=T.entre(a,b);assert(m and m>0 and k and k>0,'sin tiempo de '..a..' a '..b) end end end;assert(T.entre('Highway','FrenchHotel','Estonia')>1000 and T.entre('Highway','FrenchHotel','Francia')<60,'la autopista no sabe de dónde vienes');local d,h=R.dia(),R.hora();local f=R.fijo;R.fijo=nil;local h0=R.hora();local n=R.pasa(1440);assert(n==1 and math.abs(R.hora()-h0)<.01,'pasar un día no cuadra');R.pasa(-0);R.fijo=f end)
    try('negocios con horario',function() local N=require('negocios');local D=debug.getinfo(N.tick,'S').source:gsub('^@',''):gsub('[^/\\]+$','')..'../datos/letras/hoja-neg-';local n=0;for _,L in pairs(N.CALLE) do for _,q in ipairs(L) do n=n+1;local ab=0;for d=1,56 do for h=0,23 do if N.estado(q,d,h+.5) then ab=ab+1 end end end;assert(ab>80 and ab<1100,q.id..' abre '..ab..' horas de 1344');for _,k in ipairs({'h-'..q.id,'l-'..q.id..'-si','l-'..q.id..'-no'}) do local f=io.open(D..k..'.png','rb');assert(f,'falta '..k);f:close() end end end;assert(n==11,'hay '..n) end)
    try('pausa y ajustes en el F8',function() local P=require('pausa');P.refresca();assert(tonumber(UI.Get('juego2','volumen')) and tostring(UI.Get('juego','res')):find('x'),'no lee los ajustes del juego') end)
    try('ratón del F8',function() UI.Open();local x=UI._puntero();local falso={GetInputMouseDelta=function(_,d) d.DeltaX=2;d.DeltaY=0 end};UI.mueve(falso,-1);UI.mueve(falso,-1);UI.mueve(falso,-2);local d=UI._puntero()-x;UI.Close();assert(math.abs(d-60*UI.raton)<.01,'se mueve '..d) end)
    try('botín añadido',function() local b=require('botin');b.pon();for _,q in ipairs(b.MAS) do local x=StaticFindObject('/Game/ItemPools/'..q[1]..'.'..q[1]:match('[^/]+$'));local si=false;x.PossibleItems:ForEach(function(k) if k:get():GetFullName():find(q[2],1,true) then si=true end end);assert(si,'falta en '..q[1]) end end)
    try('salpicaderos con relojes',function() local n=0;for _,c in pairs(require('coche')._coches()) do assert(c.cuadro and c.cuadro.b:IsValid(),'sin relojes');n=n+1 end;assert(n>0,'sin coche') end)
    try('libro de cuentas',function() local C=require('cuentas');local l=C._l();local a=#l;local pc=H.GetPlayerController();assert(a>0 and l[a].saldo==math.floor(pc.Balance+.5),'no lleva el saldo');local h=C.hoja();assert(h.saldo and h.filas,'sin hoja');local P=require('papel');P.cuentas(h,'Cerrar');local v=P.viva();P.quita();assert(v,'no se abre el libro') end)
    try('menús nuevos',function() local T=require('OstaUI.tarjeta');local v=UI.Get('casa','letras');UI.Open();assert(UI.IsOpen(),'no se abre el F8');UI._ve(7);for _=1,60 do UI.tick(.016) end;local x;for _,q in ipairs(UI._w().f) do if q.clave=='casa.letras' then x=q end end;assert(x and x.toca,'no sale la lista');UI._actua(x);assert(UI.Get('casa','letras')~=v,'no cambian los ajustes');UI._actua(x);assert(UI.Get('casa','letras')==v,'no vuelven');UI._pon('busca','estufa');for _=1,8 do UI.tick(.016) end;assert(UI._w().n>=1 and UI._w().f[1].clave=='hogar.estufa','no busca');UI.Close();assert(not UI.IsOpen(),'no se cierra')
        local R,P=require('retos'),require('panel');local _,_,_,l=R._state();assert(type(l)=='table','sin cola de avisos');local s=P.spec(Ops);assert(s.tabs and #s.tabs.l==#P.views,'faltan iconos en el panel') end)
    try('volumen de cada cosa',function() local G=require('grabado');local n=0;for k in pairs(G.DATOS) do local b=k:gsub('%d+$','');local h=false;for _,m in ipairs(G.MANDOS) do for _,x in ipairs(m[3]) do h=h or x==b or x==b:match('^[^_]+') end end;assert(h,'sin mando: '..k);n=n+1 end;assert(n>50);for _,m in ipairs(G.MANDOS) do assert(UI.Get('sonidos',m[1])~=nil,'falta en el menú: '..m[1]) end
        local a=StaticFindObject('/Game/Sound/Coins.Coins');if a:IsValid() then assert(a.Volume==0,'las monedas del juego siguen sonando encima') end end)
    try('golpe de la pala al dar con algo',function() local G,S=require('grabado'),require('sonido');for _,q in ipairs({{'Junk/BearSkull','hueso'},{'Crates/LargeCrate','madera'},{'Junk/VodkaBottle','vidrio'},{'UXO/762x39AmmoCan','hueco'},{'Misc/Hats/Pilotka','blando'},{'Helmets/M35','metal'}}) do local m=S.material('/Game/Items/'..q[1]..'.x');assert(m==q[2],q[1]..' suena a '..m);assert(G.hay('golpe_'..m),'falta el golpe de '..m) end
        local a=StaticFindObject('/Game/Sound/ShovelHit.ShovelHit');if a:IsValid() then assert(G.on==(a.Volume==0),'el aviso de que hay un objeto no suena, o suena dos veces') end end)
    try('sonidos grabados',function() local G,S=require('grabado'),require('sonido');local d=debug.getinfo(G.tick,'S').source:gsub('^@',''):gsub('[^/\\]+$','')..'../datos/sonido/';local n=0
        for k,x in pairs(G.DATOS) do n=n+1;local f=io.open(d..k..'.wav','rb');assert(f,'falta '..k);local b=f:seek('end');f:close();assert(math.abs(b/(88200*x.c)-x.d)<.1,'no cuadra '..k);assert(x.o<=-32,'demasiado fuerte: '..k) end;assert(n>=60,'solo '..n)
        for _,c in ipairs({'niva','uaz','volga','camion'}) do assert(G.DATOS['salir_'..c] and G.DATOS['llega_'..c],'sin motor '..c) end;local on=G.on;G.on=true;local b=G.toca('faro');G.on=on;assert(b and b.g and b.g<4,'no suena') end)
    try('salir en coche',function() local V=require('viaje');local GS=StaticFindObject('/Script/Engine.Default__GameplayStatics');local c;for _,q in ipairs(FindAllOf('TravelVehicle_C') or {}) do if q:IsValid() and q:GetFullName():find('PersistentLevel',1,true) and q.TravelMenu:IsValid() then c=q end end;assert(c,'sin coche')
        local m=StaticFindObject('/Script/UMG.Default__WidgetBlueprintLibrary'):Create(H.GetWorld(),c.TravelMenu,H.GetPlayerController());assert(m:IsValid(),'sin menú de viaje');m.Vehicle=c;V._prepara(m);local s=V._s();local x;for _,y in pairs(s.vistos) do x=y end;assert(s.botones>=5 and x,'botones '..s.botones);V._devuelve();local g=x.b.OnClicked:GetBindings();assert(#g==1 and g[1].FunctionName:ToString()==x.fn,'no devuelve los botones');V.menu=nil end)
    try('años de las piezas',function() local g,Pl=require('OstaUI.datos').get(),require('placas');local R,P='/Game/Items/Receivers/','/Game/Items/Parts/';local function e(a,...) local t={};for i,x in ipairs({...}) do t[i]=(x:find('/') and '/Game/Items/' or P)..x..'.'..x:match('[^/]+$')..'_C';assert(g.fechas[t[i]],'sin fecha '..x) end;local m=g.epocas[R..a..'.'..a..'_C'];assert(m,'sin época '..a);return Pl.montaje(m,g.fechas,t) end
        local o=e('AK74','AK74Stock','AKWoodHandguard','AKPlumPistolGrip');assert(not o.estado and o.texto:find('^Mezcla: madera y ciruela'),tostring(o.texto));assert(e('AKM','AK74PolymerStock').estado=='Modificada','no ve la pieza ajena');assert(e('MP38','MP40Lower').estado=='Híbrida','no ve la híbrida');o=e('RPG7V','UXO/PG7RRocket');assert(not o.texto and o.aparte,'el cohete cambia la época') end)
    try('conjuntos de piezas',function() local g,Op=require('OstaUI.datos').get(),require('opciones');local R='/Game/Items/Receivers/AK74.AK74_C';local n=0;for _,l in pairs(g.conjuntos) do n=n+1;assert(#l>1) end;assert(n>100,'solo '..n);local a=H.GetWorld():SpawnActor(require('operations').class(R),{X=0,Y=0,Z=-3000},{Pitch=0,Yaw=0,Roll=0});assert(a:IsValid(),'sin AK-74')
        local ok,e=pcall(function() local h=require('OstaUI.analisis').slots(a);assert(#h>0,'sin huecos');for k,c in ipairs(g.conjuntos[R]) do local s=Op.conjunto(a,h,k);assert(s.title==c.n and (#s.rows>0 or s.status=='Es el que lleva'),'mal '..c.n) end;assert(Op.resumen(a),'sin resumen') end);a:K2_DestroyActor();assert(ok,e) end)
    try('qué pone en las etiquetas',function() local L,O=require('OstaUI.lecturas'),require('operations');local n=0;for k,v in pairs(L.todas) do n=n+1;local p='/Game/Items/'..k..'.'..k:match('[^/]+$')..'_C';O.class(p);assert(L.de(p)==v and #v>10,'sin texto: '..k) end;assert(n>=60,'solo '..n);assert(not L.de('/Game/Items/Junk/NoExiste.NoExiste_C'))
        local I=require('idioma');local a=O.class('/Game/Items/Furniture/AfghanLandPoster.AfghanLandPoster_C'):GetCDO();I.mira(a);a.ItemName='x';I.mira(a);assert(O.name(a)=='Cartel afgano de la tierra','no se traduce al mirarlo: '..O.name(a)) end)
    try('fiestas y mercados',function() local F,N,C,O=require('fiestas'),require('navidad'),require('correo'),require('operations');local v=N.forzar;N.forzar={12,31};local si=F.toca({12,29,1,1});N.forzar={3,1};local no=F.toca({12,29,1,1});N.forzar=v;assert(si and not no,'las fechas no cuadran')
        for _,l in pairs(C.fiestas) do for _,x in ipairs(l) do if x[7] or x.regalo then O.class(x.regalo) end;for _,r in ipairs(x.r or {}) do assert(C.sigue[r[2]],x[1]..' sin respuesta') end end end;local n=F.n;F._lanza();assert(F.n==n+1,'no salen los cohetes');local st=F.state;F.state={};N.forzar={6,21};assert(F.puede('hoguera') and not F.puede('bateria'),'la hoguera no sale en su fecha');for _,d in ipairs(F.TIPOS) do F.pon({t=d.t,x=2650,y=3450,z=100,yaw=0}) end;assert(#F.hechos().l==2 and F.zeta(F.hechos().l[1]).geos()[1],'no se ponen las piezas');N.forzar={3,3};assert(not F.puede('hoguera') and not F.puede('bateria'),'salen fuera de fecha');N.forzar=v;F.state=st
        for _,k in ipairs({'estonia','francia','afganistan'}) do local f=io.open(debug.getinfo(F.tick,'S').source:gsub('^@',''):gsub('[^/\\]+$','')..'../datos/sonido/'..k..'.wav','rb');assert(f,'falta el murmullo de '..k);f:close() end;require('modelo').get(require('mercado').VEF) end)
    try('Casper y Yaki',function() local M=require('mascotas');local n=0;for _,q in pairs(M._puesto()) do if q.listo and q.a:IsValid() and q.b:IsValid() then n=n+1 end end;M.state=MASCOTAS_ or {};assert(n==2,'en pie '..n) end)
    try('lámparas de casa',function()
        local L=require('lamparas')
        assert(map()=='Home' and L.n()==5+#(L.propias.Home or {}),'faltan lámparas de serie o propias')
    end)
    dig='Ardennes';go(dig) end,
 [81]=function()
    try('entrar en '..dig,function() assert(map()==dig,map()) end)
    try('contador del mapa',function() local c=Maps.state();assert(Maps.hud_spec() and c and c.items and #c.items>20,'no cuenta lo enterrado') end)
    try('objetos enterrados',function() assert(#(FindAllOf('BuriedItemSpawner_C') or {})>0,'no encuentro el generador') end)
    try('panel en el mapa',panels);require('tiempo').forzar={h=7.5,clima='claro'}
 end,
 [85]=function() try('tiempo del mapa',function() assert(require('tiempo').ahora=='amanecer','no cambia: '..tostring(require('tiempo').ahora)) end)
    try('hojas en el aire',function() local J=require('hojas');assert(J.n()>0 and J.n()==J.cuantas,'hay '..J.n()..' hojas de '..J.cuantas) end);require('tiempo').forzar={h=23,clima='claro'} end,
 [90]=function() try('luciérnagas de noche',function() assert(require('luciernagas').n()>0,'no salen') end);require('tiempo').forzar={h=23,clima='tormenta'} end,
 [97]=function()
    try('lluvia y tormenta',function() local T=require('tiempo');assert(T.lluvia==1 and T.rayos_ahora and T.cielo():IsValid(),'no llueve');assert(require('lluvia').n()==3000,'caen '..require('lluvia').n()..' hilos de 3000') end)
    try('sonido de ambiente',function()
        assert(StaticFindObject('/Script/Synthesis.ModularSynthComponent'):IsValid(),'ya no hay sintetizador');local s=require('sonido').suena()..' '..require('grabado')._s();assert(s:find('lluvia='),'no suena la lluvia: '..s)
        for _,p in ipairs({'Ambient/SlovakBirds.SlovakBirds','Ambient/NetherlandsBirds.NetherlandsBirds','Ambient/DistantDog.DistantDog','MasterSound.MasterSound'}) do assert(LoadAsset('/Game/Sound/'..p):IsValid(),'falta '..p) end end)
    try('estaciones y cielo',function()
        local E,C=require('estacion'),require('cielo');assert(E.cual(11)==1 or E.fijo,'calendario');for _,t in ipairs({'otono','invierno','primavera'}) do local f=io.open('ue4ss/Mods/OstaCheatMenu/datos/'..t..'.png','rb');assert(f,'falta la tabla de '..t);f:close() end
        local T=require('tiempo');T.cupula()['Sun brightness']=T.cupula()['Sun brightness'];require('aves').bandada({X=0,Y=0,Z=0});assert(require('aves').n()>=7,'no vuelan') end)
    E_=require('estacion');E_.fijo=18;require('tiempo').forzar={h=12,clima='nieve',fuerza=1,manto=1}
    try('oficio de excavador',function() local s=require('oficio').spec('x');assert(s.title:find('^Nivel %d+ · '),s.title) end)
    try('logros y especialidades',function() local L=require('logros');local s,q=L.spec('x'),L.especialidades('x');assert(#L.lista==56 and s.title:find('^%d+ de 56$') and #s.rows==5,s.title);assert(#q.rows==6,'faltan especialidades')
        for _,l in ipairs(L.lista) do assert(type(l[5]())=='number','no cuenta: '..l[1]) end end)
end,
 [103]=function()
    try('nieve que cae y que cuaja',function() local c,k=require('nieve').n();assert(c>0 and k>50,'copos '..c..', placas '..k) end)
    E_.fijo=nil;require('tiempo').forzar={h=23,clima='claro'};go('AfghanHotel') end,
 [117]=function()
    try('entrar en la casa afgana',function() assert(map()=='AfghanHotel',map()) end)
    try('buzón de Afganistán',function() assert(#require('buzon').cosas()==1,'no está el buzón') end)
    try('luz por horas en la casa afgana',function() local L=require('lamparas');assert(require('tiempo').ahora=='noche','no cambia: '..tostring(require('tiempo').ahora));assert(L.n()==5+#(L.propias.AfghanHotel or {}),'faltan lámparas') end)
    w('FIN') end,
}
local n,espera=0,0
OstaSalud=function()
    -- los mods avanzan por fotograma y el actualizador corre con prioridad baja: se les espera, con un tope
    if n==51 and espera<60 and not (pcall(placas) and pcall(espanol)) then espera=espera+1;return end
    -- la limpieza de memoria del motor, cada segundo y no cada minuto: lo que un mod deje sin sujetar cierra el juego aqui y no jugando
    if n>7 then StaticFindObject('/Script/Engine.Default__KismetSystemLibrary'):CollectGarbage() end
    n=n+1;if steps[n] then local ok,e=pcall(steps[n]);if not ok then w('FALLO paso '..n..': '..tostring(e)) end end end -- global: que Lua no la recoja
LoopInGameThreadWithDelay(1000,OstaSalud)
-- Mirar alrededor mientras no hay pruebas en marcha: un material borrado solo cierra el juego si lo que lo lleva se ve.
local antes,giro=nil,0
OstaMira=function()
    if not (n>21 and n<45 or n>107 and n<115) then if antes then H.GetPlayerController():SetControlRotation(antes);antes=nil end;return end
    local pc=H.GetPlayerController();if not pc:IsValid() then return end
    if not antes then local r=pc:GetControlRotation();antes={Pitch=r.Pitch,Yaw=r.Yaw,Roll=r.Roll} end
    giro=giro+1;pc:SetControlRotation({Pitch=-25+18*math.sin(giro*.14),Yaw=giro*3.4%360,Roll=0})
end
LoopInGameThreadWithDelay(100,OstaMira)
