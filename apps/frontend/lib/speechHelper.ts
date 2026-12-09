/**
 * Bilingual (Sinhala + English) Read-Aloud helper using expo-speech
 * with Web SpeechSynthesis fallback for browser previews.
 */
import * as Speech from "expo-speech";
import { Platform } from "react-native";

import type { AgentCropRecommendation } from "./agent-api";
import type { WhatIfResult } from "./aiService";

export function stopSpeaking(): void {
  try {
    Speech.stop();
  } catch {
    // ignore if unavailable
  }
  if (Platform.OS === "web" && typeof window !== "undefined" && "speechSynthesis" in window) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      // ignore
    }
  }
}

export function speakText(
  text: string,
  language: "en" | "si",
  onDone?: () => void,
): void {
  stopSpeaking();
  const clean = text.trim();
  if (!clean) {
    onDone?.();
    return;
  }

  const locale = language === "si" ? "si-LK" : "en-US";

  if (Platform.OS === "web" && typeof window !== "undefined" && "speechSynthesis" in window) {
    try {
      const utterance = new SpeechSynthesisUtterance(clean);
      utterance.lang = locale;
      utterance.rate = language === "si" ? 0.92 : 0.98;
      utterance.onend = () => onDone?.();
      utterance.onerror = () => onDone?.();
      window.speechSynthesis.speak(utterance);
      return;
    } catch {
      // fall through to expo-speech
    }
  }

  Speech.speak(clean, {
    language: locale,
    rate: language === "si" ? 0.9 : 0.98,
    pitch: 1.0,
    onDone,
    onStopped: onDone,
    onError: () => onDone?.(),
  });
}

export function buildRecommendationSpeech(
  rec: AgentCropRecommendation,
  explanation: string,
  language: "en" | "si",
): string {
  const yieldText =
    rec.predictedYieldTPerHa != null ? `${rec.predictedYieldTPerHa}` : "";
  const revenueText =
    rec.expectedGrossRevenueRs != null
      ? Math.round(rec.expectedGrossRevenueRs).toLocaleString("en-US")
      : "";
  const gapText =
    rec.demandGapTonnes != null ? `${Math.abs(rec.demandGapTonnes)}` : "";

  if (language === "si") {
    const parts = [
      `${rec.cropName} සඳහා නිර්දේශ ලකුණු සියයෙන් ${Math.round(rec.recommendationScore)} කි.`,
    ];
    if (yieldText) {
      parts.push(`හෙක්ටයාරයකට අපේක්ෂිත අස්වැන්න ටොන් ${yieldText} කි.`);
    }
    if (revenueText) {
      parts.push(`ඇස්තමේන්තු කළ දළ ආදායම රුපියල් ${revenueText} කි.`);
    }
    if (rec.demandGapTonnes != null) {
      if (rec.demandGapTonnes > 0) {
        parts.push(`දැනට වෙළඳපොළේ ටොන් ${gapText} ක ඉල්ලුම් අවස්ථාවක් ඇත.`);
      } else if (rec.demandGapTonnes < 0) {
        parts.push(`දැනට ටොන් ${gapText} ක අතිරික්ත සැපයුමක් ඇත.`);
      }
    }
    if (explanation) {
      parts.push(explanation);
    }
    return parts.join(" ");
  }

  const parts = [
    `${rec.cropName} scored ${Math.round(rec.recommendationScore)} out of 100.`,
  ];
  if (yieldText) {
    parts.push(`Expected yield is ${yieldText} tonnes per hectare.`);
  }
  if (revenueText) {
    parts.push(`Estimated gross revenue is ${revenueText} rupees.`);
  }
  if (explanation) {
    parts.push(explanation);
  }
  return parts.join(" ");
}

export function buildWhatIfSpeech(
  whatIf: WhatIfResult,
  language: "en" | "si",
): string {
  const prod = whatIf.expectedProductionTonnes.toFixed(1);
  const rev = Math.round(whatIf.expectedGrossRevenue).toLocaleString("en-US");

  if (language === "si") {
    return (
      `ඔබ ${whatIf.cropName} වගා කළහොත්, අපේක්ෂිත නිෂ්පාදනය ටොන් ${prod} කි. ` +
      `ඇස්තමේන්තු කළ දළ ආදායම රුපියල් ${rev} කි. ` +
      `සැලසුම් කළ සැපයුම ටොන් ${whatIf.before.supply.toFixed(1)} සිට ${whatIf.after.supply.toFixed(1)} දක්වා වැඩි වේ. ` +
      `නිර්දේශ ලකුණු ${whatIf.before.score} සිට ${whatIf.after.score} දක්වා වෙනස් වේ.`
    );
  }

  return (
    `If you grow ${whatIf.cropName}, your expected production is ${prod} tonnes ` +
    `with an estimated gross revenue of ${rev} rupees. ` +
    `Planned supply moves from ${whatIf.before.supply.toFixed(1)} to ${whatIf.after.supply.toFixed(1)} tonnes, ` +
    `and the recommendation score changes from ${whatIf.before.score} to ${whatIf.after.score}.`
  );
}
