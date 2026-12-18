local H=require('UEHelpers')
local base='__BASE__'
local function un(v)local ok,r=pcall(function()return v:get()end);if ok then return r end;return v end
local function valid(v)local ok,r=pcall(function()return v:IsValid()end);return ok and r end
local function txt(v)v=un(v);if type(v)=='string'then return v end;local ok,r=pcall(function()return v:ToString()end);if ok then return r end;ok,r=pcall(function()return v:GetFullName()end);return ok and r or tostring(v)end
local function arr(v)local a={};if type(v)=='table'then for _,x in ipairs(v)do a[#a+1]=un(x)end elseif v then v:ForEach(function(_,x)a[#a+1]=un(x)end)end;return a end
local function json(v)
 if type(v)=='string'then return '"'..v:gsub('\\','\\\\'):gsub('"','\\"'):gsub('\n','\\n'):gsub('\r','\\r'):gsub('\t','\\t')..'"'end
 if type(v)=='number'or type(v)=='boolean'then return tostring(v)end
 if type(v)~='table'then return 'null'end
 local a={};if #v>0 then for _,x in ipairs(v)do a[#a+1]=json(x)end;return '['..table.concat(a,',')..']'end
 for k,x in pairs(v)do a[#a+1]=json(tostring(k))..':'..json(x)end;return '{'..table.concat(a,',')..'}'
end
local ids=dofile(base..'catalogue.lua');local records={};local errors={};local ticks,index=0,0
local function inspect(id)
 local asset=id:match('[^/]+$');local path='/Game/Items/'..id..'.'..asset..'_C';local cls=StaticFindObject(path)
 if not valid(cls)then pcall(function()LoadAsset('/Game/Items/'..id)end);cls=StaticFindObject(path)end
 if not valid(cls)then errors[#errors+1]=id;return end
 local parent=StaticFindObject('/Game/Items/ItemParent.ItemParent_C');if not cls:IsChildOf(parent)or id:find('Parent')then return end
 local d=cls:GetCDO();local r={path=cls:GetFullName(),asset=id,name=txt(d.ItemName),is_part=d.IsPart,slot=txt(d.PartSlotNumber),types={},natural={},slots={},compatible={}}
 for _,x in ipairs(arr(d.ItemTypes))do r.types[#r.types+1]=txt(x)end
 d.NaturalParts:ForEach(function(k,w)local c=un(k);local p=c:GetCDO();r.natural[#r.natural+1]={path=c:GetFullName(),name=txt(p.ItemName),slot=txt(p.PartSlotNumber),weight=un(w)}end)
 if id:match('^Helmets/')or id:match('^Receivers/')then
  local actor=H.GetWorld():SpawnActor(cls,{X=0,Y=0,Z=-100000},{})
  if valid(actor)then
   for _,c in ipairs(arr(actor:K2_GetComponentsByClass(StaticFindObject('/Script/Engine.StaticMeshComponent'))))do
    local tags,part={},false;for _,t in ipairs(arr(c.ComponentTags))do local s=txt(t);tags[#tags+1]=s;if s=='Part'then part=true end end
    if part then r.slots[#r.slots+1]={name=c:GetFName():ToString(),tags=tags}end
   end
   -- Actual compatibility checks for alternate helmet interiors and M1 stocks.
   local candidates={}
   if id:match('^Helmets/')then for _,partid in ipairs(ids)do if partid:match('^Parts/')and(partid:lower():find('liner')or partid:lower():find('visor'))then candidates[#candidates+1]=partid end end
   elseif id=='Receivers/M1Carbine'then candidates={'Parts/M1CarbineStock','Parts/M1CarbineParatrooperStock'}end
   for _,partid in ipairs(candidates)do
    local a=partid:match('[^/]+$');local c=StaticFindObject('/Game/Items/'..partid..'.'..a..'_C')
    if valid(c)then
     actor.AttachedParts={};actor:SetPartsVisible();local out={};local ok=pcall(function()actor:AddPartToTarget(actor,c,false,false,out)end)
     if ok and out.AddedPart==true then r.compatible[#r.compatible+1]={path=c:GetFullName(),name=txt(c:GetCDO().ItemName),slot=txt(c:GetCDO().PartSlotNumber)}end
    end
   end
   actor:K2_DestroyActor()
  end
 end
 records[#records+1]=r
end
LoopAsync(250,function()
 ticks=ticks+1;if ticks<20 then return false end
 if ticks==20 then ExecuteInGameThread(function()H.GetGameplayStatics():OpenLevel(H.GetWorld(),FName('/Game/TestLevel'),true,'')end);return false end
 if ticks<44 then return false end
 ExecuteInGameThread(function()
  for _=1,8 do index=index+1;local id=ids[index];if not id then break end;local ok,e=pcall(inspect,id);if not ok then errors[#errors+1]={asset=id,error=tostring(e)}end end
  if index>=#ids or index%80==0 then local f=assert(io.open(base..'universe.json','w'));f:write(json({items=records,errors=errors,processed=math.min(index,#ids),total=#ids}));f:close()end
  if index>=#ids then print('[UNIVERSE] DONE '..#records..' errors='..#errors..'\n')end
 end)
 return index>=#ids
end)
