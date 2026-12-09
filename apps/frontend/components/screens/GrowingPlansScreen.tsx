import { premiumStyles } from "@/theme/premium";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  ActivityIndicator,
  Modal,
  RefreshControl,
  ScrollView,
  Text,
  View,
  TouchableOpacity,
} from "react-native";

import { useTheme } from "@/context/ThemeContext";
import {
  getCropPlansForFarmer,
  type SavedCropPlan,
} from "@/lib/spring-api";
import type { ProfileData } from "./profile-types";
import { ScreenHeader } from "@/components/ui/ScreenHeader";
import { SafeAreaView } from "react-native-safe-area-context";
import { useI18n } from '@/i18n';
import { useFormI18n } from '@/i18n/useFormI18n';
import { cultivationProgress, growthStage } from '@/lib/cultivation';
import { cancelGrowingPlan } from '@/lib/cultivationService';

type PlanFilter = 'active' | 'completed' | 'setup' | 'cancelled';
function planGroup(plan: SavedCropPlan): PlanFilter {
  if (plan.status === 'cancelled') return 'cancelled';
  if (plan.status === 'completed' || plan.cultivation?.harvest) return 'completed';
  return plan.cultivation ? 'active' : 'setup';
}

type Props = {
  profile: ProfileData | null;
  onBack: () => void;
  onOpenPlan: (plan: SavedCropPlan) => void;
};

