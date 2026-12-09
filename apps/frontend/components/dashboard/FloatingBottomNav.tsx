import { premiumStyles } from "@/theme/premium";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import React, { useEffect, useRef } from "react";
import { Animated, Text, TouchableOpacity, View } from "react-native";
import { useTheme } from "@/context/ThemeContext";
import { useFormI18n } from '@/i18n/useFormI18n';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

type NavItem = { key: string; label: string; icon: keyof typeof MaterialCommunityIcons.glyphMap; activeIcon: keyof typeof MaterialCommunityIcons.glyphMap };
type Props = { active: string; onSelect: (key: string) => void; variant?: "farmer" | "buyer" };
const FARMER_ITEMS: NavItem[] = [
  { key: "home", label: "Home", icon: "home-outline", activeIcon: "home-variant" },
  { key: "predict", label: "Predict", icon: "chart-line-variant", activeIcon: "chart-areaspline" },
  { key: "alerts", label: "Alerts", icon: "bell-outline", activeIcon: "bell" },
  { key: "profile", label: "Profile", icon: "account-outline", activeIcon: "account" },
];
const BUYER_ITEMS: NavItem[] = [
  { key: "home", label: "Home", icon: "home-outline", activeIcon: "home-variant" },
  { key: "trade", label: "Trade", icon: "handshake-outline", activeIcon: "handshake" },
  { key: "alerts", label: "Alerts", icon: "bell-outline", activeIcon: "bell" },
  { key: "profile", label: "Profile", icon: "account-outline", activeIcon: "account" },
];

export function FloatingBottomNav({ active, onSelect, variant = "farmer" }: Props) {
  const { colors, shadows } = useTheme().theme;
  const items = variant === "buyer" ? BUYER_ITEMS : FARMER_ITEMS;
  const insets=useSafeAreaInsets();
  const {tx}=useFormI18n();
  return <View style={[styles.wrap, { bottom:Math.max(16,insets.bottom), backgroundColor: colors.surface, borderColor: colors.border }, shadows.card]}><View style={styles.inner}>{items.map((item) => <NavButton key={item.key} item={{...item,label:tx(item.label)}} selected={item.key === active} onPress={() => onSelect(item.key)} colors={colors} />)}</View></View>;
}

function NavButton({ item, selected, onPress, colors }: { item: NavItem; selected: boolean; onPress: () => void; colors: any }) {
  const progress = useRef(new Animated.Value(selected ? 1 : 0)).current;
  useEffect(() => { Animated.spring(progress, { toValue: selected ? 1 : 0, damping: 15, stiffness: 190, mass: .7, useNativeDriver: true }).start(); }, [selected, progress]);
  return <TouchableOpacity style={styles.item} onPress={onPress} activeOpacity={.82} accessibilityLabel={item.label} accessibilityRole="button" accessibilityState={{selected}}>
    <Animated.View style={[styles.iconWrap, { backgroundColor: selected ? colors.primary : "transparent", transform: [{ translateY: progress.interpolate({ inputRange: [0, 1], outputRange: [0, -3] }) }, { scale: progress.interpolate({ inputRange: [0, 1], outputRange: [1, 1.08] }) }] }]}><MaterialCommunityIcons name={selected ? item.activeIcon : item.icon} size={22} color={selected ? colors.primaryContrast : colors.textMuted} /></Animated.View>
    <Text style={[styles.label, { color: selected ? colors.primary : colors.textMuted }, selected && styles.activeLabel]}>{item.label}</Text>
  </TouchableOpacity>;
}

const styles = premiumStyles({
  wrap: { position: "absolute", width:'92%', maxWidth:560, alignSelf:'center', bottom: 16, borderRadius: 26, paddingVertical: 10, paddingHorizontal: 10, borderWidth: 1 },
  inner: { flexDirection: "row", justifyContent: "space-between" },
  item: { flex: 1, alignItems: "center", gap: 2 },
  iconWrap: { width: 48, height: 36, borderRadius: 13, alignItems: "center", justifyContent: "center" },
  label: { fontSize: 12, lineHeight: 16, fontWeight: "700" },
  activeLabel: { fontWeight: "900" },
});
