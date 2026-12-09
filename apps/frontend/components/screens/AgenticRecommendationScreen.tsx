import { premiumStyles } from "@/theme/premium";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  ActivityIndicator,
  FlatList,
  PanResponder,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { ScreenHeader } from "@/components/ui/ScreenHeader";

import { useI18n } from "../../i18n";
import { useTheme } from "@/context/ThemeContext";
import {
  AgentCropRecommendation,
  AgentRecommendationResponse,
  runAgentRecommendation,
} from "../../lib/agent-api";
import {
  simulateCropChoice,
  WhatIfResult,
} from "../../lib/aiService";
import {
  buildRecommendationSpeech,
  buildWhatIfSpeech,
  speakText,
  stopSpeaking,
} from "../../lib/speechHelper";
import { ChatBot } from "../chat/ChatBot";
import { toCropOptionFromAgent } from "../../lib/cropConverters";
import type { CropOption } from "../../lib/plan-types";
import {
  predictionColors,
  createPredictionPalette,
  predictionRadius,
  predictionShadow,
  predictionSpacing,
} from "../prediction/theme";
import { ProfileData } from "./profile-types";

type AgenticRecommendationScreenProps = {
  profile?: ProfileData | null;
  onBackToHome: () => void;
  onViewPlan?: (option: CropOption, context?: {season:'Yala'|'Maha';year:number;landArea:number;district:string;hasIrrigation:boolean}) => void;
};

function seasonFromDate(): "Yala" | "Maha" {
  const month = new Date().getMonth() + 1; // 1-12
  return [10, 11, 12, 1, 2, 3].includes(month) ? "Maha" : "Yala";
}

function resolveDistrict(profile?: ProfileData | null): string {
  const raw = profile?.region?.trim();
  if (!raw) return "Kandy";
  const known = [
    "Nuwara Eliya",
    "Badulla",
    "Kandy",
    "Gampaha",
    "Kalutara",
    "Ratnapura",
    "Kurunegala",
  ];
  return known.find((d) => d.toLowerCase() === raw.toLowerCase()) ?? "Kandy";
}

function resolveLandArea(profile?: ProfileData | null): number {
  if (profile?.role === "farmer" && profile.totalLandArea) {
    return profile.totalLandArea;
  }
  return 1.0;
}

function resolveIrrigation(profile?: ProfileData | null): boolean {
  if (profile?.role === "farmer") {
    return profile.hasIrrigation ?? true;
  }
  return true;
}

