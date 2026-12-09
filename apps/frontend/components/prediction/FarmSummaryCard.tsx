import { premiumStyles } from "@/theme/premium";
import { useFormI18n } from "@/i18n/useFormI18n";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import React from "react";
import { Text, View } from "react-native";
import { useTheme } from '@/context/ThemeContext';

import { ProfileData } from "../screens/profile-types";
import {
    predictionColors,
    predictionRadius,
    predictionShadow,
    predictionSpacing,
} from "./theme";

type FarmSummaryCardProps = {
  profile?: ProfileData | null;
  farmerRegion: string;
  farmerDistrict: string;
  farmerLandArea: string;
  farmerIrrigation: string;
  farmerExperience: string;
};

type SummaryItem = {
  icon: keyof typeof MaterialCommunityIcons.glyphMap;
  label: string;
  value: string;
};

export function FarmSummaryCard({
  profile,
  farmerRegion,
  farmerDistrict,
  farmerLandArea,
  farmerIrrigation,
  farmerExperience,
}: FarmSummaryCardProps) {
  const { tx } = useFormI18n();
  const {colors}=useTheme().theme;

  if (!profile) return null;

  const items: SummaryItem[] = [
    {
      icon: "account-circle-outline",
      label: tx("Farmer"),
      value: profile.fullName,
    },
    {
      icon: "map-marker-outline",
      label: tx("Location"),
      value: tx(farmerDistrict || farmerRegion),
    },
    {
      icon: "vector-square",
      label: tx("Farm Size"),
      value: `${farmerLandArea} ${tx("ha")}`,
    },
    {
      icon: "water-outline",
      label: tx("Irrigation"),
      value: tx(farmerIrrigation),
    },
    {
      icon: "star-outline",
      label: tx("Experience"),
      value: `${farmerExperience} ${tx("yrs")}`,
    },
  ];

  return (
    <View style={[styles.card,{backgroundColor:colors.surface,borderColor:colors.border,borderWidth:1}]}>
      <View style={styles.header}>
        <MaterialCommunityIcons
          name="account-group-outline"
          size={18}
          color={predictionColors.primary}
        />
        <Text style={[styles.title,{color:colors.text}]}>{tx("Farm Summary")}</Text>
      </View>
      <View style={styles.grid}>
        {items.map((item) => (
          <SummaryTile key={item.label} item={item} />
        ))}
      </View>
    </View>
  );
}

function SummaryTile({ item }: { item: SummaryItem }) {
  const {colors}=useTheme().theme;
  return (
    <View style={[styles.tile,{backgroundColor:colors.backgroundAlt}]}>
      <View style={[styles.iconWrap,{backgroundColor:colors.primarySoft}]}>
        <MaterialCommunityIcons
          name={item.icon}
          size={16}
          color={colors.primary}
        />
      </View>
      <View style={styles.tileTextWrap}>
        <Text style={[styles.tileLabel,{color:colors.textMuted}]}>
          {item.label}
        </Text>
        <Text style={[styles.tileValue,{color:colors.text}]}>
          {item.value}
        </Text>
      </View>
    </View>
  );
}

const styles = premiumStyles({
  card: {
    backgroundColor: predictionColors.card,
    borderRadius: predictionRadius.lg,
    padding: predictionSpacing.lg,
    ...predictionShadow.soft,
  },
  header: {
    flexDirection: "row",
    alignItems: "center",
    gap: predictionSpacing.sm,
    marginBottom: predictionSpacing.md,
  },
  title: {
    fontSize: 14,
    fontWeight: "800",
    color: predictionColors.text,
  },
  grid: {
    flexDirection: "row",
    flexWrap:'wrap',
    gap: predictionSpacing.md,
    marginBottom: predictionSpacing.md,
  },
  tile: {
    flexBasis:'47%',
    flexGrow:1,
    minWidth:136,
    flexDirection: "row",
    alignItems: "center",
    gap: predictionSpacing.sm,
    backgroundColor: predictionColors.background,
    borderRadius: predictionRadius.md,
    padding: predictionSpacing.md,
  },
  iconWrap: {
    width: 30,
    height: 30,
    borderRadius: 15,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: predictionColors.accentSoft,
  },
  tileTextWrap: {
    flex: 1,
  },
  tileLabel: {
    fontSize: 9,
    fontWeight: "700",
    color: predictionColors.textMuted,
    textTransform: "uppercase",
    letterSpacing: 0.4,
  },
  tileValue: {
    fontSize: 12,
    fontWeight: "700",
    color: predictionColors.text,
    marginTop: 1,
  },
});
