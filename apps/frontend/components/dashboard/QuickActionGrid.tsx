import { premiumStyles } from "@/theme/premium";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import React from "react";
import { Text, TouchableOpacity, View, useWindowDimensions } from "react-native";
import { useTheme } from "@/context/ThemeContext";

import { dashboardRadius, dashboardSpacing } from "./theme";

export type QuickAction = {
  id: string;
  icon: keyof typeof MaterialCommunityIcons.glyphMap;
  title: string;
  description: string;
  background: string;
  iconColor: string;
};

type QuickActionGridProps = {
  actions: QuickAction[];
  onPress: (id: string) => void;
};

export function QuickActionGrid({ actions, onPress }: QuickActionGridProps) {
  const { colors, shadows } = useTheme().theme;
  const {width}=useWindowDimensions();
  return (
    <View style={styles.grid}>
      {actions.map((action, index) => {
        const tones = [
          [colors.weatherSoft, colors.weather],
          [colors.marketSoft, colors.market],
          [colors.aiSoft, colors.ai],
          [colors.primarySoft, colors.primary],
          [colors.warningSoft, colors.warning],
          [colors.infoSoft, colors.info],
          [colors.secondarySoft, colors.secondary],
        ];
        const [background, iconColor] = tones[index % tones.length];
        return (
        <TouchableOpacity
          key={action.id}
          style={[styles.card, { width:width>=900?'31.8%':'48%', backgroundColor: colors.surface, borderColor: colors.border }, shadows.soft]}
          activeOpacity={0.85}
          onPress={() => onPress(action.id)}
          accessibilityLabel={action.title}
        >
          <View
            style={[styles.iconWrap, { backgroundColor: background }]}
          >
            <MaterialCommunityIcons
              name={action.icon}
              size={26}
              color={iconColor}
            />
          </View>
          <Text style={[styles.title, { color: colors.text }]}>{action.title}</Text>
          <Text style={[styles.description, { color: colors.textSecondary }]}>{action.description}</Text>
          <View style={styles.arrow}><MaterialCommunityIcons name="arrow-top-right" size={18} color={colors.primary}/></View>
        </TouchableOpacity>
        );
      })}
    </View>
  );
}

const styles = premiumStyles({
  grid: {
    flexDirection: "row",
    flexWrap: "wrap",
    justifyContent: "space-between",
    gap: dashboardSpacing.md,
    marginBottom: dashboardSpacing.lg,
  },
  card: {
    width: "48%",
    borderWidth: 1,
    borderRadius: dashboardRadius.lg,
    padding: dashboardSpacing.lg,
    minHeight:158,
  },
  iconWrap: {
    width: 48,
    height: 48,
    borderRadius: 16,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: dashboardSpacing.md,
  },
  title: {
    fontSize: 16,
    fontWeight: "800",
    lineHeight: 22,
  },
  description: {
    marginTop: 4,
    fontSize: 13,
    lineHeight: 19,
  },
  arrow:{position:'absolute',right:18,top:20},
});
