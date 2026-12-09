import { premiumStyles } from "@/theme/premium";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import React from "react";
import { Text, TouchableOpacity, View } from "react-native";
import { useTheme } from "@/context/ThemeContext";

import type { ProfileData } from "../screens/profile-types";
import {
  dashboardColors,
  dashboardRadius,
  dashboardShadow,
  dashboardSpacing,
} from "./theme";

type AIInsightCardProps = {
  profile?: ProfileData | null;
  onLearnMore: () => void;
};

function buildInsight(profile?: ProfileData | null): string {
  if (!profile) {
    return "Complete your farmer profile to generate recommendations from your real farm details.";
  }
  if (profile.role === "farmer") {
    const land =
      profile.totalLandArea != null
        ? `${profile.totalLandArea} ha`
        : "your farm";
    const area = profile.region;
    const irrigation = profile.hasIrrigation ? "irrigated" : "rainfed";
    return `Run a fresh AI analysis for your ${land} ${irrigation} farm in ${area}. Recommendations will use current weather, market and supply data.`;
  }
  const crop = profile.preferredCrop ?? "your preferred crop";
  const area = profile.region;
  return `Review live market and supply information for ${crop} in ${area} before creating a purchase request.`;
}

export function AIInsightCard({ profile, onLearnMore }: AIInsightCardProps) {
  const { colors, shadows } = useTheme().theme;
  const message = buildInsight(profile);
  return (
    <View style={[styles.card, { backgroundColor: colors.surface, borderLeftColor: colors.ai }, shadows.soft]}>
      <View style={styles.header}>
        <View style={[styles.aiBadge, { backgroundColor: colors.ai }]}>
          <MaterialCommunityIcons
            name="robot-outline"
            size={16}
            color={colors.primaryContrast}
          />
        </View>
        <Text style={[styles.title, { color: colors.text }]}>AI Insight</Text>
      </View>
      <Text style={[styles.message, { color: colors.textSecondary }]}>{message}</Text>
      <TouchableOpacity
        style={styles.learnMore}
        onPress={onLearnMore}
        activeOpacity={0.8}
      >
        <Text style={[styles.learnMoreText, { color: colors.ai }]}>Learn More</Text>
        <MaterialCommunityIcons
          name="arrow-right"
          size={16}
          color={colors.ai}
        />
      </TouchableOpacity>
    </View>
  );
}

const styles = premiumStyles({
  card: {
    backgroundColor: dashboardColors.card,
    borderRadius: dashboardRadius.lg,
    padding: dashboardSpacing.lg,
    marginBottom: dashboardSpacing.lg,
    borderLeftWidth: 4,
    borderLeftColor: dashboardColors.primary,
    ...dashboardShadow.soft,
  },
  header: {
    flexDirection: "row",
    alignItems: "center",
    gap: dashboardSpacing.sm,
    marginBottom: dashboardSpacing.sm,
  },
  aiBadge: {
    width: 28,
    height: 28,
    borderRadius: 10,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: dashboardColors.primary,
  },
  title: {
    fontSize: 14,
    fontWeight: "800",
    color: dashboardColors.text,
  },
  message: {
    fontSize: 13,
    lineHeight: 19,
    color: dashboardColors.textSecondary,
  },
  learnMore: {
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    marginTop: dashboardSpacing.md,
    alignSelf: "flex-start",
  },
  learnMoreText: {
    fontSize: 13,
    fontWeight: "800",
    color: dashboardColors.primary,
  },
});