export function GrowingPlansScreen({ profile, onBack, onOpenPlan }: Props) {
  const {language}=useI18n();const {tx}=useFormI18n();const l=(en:string,si:string)=>language==='si'?si:en;
  const { theme } = useTheme();
  const colors = theme.colors;
  const [plans, setPlans] = useState<SavedCropPlan[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filter,setFilter]=useState<PlanFilter>('active');
  const [pendingCancel, setPendingCancel] = useState<SavedCropPlan | null>(null);
  const [cancelling, setCancelling] = useState(false);
  const [notice, setNotice] = useState('');
  const cancelLock = useRef(false);
  const loadVersion = useRef(0);
  const filterLabel = (value: PlanFilter) => value === 'active' ? l('Growing','වගා කරමින්') : value === 'completed' ? l('Completed','අවසන්') : value === 'cancelled' ? l('Cancelled','අවලංගු කළ') : l('Needs setup','සකස් කළ යුතුය');

  const loadPlans = useCallback(async () => {
    const version = ++loadVersion.current;
    if (!profile?.id) {
      setError(language==='si'?'ගොවි පැතිකඩ නොමැත. නැවත පිවිසෙන්න.':'Farmer profile not found. Please sign in again.');
      setLoading(false);
      return;
    }
    setError("");
    try {
      const next = await getCropPlansForFarmer(profile.id);
      if (version === loadVersion.current) setPlans(next);
    } catch (reason) {
      setError(language==='si'?'වගා සැලසුම් පූරණය කළ නොහැක. නැවත උත්සාහ කරන්න.':'Could not load growing plans. Please retry.');
    } finally {
      setLoading(false);
    }
  }, [profile?.id,language]);

  useEffect(() => {
    void loadPlans();
  }, [loadPlans]);

  const confirmCancel = async () => {
    if (!pendingCancel || !profile?.id || cancelLock.current) return;
    cancelLock.current = true;
    setCancelling(true); setError(''); setNotice('');
    const plan = pendingCancel;
    try {
      const localCleared = await cancelGrowingPlan(plan, profile.id);
      loadVersion.current++;
      setPlans(current => current.map(p => p.id === plan.id ? {
        ...p, status: 'cancelled', cancelledAt: new Date().toISOString(),
        cultivation: p.cultivation ? { ...p.cultivation, remindersEnabled: false } : undefined,
      } : p));
      setNotice(localCleared ? l('Plan cancelled. You can find it in Cancelled.', 'සැලැස්ම අවලංගු කළා. එය අවලංගු කළ සැලසුම් යටතේ ඇත.') : l('Plan cancelled. Device reminder cleanup failed; reopen the app to retry.', 'සැලැස්ම අවලංගු කළා. උපාංග මතක් කිරීම් ඉවත් කිරීමට යෙදුම නැවත විවෘත කරන්න.'));
    } catch {
      setError(l('Could not cancel this plan. Please refresh and try again.', 'සැලැස්ම අවලංගු කළ නොහැක. නැවත පූරණය කර උත්සාහ කරන්න.'));
    } finally {
      setPendingCancel(null); cancelLock.current = false; setCancelling(false);
    }
  };
  const visiblePlans = plans.filter(plan => planGroup(plan) === filter);
  const activePlans = plans.filter(plan => planGroup(plan) === 'active');

  return (
    <SafeAreaView edges={["top"]} style={[styles.page, { backgroundColor: colors.background }]}> 
      <ScreenHeader title={l('Growing plans','වගා සැලසුම්')} subtitle={profile?.fullName} icon="sprout" onBack={onBack} />

      {loading ? (
        <View style={styles.center}><ActivityIndicator size="large" color={colors.primary} /></View>
      ) : (
        <ScrollView
          contentContainerStyle={styles.content}
          refreshControl={<RefreshControl refreshing={loading} onRefresh={loadPlans} tintColor={colors.primary} />}
        >
          <View style={[styles.summary, { backgroundColor: colors.primary }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}><MaterialCommunityIcons name="sprout-outline" size={28} color={colors.primaryContrast} /><Text style={[styles.summaryTitle, { color: colors.primaryContrast }]}>{l('Your growing season', 'ඔබේ වගා සමය')}</Text></View>
            <Text style={[styles.summaryCopy, { color: colors.primaryContrast }]}>{l('Follow your crops from preparation to harvest.', 'බිම් සැකසීමේ සිට අස්වැන්න දක්වා වගාව නිරීක්ෂණය කරන්න.')}</Text>
            <View style={styles.summaryStats}>
              <View style={{ flex: 1 }}><Text style={[styles.summaryNumber, { color: colors.primaryContrast }]}>{activePlans.length}</Text><Text style={{ color: colors.primaryContrast }}>{l('Growing plans', 'වගා කරමින්')}</Text></View>
              <View style={{ flex: 1 }}><Text style={[styles.summaryNumber, { color: colors.primaryContrast }]}>{activePlans.reduce((sum,p)=>sum+Number(p.cultivatedArea||0),0).toFixed(1)} ha</Text><Text style={{ color: colors.primaryContrast }}>{l('Under cultivation', 'වගා වපසරිය')}</Text></View>
            </View>
          </View>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8, paddingBottom: 18 }}>{(['active','setup','completed','cancelled'] as const).map(value=><TouchableOpacity accessibilityRole="tab" accessibilityState={{ selected: filter === value }} key={value} onPress={()=>setFilter(value)} style={[styles.filterChip,{borderColor:filter===value?colors.primary:colors.border,backgroundColor:filter===value?colors.primary:colors.surface}]}><Text style={{fontWeight:'700',color:filter===value?colors.primaryContrast:colors.text}}>{filterLabel(value)} · {plans.filter(p=>planGroup(p)===value).length}</Text></TouchableOpacity>)}</ScrollView>
          {notice ? <Text accessibilityLiveRegion="polite" style={[styles.feedback,{color:colors.primary,backgroundColor:colors.primarySoft}]}>{notice}</Text> : null}
          {error ? <Text accessibilityRole="alert" style={[styles.feedback,{color:colors.danger,backgroundColor:colors.dangerSoft}]}>{error}</Text> : null}
          {!error && visiblePlans.length === 0 ? (
            <View style={[styles.emptyCard, { backgroundColor: colors.surface }]}> 
              <MaterialCommunityIcons name="sprout-outline" size={46} color={colors.primary} />
              <Text style={[styles.emptyTitle, { color: colors.text }]}>{plans.length?l('No plans in this view','මෙහි සැලසුම් නොමැත'):l('No saved plans yet','තවම සුරැකි සැලසුම් නොමැත')}</Text>
              <Text style={[styles.emptyText, { color: colors.textSecondary }]}>{plans.length?l('Switch tabs to see your other plans.','වෙනත් සැලසුම් බැලීමට ටැබ් මාරු කරන්න.'):l('Choose a recommended crop and create your cultivation plan.','නිර්දේශිත බෝගයක් තෝරා වගා සැලැස්ම සාදන්න.')}</Text>
            </View>
          ) : null}

          {visiblePlans.map((plan) => (
            <View key={plan.id} style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }, theme.shadows.soft]}>
              <View style={styles.cardHeader}>
                <View style={[styles.cropIcon, { backgroundColor: colors.primary + "18" }]}>
                  <MaterialCommunityIcons name="sprout" size={25} color={colors.primary} />
                </View>
                <View style={styles.cropCopy}>
                  <Text style={[styles.cropName, { color: colors.text }]}>{tx(plan.cropName || plan.cropId || '')}</Text>
                  <Text style={[styles.meta, { color: colors.textSecondary }]}>{plan.season} {plan.year} · {plan.location}</Text>
                </View>
                <View style={[styles.status, { backgroundColor: colors.primary + "18" }]}>
                  <Text style={[styles.statusText, { color: colors.primary }]}>{filterLabel(planGroup(plan))}</Text>
                </View>
              </View>

              <View style={styles.metrics}>
                <Metric label={l('Cultivated area','වගා වපසරිය')} value={`${Number(plan.cultivatedArea ?? 0).toFixed(1)} ha`} colors={colors} />
                <Metric label={l('Expected harvest','අපේක්ෂිත අස්වැන්න')} value={plan.status==='cancelled'?'—':plan.cultivation?.harvestDate??l('Set planting date','සිටුවීමේ දිනය සකසන්න')} colors={colors} />
                <Metric label={l('Growth stage','වර්ධන අවධිය')} value={plan.status==='cancelled'?filterLabel('cancelled'):plan.cultivation?growthStage(plan.cultivation)[language]:l('Setup needed','සකස් කළ යුතුය')} colors={colors} />
                <Metric label={l('Progress','ප්‍රගතිය')} value={plan.cultivation?`${cultivationProgress(plan.cultivation)}%`:'—'} colors={colors} />
              </View>
              {plan.status==='cancelled'?<Text style={[styles.emptyText,{color:colors.textSecondary}]}>{l('Cancelled. Activity history is kept. This plan no longer contributes to planned supply or future reminders.','අවලංගු කළා. කටයුතු ඉතිහාසය තබා ගනී. සැලසුම්ගත සැපයුමට හා ඉදිරි මතක් කිරීම්වලට ඇතුළත් නොවේ.')}</Text>:<View style={[styles.actions,{borderTopColor:colors.border}]}>
                <TouchableOpacity accessibilityRole="button" onPress={()=>onOpenPlan(plan)} style={[styles.actionButton,{backgroundColor:colors.primarySoft}]}><Text style={{color:colors.primary,fontWeight:'800'}}>{planGroup(plan)==='setup'?l('Set up plan','සැලැස්ම සකසන්න'):l('View plan →','සැලැස්ම බලන්න →')}</Text></TouchableOpacity>
                {planGroup(plan)!=='completed'?<TouchableOpacity accessibilityRole="button" accessibilityLabel={`${l('Cancel plan','සැලැස්ම අවලංගු කරන්න')}: ${tx(plan.cropName)}`} disabled={cancelling} onPress={()=>{setError('');setPendingCancel(plan);}} style={[styles.actionButton,{backgroundColor:colors.dangerSoft}]}><MaterialCommunityIcons name="close-circle-outline" size={18} color={colors.danger}/><Text style={{color:colors.danger,fontWeight:'700'}}>{l('Cancel plan','අවලංගු කරන්න')}</Text></TouchableOpacity>:null}
              </View>}
            </View>
          ))}
        </ScrollView>
      )}
      <Modal visible={!!pendingCancel} transparent animationType="fade" onRequestClose={()=>{if(!cancelling)setPendingCancel(null);}}>
        <View style={[styles.backdrop,{backgroundColor:colors.overlayStrong}]}><View accessibilityViewIsModal style={[styles.dialog,{backgroundColor:colors.surface}]}>
          <MaterialCommunityIcons name="close-circle-outline" size={38} color={colors.danger}/>
          <Text accessibilityRole="header" style={[styles.dialogTitle,{color:colors.text}]}>{l('Cancel this crop plan?','මෙම වගා සැලැස්ම අවලංගු කරන්නද?')}</Text>
          <Text style={[styles.dialogCopy,{color:colors.text}]}>{tx(pendingCancel?.cropName??'')} · {pendingCancel?.season} {pendingCancel?.year}</Text>
          <Text style={[styles.dialogCopy,{color:colors.textSecondary}]}>{l('This stops future reminders and removes the plan from planned supply. Activity history is kept. You will need a new plan to grow this crop again.','ඉදිරි මතක් කිරීම් නවතා සැලසුම්ගත සැපයුමෙන් සැලැස්ම ඉවත් කරයි. කටයුතු ඉතිහාසය තබා ගනී. නැවත වගා කිරීමට නව සැලැස්මක් සාදන්න.')}</Text>
          <TouchableOpacity accessibilityRole="button" disabled={cancelling} onPress={()=>void confirmCancel()} style={[styles.dialogButton,{backgroundColor:colors.danger,opacity:cancelling?.65:1}]}>{cancelling?<ActivityIndicator color="#fff"/>:<Text style={{color:'#fff',fontWeight:'800'}}>{l('Yes, cancel plan','ඔව්, අවලංගු කරන්න')}</Text>}</TouchableOpacity>
          <TouchableOpacity accessibilityRole="button" disabled={cancelling} onPress={()=>setPendingCancel(null)} style={[styles.dialogButton,{backgroundColor:colors.surfaceSecondary}]}><Text style={{color:colors.text,fontWeight:'800'}}>{l('Keep growing','වගාව දිගටම කරගෙන යන්න')}</Text></TouchableOpacity>
        </View></View>
      </Modal>
    </SafeAreaView>
  );
}

