import { premiumStyles } from "@/theme/premium";
import React, { useEffect, useState } from 'react';
import { ActivityIndicator, Linking, ScrollView, Switch, Text, TextInput, TouchableOpacity, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useI18n } from '@/i18n';
import { useFormI18n } from '@/i18n/useFormI18n';
import { useTheme } from '@/context/ThemeContext';
import { ScreenHeader } from '@/components/ui/ScreenHeader';
import { confirmCropPlan } from '@/lib/aiService';
import { estimatePlanDurationWeeks } from '@/lib/cropPlanBuilder';
import { addDays, createCultivation, cultivationProgress, daysBetween, fieldToday, growthStage, reschedulePlanting, validDate, weatherAdvice, type CultivationActivity, type CultivationPlan } from '@/lib/cultivation';
import { fetchFieldForecast, persistCultivation } from '@/lib/cultivationService';
import { getExpoPushToken } from '@/lib/notifications/NotificationService';
import type { CropPlanDraft } from '@/lib/plan-types';
import type { ProfileData } from './profile-types';
type Props = {
    profile: ProfileData | null;
    plan: CropPlanDraft;
    onBack: () => void;
    initialActivityId?: string;
};
type Tab = 'overview' | 'today' | 'timeline' | 'fertilizer' | 'irrigation' | 'records';
export function SmartCultivationPlanScreen({ profile, plan, onBack, initialActivityId }: Props) {
    const { language } = useI18n();
    const { tx } = useFormI18n();
    const { theme } = useTheme();
    const c = theme.colors;
    const l = (en: string, si: string) => language === 'si' ? si : en;
    const [calendar, setCalendar] = useState<CultivationPlan | undefined>(plan.cultivation);
    const [id, setId] = useState(plan.id);
    const [saved, setSaved] = useState(!!plan.saved);
    const [tab, setTab] = useState<Tab>(initialActivityId ? 'timeline' : 'overview');
    const [selected, setSelected] = useState(initialActivityId);
    const [date, setDate] = useState(plan.cultivation?.plantingDate ?? addDays(fieldToday(), 7));
    const [duration, setDuration] = useState(String(plan.cultivation?.durationDays ?? estimatePlanDurationWeeks({ cropName: plan.cropName } as Parameters<typeof estimatePlanDurationWeeks>[0]) * 7));
    const [plot, setPlot] = useState(plan.cultivation?.plotName ?? '');
    const [soil, setSoil] = useState(plan.cultivation?.soilType ?? '');
    const [variety, setVariety] = useState(plan.cultivation?.variety ?? '');
    const [busy, setBusy] = useState(false);
    const [message, setMessage] = useState('');
    const [note, setNote] = useState('');
    const [quantity, setQuantity] = useState('');
    const [harvestDate, setHarvestDate] = useState(fieldToday());
    const [harvestKg, setHarvestKg] = useState('');
    const [price, setPrice] = useState('');
    const [area,setArea]=useState(String(plan.cultivatedAreaHa));
    const [location,setLocation]=useState(plan.location);
    const [irrigation,setIrrigation]=useState(plan.hasIrrigation);
    const today = fieldToday();
    useEffect(() => { let live = true; fetchFieldForecast(location).then(v => { if (live)
        setCalendar(p => p ? { ...p, weather: v.forecast, latitude: v.latitude, longitude: v.longitude } : p); }).catch(() => { }); return () => { live = false; }; }, [location, plan.id]);
    const save = async (next: CultivationPlan) => {
        if (!profile?.id)
            throw new Error('Sign in required');
        let planId = id;
        if (!saved) {
            const r = await confirmCropPlan({ farmerId: profile.id, cropId: plan.cropName, season: plan.season, year: plan.year, cultivatedArea: Number(area), location: location.trim(), district: location.trim(), hasIrrigation: irrigation });
            if (!r.firestoreSaved || !r.cropPlanId)
                throw new Error('Save failed');
            planId = r.cropPlanId;
            setId(planId);
            setSaved(true);
        }
        next = { ...next, activities: [...next.activities].sort((a, b) => a.dueDate.localeCompare(b.dueDate)) };
        await persistCultivation(planId, profile.id, { ...next, language });
        setCalendar({ ...next, language });
        setMessage(l('Plan saved.', 'සැලැස්ම සුරැකිණි.'));
    };
    const run = async (action: () => Promise<void>) => { setBusy(true); setMessage(''); try {
        await action();
    }
    catch {
        setMessage(l('Could not save. Check your connection and retry.', 'සුරැකිය නොහැක. සම්බන්ධතාව පරීක්ෂා කර නැවත උත්සාහ කරන්න.'));
    }
    finally {
        setBusy(false);
    } };
    const field = (label: string, value: string, change: (v: string) => void, numeric = false) => <View style={{ marginTop: 12 }}><Text style={{ color: c.textSecondary, marginBottom: 6 }}>{label}</Text><TextInput accessibilityLabel={label} value={value} onChangeText={change} editable={!busy} keyboardType={numeric ? 'decimal-pad' : 'default'} style={[s.input, { color: c.text, borderColor: c.border, backgroundColor: c.background }]}/></View>;
    const button = (title: string, action: () => void, secondary = false) => <TouchableOpacity disabled={busy} onPress={action} style={[s.button, { backgroundColor: secondary ? c.background : c.primary, opacity: busy ? .5 : 1 }]}><Text style={{ color: secondary ? c.text : c.primaryContrast, fontWeight: '700' }}>{title}</Text></TouchableOpacity>;
    const text = (value: string) => <Text style={[s.body, { color: c.text }]}>{value}</Text>;
    const update = (a: CultivationActivity, status: 'completed' | 'skipped') => void run(async () => {
        if (!calendar)
            return;
        if (quantity && (!Number.isFinite(Number(quantity)) || Number(quantity) < 0)) {
            setMessage(l('Enter a valid quantity.', 'වලංගු ප්‍රමාණයක් ඇතුළත් කරන්න.'));
            return;
        }
        if (status === 'completed' && a.dueDate > today) {
            setMessage(l('This activity is scheduled for a future date.', 'මෙම කටයුත්ත ඉදිරි දිනයකට නියමිතය.'));
            return;
        }
        let next = { ...calendar, activities: calendar.activities.map(v => v.id === a.id ? { ...v, status, completedAt: new Date().toISOString(), note, quantityKg: quantity ? Number(quantity) : undefined } : v) };
        if (a.kind === 'planting' && status === 'completed' && calendar.plantingDate !== today) {
            next = reschedulePlanting(next, today);
            setDate(today);
        }
        await save(next);
        setSelected(undefined);
        setNote('');
        setQuantity('');
    });
    const tabs: [
        Tab,
        string,
        string
    ][] = [['overview', 'Overview', 'දළ විස්තර'], ['today', 'Today', 'අද'], ['timeline', 'Timeline', 'කාලසටහන'], ['fertilizer', 'Fertilizer', 'පොහොර'], ['irrigation', 'Irrigation', 'වාරි ජලය'], ['records', 'Records', 'සටහන්']];
    const activities = calendar?.activities.filter(a => tab === 'today' ? a.status === 'pending' && a.dueDate <= today : tab === 'fertilizer' ? a.kind === 'fertilizer' : tab === 'irrigation' ? a.kind === 'irrigation' : true) ?? [];
    const next = calendar?.activities.find(a => a.status === 'pending');
    return <SafeAreaView edges={['top']} style={{ flex: 1, backgroundColor: c.background }}><ScreenHeader title={l('Smart cultivation plan', 'බුද්ධිමත් වගා සැලැස්ම')} subtitle={`${tx(plan.cropName)} · ${tx(plan.location)} · ${plan.cultivatedAreaHa} ${l('ha', 'හෙක්ටයාර්')}`} icon="sprout" onBack={onBack}/>
    {calendar ? <ScrollView horizontal style={{ flexGrow: 0, flexShrink:0, height:64 }} contentContainerStyle={{ padding: 12, gap: 8, alignItems:'center' }} showsHorizontalScrollIndicator={false}>{tabs.map(([key, en, si]) => <TouchableOpacity key={key} onPress={() => setTab(key)} style={[s.pill, { backgroundColor: tab === key ? c.primary : c.surface }]}><Text style={{ color: tab === key ? c.primaryContrast : c.text }}>{l(en, si)}</Text></TouchableOpacity>)}</ScrollView> : null}
    <ScrollView contentContainerStyle={s.content} keyboardShouldPersistTaps="handled">{busy ? <ActivityIndicator color={c.primary}/> : null}{message ? text(message) : null}
      {(!calendar || tab === 'overview') ? <><View style={[s.card, { backgroundColor: theme.isDark ? c.primaryDark : c.primary }]}><Text style={s.hero}>{tx(plan.cropName)}</Text><Text style={s.white}>{calendar ? growthStage(calendar)[language] : l('Create your planting-to-harvest calendar', 'සිටුවීමේ සිට අස්වැන්න දක්වා කාලසටහන සකස් කරන්න')}</Text>{calendar ? <><Text style={s.white}>{l('Expected harvest', 'අපේක්ෂිත අස්වැන්න')}: {calendar.harvestDate}</Text><Text style={s.white}>{cultivationProgress(calendar)}% · {Math.max(0, daysBetween(today, calendar.harvestDate))} {l('days remaining', 'දින ඉතිරි')}</Text><View style={s.track}><View style={{ height: 6, backgroundColor: '#fff', width: `${cultivationProgress(calendar)}%` }}/></View></> : null}</View>
      {next && !calendar?.harvest ? <View style={[s.card, { backgroundColor: c.surface }]}><Text style={[s.title, { color: c.text }]}>{l('Next activity', 'ඊළඟ කටයුත්ත')}</Text>{text(`${next.title[language]} · ${next.dueDate} · ${next.time}`)}{button(l('Open activity', 'කටයුත්ත විවෘත කරන්න'), () => { setTab('timeline'); setSelected(next.id); })}</View> : null}
      <View style={[s.card, { backgroundColor: c.surface }]}><Text style={[s.title, { color: c.text }]}>{l('Plan setup', 'සැලැස්ම සකස් කිරීම')}</Text>
      {!saved?<>{field(l('Cultivated area (ha)','වගා වපසරිය (හෙක්ටයාර්)'),area,setArea,true)}{field(l('District / location','දිස්ත්‍රික්කය / ස්ථානය'),location,setLocation)}<View style={[s.row,{marginTop:12}]}><Text style={{flex:1,color:c.text}}>{l('Irrigation available','වාරි පහසුකම් ඇත')}</Text><Switch value={irrigation} onValueChange={setIrrigation} disabled={busy} accessibilityLabel={l('Irrigation available','වාරි පහසුකම් ඇත')}/></View></>:null}
      {field(l('Field planting date (YYYY-MM-DD)', 'ක්ෂේත්‍ර සිටුවීමේ දිනය (YYYY-MM-DD)'), date, setDate)}{!calendar ? field(l('Estimated days to harvest', 'අස්වැන්නට ඇස්තමේන්තු දින'), duration, setDuration, true) : null}{field(l('Plot name', 'ඉඩමේ නම'), plot, setPlot)}{field(l('Soil type', 'පස් වර්ගය'), soil, setSoil)}{field(l('Seed variety', 'බීජ ප්‍රභේදය'), variety, setVariety)}
      {text(l('Use the field planting or transplanting date. Harvest timing depends on variety. Changing this date shifts unfinished activities; completed records remain.', 'ක්ෂේත්‍ර සිටුවීමේ හෝ පැළ මාරු කිරීමේ දිනය භාවිත කරන්න. අස්වැන්න කාලය ප්‍රභේදය අනුව වෙනස් වේ. දිනය වෙනස් කළ විට අවසන් නොකළ කටයුතු මාරු වේ. අවසන් සටහන් පවතී.'))}
      {!calendar?.harvest ? button(l(calendar ? 'Save changes' : 'Create crop plan', calendar ? 'වෙනස්කම් සුරකින්න' : 'වගා සැලැස්ම සාදන්න'), () => void run(async () => { if (!validDate(date) || !Number.isInteger(Number(duration)) || Number(duration) < 30 || Number(duration) > 730 || !location.trim() || !Number.isFinite(Number(area)) || Number(area)<=0) {
            setMessage(l('Enter a valid date and duration of 30–730 days.', 'වලංගු දිනයක් හා දින 30–730 අතර කාලයක් ඇතුළත් කරන්න.'));
            return;
        } let n = calendar ? reschedulePlanting(calendar, date) : createCultivation(plan.cropName, date, Number(duration), language); n = { ...n, plotName: plot, soilType: soil, variety }; try {
            const w = await fetchFieldForecast(location);
            n = { ...n, weather: w.forecast, latitude: w.latitude, longitude: w.longitude };
        }
        catch { } n.expoPushToken = await getExpoPushToken().catch(() => null) ?? undefined; await save(n); })) : null}</View>
      {calendar ? <View style={[s.card, { backgroundColor: c.surface }]}><View style={s.row}><Text style={{ color: c.text, flex: 1 }}>{l('Activity reminders', 'කටයුතු මතක් කිරීම්')}</Text><Switch accessibilityLabel={l('Activity reminders', 'කටයුතු මතක් කිරීම්')} disabled={busy} value={calendar.remindersEnabled} onValueChange={v => void run(() => save({ ...calendar, remindersEnabled: v }))}/></View>{text(l('Allow device notifications. Forecasts are checked by the running backend. Offline reminders ask you to verify weather before starting.', 'දුරකථන දැනුම්දීම් සක්‍රීය කරන්න. ක්‍රියාත්මක පසුඅන්තය කාලගුණය පරීක්ෂා කරයි. නොබැඳි මතක් කිරීම්වලදී ආරම්භයට පෙර කාලගුණය තහවුරු කරන්න.'))}</View> : null}</> : null}
      {calendar && ['today', 'timeline', 'fertilizer', 'irrigation'].includes(tab) ? <>
        {tab === 'fertilizer' ? <View style={[s.card, { backgroundColor: c.surface }]}>{text(l(calendar.sourceUrl ? 'DOA timing guidance. Confirm fertilizer type and quantity for your soil, district and variety.' : 'Estimated review dates. Obtain the crop-specific fertilizer programme from your agricultural officer.', calendar.sourceUrl ? 'කෘෂිකර්ම දෙපාර්තමේන්තු කාල උපදෙස්. පස, දිස්ත්‍රික්කය හා ප්‍රභේදයට සුදුසු පොහොර වර්ගය හා ප්‍රමාණය තහවුරු කරන්න.' : 'ඇස්තමේන්තු සමාලෝචන දින. කෘෂිකර්ම නිලධාරියාගෙන් බෝගයට සුදුසු පොහොර වැඩසටහන ලබාගන්න.'))}{calendar.sourceUrl ? button(l('View DOA guidance', 'දෙපාර්තමේන්තු උපදෙස් බලන්න'), () => void Linking.openURL(calendar.sourceUrl!), true) : null}</View> : null}
        {tab === 'irrigation' ? <View style={[s.card, { backgroundColor: c.surface }]}>{text(l('Water only when soil moisture and crop needs justify it. Forecast coverage is seven days.', 'පාංශු තෙතමනය හා බෝග අවශ්‍යතාව අනුව පමණක් ජලය දෙන්න. අනාවැකිය දින හතකටය.'))}{button(l('Refresh weather', 'කාලගුණය යාවත්කාලීන කරන්න'), () => void run(async () => { const w = await fetchFieldForecast(plan.location); await save({ ...calendar, weather: w.forecast, latitude: w.latitude, longitude: w.longitude }); }), true)}</View> : null}
        {!activities.length ? text(l('No activities due.', 'නියමිත කටයුතු නොමැත.')) : null}
        {activities.map(a => <View key={a.id} style={[s.card, { backgroundColor: c.surface, borderWidth: 1, borderColor: selected === a.id ? c.primary : c.border }]}><TouchableOpacity onPress={() => { setSelected(selected === a.id ? undefined : a.id); setNote(a.note ?? ''); setQuantity(a.quantityKg == null ? '' : String(a.quantityKg)); }}><Text style={[s.title, { color: c.text }]}>{a.title[language]}</Text>{text(`${a.dueDate} · ${a.time} · ${a.status === 'completed' ? l('Completed', 'අවසන්') : a.status === 'skipped' ? l('Skipped', 'මඟ හැර ඇත') : a.dueDate < today ? l('Overdue', 'ප්‍රමාදයි') : l('Scheduled', 'නියමිතයි')}`)}</TouchableOpacity>
        {selected === a.id ? <>{text(a.instructions[language])}{['fertilizer', 'irrigation'].includes(a.kind) ? text(weatherAdvice(a, calendar.weather)[language]) : null}{a.status === 'pending' && !calendar.harvest ? <>{field(l('Notes / problem observed', 'සටහන් / නිරීක්ෂිත ගැටලුව'), note, setNote)}{a.kind === 'fertilizer' ? field(l('Applied quantity (kg, optional)', 'යෙදූ ප්‍රමාණය (කි.ග්‍රෑ., විකල්ප)'), quantity, setQuantity, true) : null}{button(l('Mark completed', 'අවසන් ලෙස සලකුණු කරන්න'), () => update(a, 'completed'))}{button(l('Postpone one day', 'දිනකින් කල් දමන්න'), () => void run(() => save({ ...calendar, activities: calendar.activities.map(v => v.id === a.id ? { ...v, dueDate: addDays(v.dueDate < today ? today : v.dueDate, 1), postponed: true } : v) })), true)}{button(l('Skip / not needed', 'මඟ හරින්න / අවශ්‍ය නැත'), () => update(a, 'skipped'), true)}{button(l('Save note / report problem', 'සටහන / ගැටලුව සුරකින්න'), () => void run(() => save({ ...calendar, activities: calendar.activities.map(v => v.id === a.id ? { ...v, note } : v) })), true)}</> : text(`${a.note ?? ''} ${a.quantityKg != null ? `${a.quantityKg} kg` : ''}`)}</> : null}</View>)}
      </> : null}
      {calendar && tab === 'records' ? <View style={[s.card, { backgroundColor: c.surface }]}><Text style={[s.title, { color: c.text }]}>{l('Harvest records', 'අස්වැන්න සටහන්')}</Text>{calendar.harvest ? text(`${calendar.harvest.date} · ${calendar.harvest.quantityKg} kg · Rs ${calendar.harvest.pricePerKg}/kg\n${calendar.harvest.note}`) : <>{field(l('Actual harvest date (YYYY-MM-DD)', 'සැබෑ අස්වැන්න දිනය (YYYY-MM-DD)'), harvestDate, setHarvestDate)}{field(l('Harvest quantity (kg)', 'අස්වැන්න ප්‍රමාණය (කි.ග්‍රෑ.)'), harvestKg, setHarvestKg, true)}{field(l('Selling price per kg (Rs)', 'කිලෝග්‍රෑමයක විකිණුම් මිල (රු.)'), price, setPrice, true)}{field(l('Harvest notes', 'අස්වැන්න සටහන්'), note, setNote)}{button(l('Record harvest and finish plan', 'අස්වැන්න සටහන් කර සැලැස්ම අවසන් කරන්න'), () => void run(async () => { if (!validDate(harvestDate) || harvestDate > today || harvestDate < calendar.plantingDate || !harvestKg || !price || !Number.isFinite(Number(harvestKg)) || Number(harvestKg) < 0 || !Number.isFinite(Number(price)) || Number(price) < 0) {
        setMessage(l('Enter a valid harvest date, quantity and price.', 'වලංගු අස්වැන්න දිනයක්, ප්‍රමාණයක් හා මිලක් ඇතුළත් කරන්න.'));
        return;
    } await save({ ...calendar, remindersEnabled: false, harvest: { date: harvestDate, quantityKg: Number(harvestKg), pricePerKg: Number(price), note } }); }))}</>}{calendar.activities.filter(a => a.status !== 'pending' || a.note).map(a => <View key={a.id} style={{ marginTop: 12 }}>{text(`${a.title[language]} · ${a.completedAt?.slice(0, 10) ?? a.dueDate}\n${a.note ?? ''} ${a.quantityKg != null ? `${a.quantityKg} kg` : ''}`)}</View>)}</View> : null}
    </ScrollView></SafeAreaView>;
}
const s = premiumStyles({ content: { padding: 16, paddingBottom: 40, gap: 14 }, pill: { paddingHorizontal: 16, paddingVertical: 10, borderRadius: 24 }, card: { borderRadius: 20, padding: 18 }, hero: { fontSize: 27, fontWeight: '800', color: '#fff' }, white: { color: '#fff', marginTop: 10 }, title: { fontSize: 17, fontWeight: '800' }, body: { fontSize: 14, lineHeight: 22, marginTop: 10 }, input: { borderWidth: 1, borderRadius: 12, padding: 12, fontSize: 15 }, button: { padding: 14, borderRadius: 12, alignItems: 'center', marginTop: 12 }, row: { flexDirection: 'row', alignItems: 'center' }, track: { height: 6, backgroundColor: '#ffffff44', marginTop: 16, borderRadius: 5, overflow: 'hidden' } });