function friendlyExplanation(rec: AgentCropRecommendation): string {
  const fallback = `${rec.cropName} is a suitable option based on the current farm, market, and weather data. Use this recommendation as a planning guide, because prices and yields may change before harvest.`;
  const raw = rec.explanation?.trim();
  if (!raw) return fallback;

  let text = raw;
  if (/<\/think\s*>/i.test(text)) {
    text = text.split(/<\/think\s*>/i).pop()?.trim() ?? "";
  }
  text = text.replace(/<think\b[^>]*>[\s\S]*?<\/think\s*>/gi, "").trim();

  const looksLikeReasoning =
    /<think\b/i.test(text) ||
    /(analyze user input|identify key information|draft construction|check constraints|thinking process|provided data)/i.test(text);
  if (!text || looksLikeReasoning) return fallback;

  return text
    .replace(/```(?:\w+)?/g, "")
    .replace(/[*_]{1,3}/g, "")
    .replace(/^\s*(?:#{1,6}|\d+[.)]|[-•])\s*/gm, "")
    .replace(/\s+/g, " ")
    .trim() || fallback;
}

function CropRecommendationCard({
  rec,
  rank,
  onRefresh,
  onSelect,
  onWhatIf,
  isSpeaking,
  onToggleSpeak,
}: {
  rec: AgentCropRecommendation;
  rank: number;
  onRefresh: () => void;
  onSelect: () => void;
  onWhatIf?: () => void;
  isSpeaking?: boolean;
  onToggleSpeak?: (explanation: string) => void;
}) {
  const { t } = useI18n();
  const { isDark } = useTheme();
  const colors = createPredictionPalette(isDark);
  const explanation = rec.explanation?.trim() && !/(<think\b|analyze user input|draft construction|check constraints)/i.test(rec.explanation)
    ? friendlyExplanation(rec)
    : `${rec.cropName} ${t("personalizedFallback")}`;
  const renderFactorBar = (label: string, value: number, color: string) => (
    <View style={styles.factorRow}>
      <Text style={styles.factorLabel}>{label}</Text>
      <View style={styles.factorTrack}>
        <View
          style={[
            styles.factorFill,
            {
              width: `${Math.max(0, Math.min(100, value))}%`,
              backgroundColor: color,
            },
          ]}
        />
      </View>
      <Text style={styles.factorValue}>{Math.round(value)}</Text>
    </View>
  );

  const factorColor = (level: string) =>
    level === "High"
      ? predictionColors.danger
      : level === "Medium"
        ? predictionColors.warning
        : predictionColors.success;

  return (
    <View style={[styles.cropCard, { backgroundColor: colors.card, borderColor: colors.border }, predictionShadow.soft]}>
      <View style={styles.cropCardHeader}>
        <View style={styles.rankBadge}>
          <Text style={styles.rankText}>#{rank}</Text>
        </View>
        <View style={styles.cropTitleWrap}>
          <Text style={[styles.cropName, { color: colors.text }]}>{rec.cropName}</Text>
          <Text style={[styles.cropScore, { color: colors.textSecondary }]}> 
            {t("score")}: {rec.recommendationScore}/100
          </Text>
        </View>
        <MaterialCommunityIcons
          name="leaf"
          size={26}
          color={predictionColors.primary}
        />
      </View>

      <View style={[styles.actionRow, { marginTop: 12, marginBottom: 12 }]}>
        <TouchableOpacity onPress={onSelect} style={styles.actionButton}>
          <Text style={styles.actionButtonText}>{t('planTitle')}</Text>
          <MaterialCommunityIcons name="arrow-right" size={18} color="#fff" />
        </TouchableOpacity>
        {onWhatIf ? (
          <TouchableOpacity onPress={onWhatIf} style={[styles.actionButton, styles.saveButton]}>
            <MaterialCommunityIcons name="chart-line" size={18} color="#fff" />
            <Text style={styles.actionButtonText}>{t('cropWhatIf')}</Text>
          </TouchableOpacity>
        ) : null}
      </View>
      <View style={styles.metricGrid}>
        <View style={[styles.metric, { backgroundColor: colors.background }]}> 
          <MaterialCommunityIcons name="scale-balance" size={18} color={predictionColors.primary} />
          <Text style={styles.metricLabel}>{t("expectedYield")}</Text>
          <Text style={styles.metricValue}>
            {rec.predictedYieldTPerHa != null ? `${rec.predictedYieldTPerHa} T/ha` : "N/A"}
          </Text>
        </View>
        <View style={[styles.metric, { backgroundColor: colors.background }]}> 
          <MaterialCommunityIcons name="cash" size={18} color={predictionColors.primary} />
          <Text style={styles.metricLabel}>{t("expectedRevenue")}</Text>
          <Text style={styles.metricValue}>
            {rec.expectedGrossRevenueRs != null
              ? `Rs. ${rec.expectedGrossRevenueRs.toLocaleString("en-US")}`
              : "N/A"}
          </Text>
        </View>
        <View style={[styles.metric, { backgroundColor: colors.background }]}> 
          <MaterialCommunityIcons name="swap-horizontal" size={18} color={predictionColors.primary} />
          <Text style={styles.metricLabel}>{t("demandSupplyGap")}</Text>
          <Text style={styles.metricValue}>
            {rec.demandGapTonnes != null
              ? `${rec.demandGapTonnes > 0 ? "+" : ""}${rec.demandGapTonnes} t`
              : "N/A"}
          </Text>
        </View>
        <View style={[styles.metric, { backgroundColor: colors.background }]}> 
          <MaterialCommunityIcons name="account-group" size={18} color={factorColor(rec.competitionLevel)} />
          <Text style={styles.metricLabel}>{t("competition")}</Text>
          <Text style={[styles.metricValue, { color: factorColor(rec.competitionLevel) }]}>
            {rec.competitionLevel}
          </Text>
        </View>
      </View>

      <View style={styles.factorSection}>
        <Text style={styles.factorTitle}>{t("factorBreakdown")}</Text>
        {renderFactorBar(t("expectedYield"), rec.factors?.yieldScore ?? 0, predictionColors.success)}
        {renderFactorBar(t("price"), rec.factors?.priceScore ?? 0, predictionColors.primary)}
        {renderFactorBar(t("cropDemand"), rec.factors?.demandScore ?? 0, predictionColors.info)}
        {renderFactorBar(t("supplyGap"), rec.factors?.supplyGapScore ?? 0, predictionColors.accent)}
        {renderFactorBar(t("competition"), rec.factors?.competitionScore ?? 0, predictionColors.warning)}
        {renderFactorBar(t("weather"), rec.factors?.weatherScore ?? 0, predictionColors.gold)}
      </View>

      <View style={styles.riskRow}>
        <View style={[styles.riskChip, { backgroundColor: factorColor(rec.riskLevel) + "1A" }]}>
          <MaterialCommunityIcons name="alert-circle-outline" size={15} color={factorColor(rec.riskLevel)} />
          <Text style={[styles.riskChipText, { color: factorColor(rec.riskLevel) }]}>
            {t("risk")}: {rec.riskLevel}
          </Text>
        </View>
        <View style={styles.weatherChip}>
          <MaterialCommunityIcons name="weather-partly-cloudy" size={15} color={predictionColors.info} />
          <Text style={styles.weatherChipText}>Weather: {rec.weatherSuitability}%</Text>
        </View>
      </View>

      <View style={[styles.explanationBox, { backgroundColor: colors.accentSoft }]}> 
        <MaterialCommunityIcons name="lightbulb-on-outline" size={19} color={colors.primary} />
        <View style={styles.explanationContent}>
          <View style={styles.explanationHeaderRow}>
            <Text style={[styles.explanationTitle, { color: colors.text }]}>{t("whyThisCrop")}</Text>
            {onToggleSpeak ? (
              <TouchableOpacity
                onPress={() => onToggleSpeak(explanation)}
                style={[
                  styles.speakPill,
                  isSpeaking ? styles.speakPillActive : { backgroundColor: colors.card, borderColor: colors.border },
                ]}
                activeOpacity={0.8}
              >
                <MaterialCommunityIcons
                  name={isSpeaking ? "stop-circle-outline" : "volume-high"}
                  size={15}
                  color={isSpeaking ? predictionColors.white : colors.primary}
                />
                <Text
                  style={[
                    styles.speakPillText,
                    { color: isSpeaking ? predictionColors.white : colors.primary },
                  ]}
                >
                  {isSpeaking ? t("stopListening") : t("listen")}
                </Text>
              </TouchableOpacity>
            ) : null}
          </View>
          <Text style={[styles.explanationText, { color: colors.textSecondary }]}>{explanation}</Text>
        </View>
      </View>

      {onRefresh ? (
        <TouchableOpacity onPress={onRefresh} style={styles.refreshButton}>
          <MaterialCommunityIcons name="refresh" size={18} color={predictionColors.white} />
          <Text style={styles.refreshButtonText}>{t("refresh")}</Text>
        </TouchableOpacity>
      ) : null}
    </View>
  );
}

export function AgenticRecommendationScreen({
  profile,
  onBackToHome,
  onViewPlan,
}: AgenticRecommendationScreenProps) {
  const { t, language } = useI18n();
  const { isDark } = useTheme();
  const colors = createPredictionPalette(isDark);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [result, setResult] = useState<AgentRecommendationResponse | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const response = await runAgentRecommendation({
        farmer_id: profile?.id,
        region: resolveDistrict(profile),
        district: resolveDistrict(profile),
        land_area_ha: resolveLandArea(profile),
        has_irrigation: resolveIrrigation(profile),
        season: seasonFromDate(),
        year: new Date().getFullYear(),
      });
      setResult(response);
    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "Failed to load recommendations. Ensure the agent server is running on port 5001.",
      );
    } finally {
      setLoading(false);
    }
  }, [profile]);

  useEffect(() => {
    load();
  }, [load]);

  const [whatIf, setWhatIf] = useState<WhatIfResult | null>(null);
  const [confirmMsg, setConfirmMsg] = useState("");
  const [speakingId, setSpeakingId] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      stopSpeaking();
    };
  }, []);

  const handleToggleSpeak = useCallback(
    (id: string, textToSpeak: string) => {
      if (speakingId === id) {
        stopSpeaking();
        setSpeakingId(null);
        return;
      }
      setSpeakingId(id);
      speakText(textToSpeak, language === "si" ? "si" : "en", () => {
        setSpeakingId((current) => (current === id ? null : current));
      });
    },
    [speakingId, language],
  );

  const district = resolveDistrict(profile);
  const season = seasonFromDate();
  const year = new Date().getFullYear();
    const top = result?.top_crops?.[0] ?? null;
  const landArea = resolveLandArea(profile);
  const hasIrrigation = resolveIrrigation(profile);
  const seedCrops = useMemo(
    () => (result?.top_crops ?? []).map(toCropOptionFromAgent),
    [result],
  );

  const edgeSwipeResponder = PanResponder.create({
    onMoveShouldSetPanResponder: (_, gestureState) =>
      gestureState.moveX < 28 && gestureState.dx > 22 && Math.abs(gestureState.dy) < 20,
    onPanResponderRelease: (_, gestureState) => {
      if (gestureState.moveX < 40 && gestureState.dx > 50 && Math.abs(gestureState.dy) < 30) {
        onBackToHome();
      }
    },
  });

  const runWhatIf = useCallback(async (targetCrop?: AgentCropRecommendation | null) => {
    const cropToSimulate = targetCrop ?? top;
    if (!cropToSimulate) return;
    setConfirmMsg("");
    try {
      const sim = await simulateCropChoice({
        cropId: cropToSimulate.cropName,
        cultivatedArea: landArea,
        season,
        year,
        location: district,
        district,
        hasIrrigation,
        farmerId: profile?.id,
        language: language === "si" ? "si" : "en",
      });
      setWhatIf(sim);
    } catch (e) {
      setConfirmMsg(e instanceof Error ? e.message : "Simulation failed.");
    }
  }, [top, profile, landArea, hasIrrigation, district, season, year, language]);

  const runConfirm = useCallback(async () => {
    if (!top) return;
    onViewPlan?.(toCropOptionFromAgent(top), {season,year,landArea,district,hasIrrigation});
  }, [top, profile, landArea, hasIrrigation, district, season, year, onViewPlan]);

  return (
    <SafeAreaView edges={["top"]} style={[styles.safeArea, { backgroundColor: colors.background }]} {...edgeSwipeResponder.panHandlers}>
      <ScreenHeader title={t("aiCropRecommendations")} subtitle={`${district} · ${season} ${year} · ${landArea.toFixed(1)} ha`} icon="robot-outline" onBack={onBackToHome} />
        <FlatList
          data={[]}
          renderItem={() => null}
          contentContainerStyle={styles.scrollContent}
          showsVerticalScrollIndicator={false}
          ListHeaderComponent={
          <>
        <View style={[styles.introCard, { backgroundColor: colors.accentSoft, borderColor: colors.border }]}> 
          <View style={[styles.introIcon, { backgroundColor: colors.card }]}><MaterialCommunityIcons name="creation" size={22} color={colors.accent}/></View>
          <View style={{ flex: 1 }}><Text style={[styles.introTitle, { color: colors.text }]}>{t("personalizedFarm")}</Text><Text style={[styles.introText, { color: colors.textSecondary }]}>{t("rankingExplanation")}</Text></View>
        </View>

        <View style={styles.chatSection}>
          <View style={styles.sectionHeadingRow}><Text style={[styles.chatSectionTitle, { color: colors.text }]}>{t("chatHeader")}</Text><View style={[styles.aiBadge, { backgroundColor: colors.accentSoft }]}><Text style={[styles.aiBadgeText, { color: colors.accent }]}>{t("aiAssistant")}</Text></View></View>
          <ChatBot
            profile={profile}
            seedOptions={seedCrops}
            onSelectCrop={(opt) => onViewPlan?.(opt, {season,year,landArea,district,hasIrrigation})}
          />
        </View>

        {loading ? (
          <View style={[styles.stateBox, { backgroundColor: colors.card, borderColor: colors.border }]}> 
            <ActivityIndicator size="large" color={predictionColors.primary} />
            <Text style={[styles.stateText, { color: colors.text }]}> 
              Analyzing yield, market, weather, demand and supply...
            </Text>
          </View>
        ) : error ? (
          <View style={[styles.errorCard, { backgroundColor: colors.dangerSoft }]}> 
            <MaterialCommunityIcons
              name="alert-circle-outline"
              size={22}
              color={predictionColors.danger}
            />
            <Text style={styles.errorText}>{error}</Text>
            <TouchableOpacity onPress={load} style={styles.retryButton}>
              <Text style={styles.retryButtonText}>Retry</Text>
            </TouchableOpacity>
          </View>
        ) : result && result.top_crops && result.top_crops.length > 0 ? (
          <>
            {result.top_crops.map((rec, index) => (
              <CropRecommendationCard
                key={rec.cropName}
                rec={rec}
                rank={index + 1}
                onRefresh={load}
                onSelect={()=>onViewPlan?.(toCropOptionFromAgent(rec),{season,year,landArea,district,hasIrrigation})}
                onWhatIf={() => runWhatIf(rec)}
                isSpeaking={speakingId === `rec-${rec.cropName}`}
                onToggleSpeak={(explanation) =>
                  handleToggleSpeak(
                    `rec-${rec.cropName}`,
                    buildRecommendationSpeech(
                      rec,
                      explanation,
                      language === "si" ? "si" : "en",
                    ),
                  )
                }
              />
            ))}

            {top ? (
              <View style={[styles.actionCard, { backgroundColor: colors.card, borderColor: colors.border }, predictionShadow.soft]}> 
                <Text style={[styles.sectionTitle, { color: colors.text }]}>{t("cropDecisionTools")}</Text>

                <View style={styles.actionRow}>
                  <TouchableOpacity
                    style={styles.actionButton}
                    onPress={() => runWhatIf(top)}
                    activeOpacity={0.85}
                  >
                    <MaterialCommunityIcons
                      name="chart-line"
                      size={18}
                      color={predictionColors.white}
                    />
                    <Text style={styles.actionButtonText}>{t("cropWhatIf")}</Text>
                  </TouchableOpacity>
                  <TouchableOpacity
                    style={[styles.actionButton, styles.saveButton]}
                    onPress={runConfirm}
                    activeOpacity={0.85}
                  >
                    <MaterialCommunityIcons
                      name="check-circle-outline"
                      size={18}
                      color={predictionColors.white}
                    />
                    <Text style={styles.actionButtonText}>
                      {t("planTitle")}
                    </Text>
                  </TouchableOpacity>
                </View>

                {whatIf ? (
                  <View style={styles.simulationBox}>
                    <View style={styles.explanationHeaderRow}>
                      <Text style={styles.simulationTitle}>
                        {t("cropSimulation")} — {whatIf.cropName}
                      </Text>
                      <TouchableOpacity
                        onPress={() =>
                          handleToggleSpeak(
                            `whatif-${whatIf.cropName}`,
                            buildWhatIfSpeech(whatIf, language === "si" ? "si" : "en"),
                          )
                        }
                        style={[
                          styles.speakPill,
                          speakingId === `whatif-${whatIf.cropName}`
                            ? styles.speakPillActive
                            : { backgroundColor: colors.card, borderColor: colors.border },
                        ]}
                        activeOpacity={0.8}
                      >
                        <MaterialCommunityIcons
                          name={
                            speakingId === `whatif-${whatIf.cropName}`
                              ? "stop-circle-outline"
                              : "volume-high"
                          }
                          size={15}
                          color={
                            speakingId === `whatif-${whatIf.cropName}`
                              ? predictionColors.white
                              : colors.primary
                          }
                        />
                        <Text
                          style={[
                            styles.speakPillText,
                            {
                              color:
                                speakingId === `whatif-${whatIf.cropName}`
                                  ? predictionColors.white
                                  : colors.primary,
                            },
                          ]}
                        >
                          {speakingId === `whatif-${whatIf.cropName}`
                            ? t("stopListening")
                            : t("listen")}
                        </Text>
                      </TouchableOpacity>
                    </View>
                    <Text style={styles.simulationLine}>
                      {t("cropDemand")}:{" "}
                      {Math.max(0, whatIf.before.gap + whatIf.before.supply).toFixed(
                        0,
                      )}{" "}
                      t · {t("cropSupply")}: {whatIf.before.supply.toFixed(1)} →{" "}
                      {whatIf.after.supply.toFixed(1)} t · {t("cropGap")}:{" "}
                      {whatIf.before.gap > 0 ? "+" : ""}
                      {whatIf.before.gap.toFixed(1)} →{" "}
                      {whatIf.after.gap > 0 ? "+" : ""}
                      {whatIf.after.gap.toFixed(1)} t
                    </Text>
                    <Text style={styles.simulationLine}>
                      {t("score")}: {whatIf.before.score} → {whatIf.after.score} ·{" "}
                      {t("cropCompetition")}: {whatIf.before.competition} →{" "}
                      {whatIf.after.competition}
                    </Text>
                    <Text style={styles.simulationLine}>
                      {t("expectedYield")}: {whatIf.expectedProductionTonnes.toFixed(1)} t ·{" "}
                      {t("expectedRevenue")}: Rs.{" "}
                      {Math.round(whatIf.expectedGrossRevenue).toLocaleString("en-US")}
                    </Text>
                    <Text style={styles.simulationMessage}>{whatIf.message}</Text>
                  </View>
                ) : null}

                {confirmMsg ? (
                  <Text style={styles.confirmText}>{confirmMsg}</Text>
                ) : null}
              </View>
            ) : null}
          </>
        ) : (
          <View style={[styles.stateBox, { backgroundColor: colors.card, borderColor: colors.border }]}> 
            <MaterialCommunityIcons
              name="cloud-alert-outline"
              size={40}
              color={predictionColors.textMuted}
            />
            <Text style={[styles.stateText, { color: colors.text }]}>{t("noRecommendations")}</Text>
          </View>
        )}
                      </>
        }
      />
    </SafeAreaView>
  );
}


const styles = premiumStyles({
  safeArea: { flex: 1 },
    container: {
    flex: 1,
    backgroundColor: predictionColors.background,
  },
  chatSection: {
    marginTop: predictionSpacing.md,
    marginBottom: predictionSpacing.lg,
  },
  chatSectionTitle: {
    fontSize: 17,
    fontWeight: "900",
    color: predictionColors.textSecondary,
    marginBottom: predictionSpacing.sm,
  },
  scrollContent: {
    paddingHorizontal: predictionSpacing.lg,
    paddingTop: predictionSpacing.lg,
    paddingBottom: predictionSpacing.xxl,
  },
  introCard: { flexDirection: "row", alignItems: "center", gap: 12, borderWidth: 1, borderRadius: 20, padding: 16, marginBottom: 18 },
  introIcon: { width: 44, height: 44, borderRadius: 14, alignItems: "center", justifyContent: "center" },
  introTitle: { fontSize: 15, fontWeight: "900" }, introText: { fontSize: 12, lineHeight: 18, marginTop: 3 },
  sectionHeadingRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: 10 },
  aiBadge: { borderRadius: 999, paddingHorizontal: 10, paddingVertical: 5 }, aiBadgeText: { fontSize: 10, fontWeight: "800" },
  hero: {
    borderRadius: predictionRadius.xl,
    padding: predictionSpacing.xl,
    marginBottom: predictionSpacing.lg,
    ...predictionShadow.card,
  },
  topRow: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: predictionSpacing.lg,
  },
  backButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "rgba(255,255,255,0.22)",
  },
  heroIconWrap: {
    width: 48,
    height: 48,
    borderRadius: 16,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "rgba(255,255,255,0.28)",
  },
  title: {
    fontSize: 26,
    fontWeight: "900",
    color: predictionColors.white,
    letterSpacing: 0.2,
  },
  subtitle: {
    marginTop: 6,
    fontSize: 13,
    lineHeight: 19,
    color: "rgba(255,255,255,0.92)",
  },
  stateBox: {
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: predictionColors.card,
    borderRadius: predictionRadius.lg,
    padding: predictionSpacing.xxl,
    borderWidth: 1,
    ...predictionShadow.soft,
  },
  stateText: {
    marginTop: predictionSpacing.lg,
    fontSize: 15,
    fontWeight: "700",
    color: predictionColors.text,
    textAlign: "center",
  },
  errorCard: {
    flexDirection: "row",
    alignItems: "center",
    gap: predictionSpacing.sm,
    backgroundColor: predictionColors.dangerSoft,
    borderRadius: predictionRadius.md,
    padding: predictionSpacing.md,
  },
  errorText: {
    flex: 1,
    color: "#991B1B",
    fontSize: 13,
    lineHeight: 18,
  },
  retryButton: {
    paddingHorizontal: predictionSpacing.md,
    paddingVertical: predictionSpacing.sm,
    borderRadius: predictionRadius.sm,
    backgroundColor: predictionColors.danger,
  },
  retryButtonText: {
    color: predictionColors.white,
    fontSize: 13,
    fontWeight: "700",
  },
  cropCard: {
    backgroundColor: predictionColors.card,
    borderRadius: predictionRadius.lg,
    padding: predictionSpacing.lg,
    marginBottom: predictionSpacing.lg,
    borderWidth: 1,
    ...predictionShadow.soft,
  },
  cropCardHeader: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: predictionSpacing.md,
  },
  rankBadge: {
    width: 42,
    height: 42,
    borderRadius: 14,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: predictionColors.primary,
    marginRight: predictionSpacing.md,
  },
  rankText: {
    color: predictionColors.white,
    fontSize: 15,
    fontWeight: "900",
  },
  cropTitleWrap: {
    flex: 1,
  },
  cropName: {
    fontSize: 18,
    fontWeight: "800",
    color: predictionColors.text,
  },
  cropScore: {
    marginTop: 2,
    fontSize: 12,
    color: predictionColors.textSecondary,
  },
  metricGrid: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: predictionSpacing.sm,
  },
  metric: {
    flexBasis: "48%",
    flexGrow: 1,
    backgroundColor: predictionColors.background,
    borderRadius: predictionRadius.md,
    padding: predictionSpacing.md,
  },
  metricLabel: {
    marginTop: 4,
    fontSize: 11,
    color: predictionColors.textMuted,
  },
  metricValue: {
    marginTop: 2,
    fontSize: 14,
    fontWeight: "800",
    color: predictionColors.text,
  },
  factorSection: {
    marginTop: predictionSpacing.lg,
  },
  factorTitle: {
    fontSize: 13,
    fontWeight: "800",
    color: predictionColors.textSecondary,
    marginBottom: predictionSpacing.sm,
  },
  factorRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: predictionSpacing.sm,
    marginBottom: predictionSpacing.xs,
  },
  factorLabel: {
    width: 82,
    fontSize: 11,
    color: predictionColors.textSecondary,
  },
  factorTrack: {
    flex: 1,
    height: 6,
    borderRadius: 4,
    backgroundColor: predictionColors.border,
    overflow: "hidden",
  },
  factorFill: {
    height: 6,
    borderRadius: 4,
  },
  factorValue: {
    width: 28,
    fontSize: 11,
    fontWeight: "700",
    color: predictionColors.text,
    textAlign: "right",
  },
  riskRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: predictionSpacing.sm,
    marginTop: predictionSpacing.lg,
  },
  riskChip: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: predictionRadius.pill,
  },
  riskChipText: {
    fontSize: 12,
    fontWeight: "700",
  },
  weatherChip: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: predictionRadius.pill,
    backgroundColor: predictionColors.infoSoft,
  },
  weatherChipText: {
    fontSize: 12,
    fontWeight: "700",
    color: predictionColors.info,
  },
  explanationBox: {
    flexDirection: "row",
    alignItems: "flex-start",
    gap: predictionSpacing.sm,
    backgroundColor: predictionColors.accentSoft,
    borderRadius: predictionRadius.md,
    padding: predictionSpacing.md,
    marginTop: predictionSpacing.lg,
  },
  explanationContent: {
    flex: 1,
  },
  explanationTitle: {
    fontSize: 13,
    fontWeight: "800",
    marginBottom: 4,
  },
  explanationText: {
    fontSize: 13,
    lineHeight: 19,
    color: predictionColors.textSecondary,
  },
  refreshButton: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: predictionSpacing.sm,
    backgroundColor: predictionColors.primary,
    borderRadius: predictionRadius.md,
    padding: predictionSpacing.md,
    marginTop: predictionSpacing.lg,
  },
  refreshButtonText: {
    color: predictionColors.white,
    fontSize: 14,
    fontWeight: "800",
  },
  actionCard: {
    backgroundColor: predictionColors.card,
    borderRadius: predictionRadius.lg,
    padding: predictionSpacing.lg,
    marginTop: predictionSpacing.md,
    borderWidth: 1,
    ...predictionShadow.soft,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: "800",
    color: predictionColors.text,
    marginBottom: predictionSpacing.md,
  },
  actionRow: {
    flexDirection: "row",
    gap: predictionSpacing.sm,
  },
  actionButton: {
    flex: 1,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 6,
    backgroundColor: predictionColors.info,
    borderRadius: predictionRadius.md,
    padding: predictionSpacing.md,
  },
  saveButton: {
    backgroundColor: predictionColors.success,
  },
  actionButtonText: {
    color: predictionColors.white,
    fontSize: 14,
    fontWeight: "800",
  },
  simulationBox: {
    marginTop: predictionSpacing.md,
    backgroundColor: predictionColors.background,
    borderRadius: predictionRadius.md,
    padding: predictionSpacing.md,
  },
  simulationTitle: {
    fontSize: 13,
    fontWeight: "800",
    color: predictionColors.text,
    marginBottom: 4,
  },
  simulationLine: {
    fontSize: 12,
    color: predictionColors.textSecondary,
    lineHeight: 18,
  },
  simulationMessage: {
    marginTop: 6,
    fontSize: 12,
    lineHeight: 18,
    color: predictionColors.info,
  },
  confirmText: {
    marginTop: predictionSpacing.md,
    fontSize: 13,
    fontWeight: "700",
    color: predictionColors.success,
  },
  explanationHeaderRow: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 8,
    marginBottom: 4,
  },
  speakPill: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 999,
    borderWidth: 1,
  },
  speakPillActive: {
    backgroundColor: predictionColors.primary,
    borderColor: predictionColors.primary,
  },
  speakPillText: {
    fontSize: 11,
    fontWeight: "700",
  },
});
