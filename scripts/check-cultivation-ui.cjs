const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const ts=require('typescript');
const vm=require('node:vm');
let language='en',states=[],cursor=0,confirmCalls=0,saves=[];
const premium={};
const root=path.resolve(__dirname,'../apps/frontend');
const domain={};vm.runInNewContext(ts.transpileModule(fs.readFileSync(path.join(root,'lib/cultivation.ts'),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText,{exports:domain,Date,Intl,Number,Error,Math});
const react={createElement:(type,props,...children)=>({type,props:{...props,children}}),Fragment:'View',useEffect:()=>{},useState:initial=>{const i=cursor++;if(!(i in states))states[i]=typeof initial==='function'?initial():initial;return [states[i],v=>{states[i]=typeof v==='function'?v(states[i]):v;}];}};
const colors={text:'#111',textSecondary:'#555',primary:'#16793d',background:'#f5f8f5',surface:'#fff',border:'#ddd'};
function req(spec){
  if(spec==='react')return react;
  if(spec==='react-native')return {...Object.fromEntries(['ActivityIndicator','ScrollView','Switch','Text','TextInput','TouchableOpacity','View'].map(x=>[x,x])),Platform:{OS:'web'},StyleSheet:{create:x=>x},Linking:{openURL:()=>{}}};
  if(spec==='@/theme/premium')return premium;
  if(spec==='react-native-safe-area-context')return {SafeAreaView:'View'};
  if(spec==='@/i18n')return {useI18n:()=>({language})};
  if(spec.includes('useFormI18n'))return {useFormI18n:()=>({tx:s=>language==='si'?({Tomato:'තක්කාලි',Kandy:'මහනුවර'}[s]??s):s})};
  if(spec.includes('ThemeContext'))return {useTheme:()=>({theme:{colors}})};
  if(spec.includes('ScreenHeader'))return {ScreenHeader:p=>react.createElement('View',{},react.createElement('Text',{},p.title),react.createElement('Text',{},p.subtitle))};
  if(spec==='@/lib/cultivation')return domain;
  if(spec.includes('cropPlanBuilder'))return {estimatePlanDurationWeeks:()=>14};
  if(spec.includes('aiService'))return {confirmCropPlan:async()=>{confirmCalls++;return {firestoreSaved:true,cropPlanId:'CP-TEST'};}};
  if(spec.includes('cultivationService'))return {persistCultivation:async(...args)=>saves.push(args),fetchFieldForecast:async()=>{throw new Error('offline');}};
  if(spec.includes('NotificationService'))return {getExpoPushToken:async()=>null};
  throw new Error('Unexpected dependency '+spec);
}
const screenExports={};
vm.runInNewContext(ts.transpileModule(fs.readFileSync(path.join(root,'theme/premium.ts'),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText,{exports:premium,require:req,Math,Object,Number});
vm.runInNewContext(ts.transpileModule(fs.readFileSync(path.join(root,'components/screens/SmartCultivationPlanScreen.tsx'),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.React,esModuleInterop:true,target:ts.ScriptTarget.ES2020}}).outputText,{exports:screenExports,require:req,Date,Number,Error,String,Math});
const profile={id:'farmer-1',role:'farmer'};
const base={id:'draft',cropName:'Tomato',season:'Maha',year:2026,location:'Kandy',cultivatedAreaHa:1,hasIrrigation:true};
function tree(plan=base){cursor=0;return screenExports.SmartCultivationPlanScreen({profile,plan,onBack:()=>{}});}
function walk(node,all=[]){if(node==null||typeof node==='boolean')return all;if(Array.isArray(node)){node.forEach(n=>walk(n,all));return all;}if(typeof node!=='object')return all;if(typeof node.type==='function')return walk(node.type(node.props),all);all.push(node);walk(node.props.children,all);return all;}
function label(node){return (node.props.children??[]).flat(Infinity).filter(x=>typeof x==='string').join('');}
function press(root,title){const nodes=walk(root);const button=nodes.find(n=>n.type==='TouchableOpacity'&&walk(n).some(child=>child.type==='Text'&&label(child)===title));assert.ok(button,'Missing button '+title);return button.props.onPress();}
async function settled(){await new Promise(resolve=>setImmediate(resolve));}
(async()=>{
  // Create a plan, then save again: the recommendation must be confirmed once.
  states=[];let ui=tree();await press(ui,'Create crop plan');await settled();assert.equal(confirmCalls,1);assert.equal(saves[0][0],'CP-TEST');assert.ok(states[0].activities.length>30);
  ui=tree();await press(ui,'Save changes');await settled();assert.equal(confirmCalls,1);
  const active=domain.createCultivation('Tomato',domain.addDays(domain.fieldToday(),-25),98,'en');
  const fertilizer=active.activities.find(a=>a.kind==='fertilizer'&&a.day===21);
  const saved={...base,id:'CP-TEST',saved:true,cultivation:active};
  states=[];states[3]='fertilizer';states[4]=fertilizer.id;states[12]='Applied approved fertilizer';states[13]='12';
  ui=tree(saved);await press(ui,'Mark completed');await settled();const completed=saves.at(-1)[2].activities.find(a=>a.id===fertilizer.id);assert.equal(completed.status,'completed');assert.equal(completed.quantityKg,12);assert.equal(completed.note,'Applied approved fertilizer');
  states=[];states[3]='timeline';states[4]=fertilizer.id;ui=tree(saved);await press(ui,'Postpone one day');await settled();assert.equal(saves.at(-1)[2].activities.find(a=>a.id===fertilizer.id).dueDate,domain.addDays(domain.fieldToday(),1));
  states=[];states[3]='records';states[15]='1500';states[16]='120';ui=tree(saved);await press(ui,'Record harvest and finish plan');await settled();assert.equal(saves.at(-1)[2].harvest.quantityKg,1500);assert.equal(saves.at(-1)[2].remindersEnabled,false);
  for(const lang of ['en','si']){language=lang;for(const tab of ['overview','today','timeline','fertilizer','irrigation','records']){states=[];states[3]=tab;const nodes=walk(tree(saved));assert.ok(nodes.some(n=>n.type==='Text'&&label(n).includes(lang==='si'?'බුද්ධිමත්':'Smart cultivation')));assert.ok(nodes.length>10);}}
  console.log('Passed plan creation without duplicate confirmation, fertilizer completion records, postponement, harvest closure and all six tabs in English and Sinhala.');
})().catch(e=>{console.error(e);process.exitCode=1;});
