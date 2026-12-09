const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const ts = require('typescript');
const root = path.resolve(__dirname, '../apps/frontend');
let states = [], refs = [], cursor = 0, refCursor = 0, calls = 0, fail = false;
const react = {
  createElement: (type, props, ...children) => ({ type, props: { ...props, children } }),
  useState: initial => { const i = cursor++; if (!(i in states)) states[i] = initial; return [states[i], value => { states[i] = typeof value === 'function' ? value(states[i]) : value; }]; },
  useRef: initial => { const i = refCursor++; return refs[i] ??= { current: initial }; },
  useCallback: fn => fn, useEffect: () => {},
};
const native = Object.fromEntries(['View','Text','Modal','ScrollView','TouchableOpacity','ActivityIndicator','RefreshControl'].map(x => [x,x]));
const colors = new Proxy({}, { get: () => '#17452e' });
function load(file, require) {
  const result = {};
  const code = ts.transpileModule(fs.readFileSync(path.join(root, file), 'utf8'), { compilerOptions: { module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.React, esModuleInterop: true } }).outputText;
  vm.runInNewContext(code, { exports: result, require, Date, console });
  return result;
}
const screen = load('components/screens/GrowingPlansScreen.tsx', name => {
  if (name === 'react') return react;
  if (name === 'react-native') return native;
  if (name.includes('premium')) return { premiumStyles: s => s };
  if (name.includes('vector-icons')) return { MaterialCommunityIcons: 'Icon' };
  if (name.includes('safe-area-context')) return { SafeAreaView: 'View' };
  if (name.includes('ScreenHeader')) return { ScreenHeader: 'Header' };
  if (name.includes('ThemeContext')) return { useTheme: () => ({ theme: { colors, shadows: {} } }) };
  if (name === '@/i18n') return { useI18n: () => ({ language: 'en' }) };
  if (name.includes('useFormI18n')) return { useFormI18n: () => ({ tx: x => x }) };
  if (name.includes('cultivationService')) return { cancelGrowingPlan: async () => { calls++; if (fail) throw Error('offline'); return true; } };
  if (name.includes('cultivation')) return { cultivationProgress: () => 20, growthStage: () => ({ en: 'Growing' }) };
  if (name.includes('spring-api')) return {};
  throw Error(name);
});
const base = { id: 'plan-1', farmerId: 'farmer-1', cropName: 'Tomato', status: 'active', season: 'Maha', year: 2026, cultivatedArea: 2, location: 'Kandy', cultivation: { remindersEnabled: true, activities: [{ id: 'done', status: 'completed' }] } };
function reset() { states = [[base, { ...base, id: 'setup', cultivation: undefined }, { ...base, id: 'harvested', status: 'completed' }, { ...base, id: 'old', status: 'cancelled' }], false]; refs = []; fail = false; }
function render() { cursor = 0; refCursor = 0; return screen.GrowingPlansScreen({ profile: { id: 'farmer-1' }, onBack() {}, onOpenPlan() {} }); }
function walk(n, all = []) { if (Array.isArray(n)) n.forEach(x => walk(x,all)); else if (n && typeof n === 'object') { if (n.type === 'Modal' && !n.props.visible) return all; all.push(n); walk(n.props?.children,all); } return all; }
function text(n) { return typeof n === 'string' || typeof n === 'number' ? String(n) : Array.isArray(n) ? n.map(text).join('') : n && typeof n === 'object' ? text(n.props.children) : ''; }
function press(label) { const b = walk(render()).find(x => x.type === 'TouchableOpacity' && text(x) === label); assert.ok(b, `Missing button ${label}`); return b.props.onPress(); }
const settle = () => new Promise(resolve => setImmediate(resolve));
(async () => {
  reset();
  assert.equal(walk(render()).filter(x => x.type === 'TouchableOpacity' && text(x) === 'Cancel plan').length, 1, 'Setup and closed plans are outside the growing tab');
  press('Cancel plan'); press('Keep growing'); assert.equal(calls, 0, 'Dismiss must not cancel');
  press('Cancel plan'); press('Yes, cancel plan'); await settle();
  assert.equal(calls, 1); assert.equal(states[0][0].status, 'cancelled'); assert.equal(states[0][0].cultivation.remindersEnabled, false);
  assert.equal(states[0][0].cultivation.activities[0].status, 'completed', 'Activity history is preserved');
  press('Cancelled · 2'); assert.ok(text(render()).includes('Activity history is kept'));
  assert.equal(walk(render()).filter(x => x.type === 'TouchableOpacity' && text(x) === 'Cancel plan').length, 0);
  reset(); fail = true; press('Cancel plan'); press('Yes, cancel plan'); await settle();
  assert.equal(states[0][0].status, 'active'); assert.ok(text(render()).includes('Could not cancel'));

  const storage = new Map([['cultivation-reminders:farmer-1:plan-1', '["notification-1"]']]);
  const removed = []; let apiFailed = false;
  const service = load('lib/cultivationService.ts', name => {
    if (name.includes('async-storage')) return { getItem: async k => storage.get(k), setItem: async (k,v) => storage.set(k,v), removeItem: async k => storage.delete(k) };
    if (name === 'expo-notifications') return { cancelScheduledNotificationAsync: async id => removed.push(id) };
    if (name === 'react-native') return { Platform: { OS: 'ios' } };
    if (name === './spring-api') return { cancelCropPlan: async () => { if (apiFailed) throw Error('offline'); }, getCropPlansForFarmer: async () => [{ ...base, status: 'cancelled' }] };
    return {};
  });
  apiFailed = true;
  await assert.rejects(service.cancelGrowingPlan(base, 'farmer-1'));
  assert.equal(removed.length, 0, 'Do not remove reminders when server cancellation fails');
  apiFailed = false;
  assert.equal(await service.cancelGrowingPlan(base, 'farmer-1'), true);
  assert.deepEqual(removed, ['notification-1']);
  assert.equal(JSON.parse(storage.get('cultivation:farmer-1:plan-1')).remindersEnabled, false);
  await service.restorePlanReminders('farmer-1');
  console.log('Growing plans: confirmation, dismissal, cancellation, history, failure and reminder cleanup passed.');
})().catch(e => { console.error(e); process.exitCode = 1; });