type MetricColors = { background: string; textSecondary: string; text: string };

function Metric({ label, value, colors }: { label: string; value: string; colors: MetricColors }) {
  return <View style={[styles.metric, { backgroundColor: colors.background }]}><Text style={[styles.metricLabel, { color: colors.textSecondary }]}>{label}</Text><Text style={[styles.metricValue, { color: colors.text }]}>{value}</Text></View>;
}

const styles = premiumStyles({
  page: { flex: 1 },
  header: { flexDirection: "row", alignItems: "center", paddingHorizontal: 16, paddingVertical: 14, borderBottomWidth: 1 },
  backButton: { padding: 8, marginRight: 6 },
  headerCopy: { flex: 1 }, title: { fontSize: 21, fontWeight: "800" }, subtitle: { fontSize: 12, marginTop: 2 },
  center: { flex: 1, alignItems: "center", justifyContent: "center" },
  content: { padding: 18, paddingBottom: 40, gap: 2, maxWidth: 880, width: '100%', alignSelf: 'center' },
  summary: { padding: 22, borderRadius: 24, marginBottom: 20 }, summaryTitle: { fontSize: 22, fontWeight: '800', flex: 1 }, summaryCopy: { lineHeight: 21, marginTop: 8, opacity: .9 }, summaryStats: { flexDirection: 'row', marginTop: 22, gap: 24 }, summaryNumber: { fontSize: 28, fontWeight: '800', marginBottom: 4 },
  filterChip: { paddingVertical: 11, paddingHorizontal: 15, borderRadius: 24, borderWidth: 1 }, feedback: { padding: 14, borderRadius: 14, lineHeight: 21, marginBottom: 14 },
  actions: { flexDirection: 'row', flexWrap: 'wrap', gap: 10, borderTopWidth: 1, marginTop: 18, paddingTop: 16 }, actionButton: { flexGrow: 1, padding: 13, borderRadius: 14, flexDirection: 'row', gap: 7, alignItems: 'center', justifyContent: 'center' },
  backdrop: { flex: 1, padding: 22, alignItems: 'center', justifyContent: 'center' }, dialog: { padding: 24, borderRadius: 26, width: '100%', maxWidth: 440 }, dialogTitle: { fontSize: 23, fontWeight: '800', marginTop: 16 }, dialogCopy: { lineHeight: 22, marginTop: 12 }, dialogButton: { padding: 16, borderRadius: 15, marginTop: 14, alignItems: 'center' },
  error: { color: "#DC2626", textAlign: "center", marginVertical: 24 },
  emptyCard: { alignItems: "center", padding: 30, borderRadius: 18, marginTop: 30 },
  emptyTitle: { fontSize: 18, fontWeight: "800", marginTop: 12 }, emptyText: { textAlign: "center", lineHeight: 20, marginTop: 6 },
  card: { borderWidth: 1, borderRadius: 20, padding: 18, marginBottom: 14 },
  cardHeader: { flexDirection: "row", alignItems: "center", flexWrap: 'wrap', gap: 6 }, cropIcon: { width: 46, height: 46, borderRadius: 14, alignItems: "center", justifyContent: "center" },
  cropCopy: { flex: 1, marginLeft: 11 }, cropName: { fontSize: 18, fontWeight: "800" }, meta: { fontSize: 12, marginTop: 3 },
  status: { borderRadius: 20, paddingHorizontal: 9, paddingVertical: 5 }, statusText: { fontSize: 11, fontWeight: "800", textTransform: "capitalize" },
  metrics: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginTop: 14 }, metric: { width: "48%", borderRadius: 12, padding: 11 },
  metricLabel: { fontSize: 10, textTransform: "uppercase" }, metricValue: { fontSize: 14, fontWeight: "800", marginTop: 3 }, savedAt: { fontSize: 11, marginTop: 12 },
});
