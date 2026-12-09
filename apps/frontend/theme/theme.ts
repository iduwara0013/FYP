import type { ViewStyle } from "react-native";
import { premiumShadow } from "./premium";
/**
 * Smart Crop Forecasting — Centralized Theme System
 * Light/dark palettes, spacing, radius, typography, shadows.
 */

export type ThemeMode = "light" | "dark" | "system";

export type AppColors = {
  background: string;
  backgroundAlt: string;
  surface: string;
  surfaceSecondary: string;
  text: string;
  textSecondary: string;
  textMuted: string;
  textInverted: string;
  primary: string;
  primaryDark: string;
  primaryLight: string;
  primarySoft: string;
  primaryContrast: string;
  secondary: string;
  secondarySoft: string;
  accent: string;
  accentSoft: string;
  ai: string;
  aiSoft: string;
  crop: string;
  cropSoft: string;
  yield: string;
  revenue: string;
  risk: string;
  riskSoft: string;
  competition: string;
  competitionSoft: string;
  demand: string;
  demandSoft: string;
  supply: string;
  supplySoft: string;
  border: string;
  borderStrong: string;
  success: string;
  successSoft: string;
  danger: string;
  dangerSoft: string;
  warning: string;
  warningSoft: string;
  info: string;
  infoSoft: string;
  weather: string;
  weatherSoft: string;
  market: string;
  marketSoft: string;
  prediction: string;
  predictionSoft: string;
  tips: string;
  tipsSoft: string;
  news: string;
  newsSoft: string;
  marketUp: string;
  marketUpSoft: string;
  marketDown: string;
  marketDownSoft: string;
  marketFlat: string;
  marketFlatSoft: string;
  weatherGood: string;
  weatherGoodSoft: string;
  weatherWarning: string;
  weatherDanger: string;
  recommendation: string;
  recommendationSoft: string;
  aiBackground: string;
  positive: string;
  negative: string;
  neutral: string;
  white: string;
  black: string;
  overlay: string;
  overlayStrong: string;
  shadow: string;
  shadowOpacity: number;
  shadowOpacityStrong: number;
};

export const lightColors: AppColors = {
  background: "#F6F5F0",
  backgroundAlt: "#EFEEE7",
  surface: "#FFFFFF",
  surfaceSecondary: "#F0F3EC",
  text: "#172D25",
  textSecondary: "#52665C",
  textMuted: "#6D7E73",
  textInverted: "#FFFFFF",
  primary: "#1B5A42",
  primaryDark: "#123F30",
  primaryLight: "#408561",
  primarySoft: "#E5F0E5",
  primaryContrast: "#FFFFFF",
  secondary: "#77613F",
  secondarySoft: "#F1EBDF",
  accent: "#AE7930",
  accentSoft: "#F8EEDB",
  ai: "#626B82",
  aiSoft: "#ECEEF4",
  crop: "#34805B",
  cropSoft: "#E4F1E8",
  yield: "#34805B",
  revenue: "#1B5A42",
  risk: "#AE7930",
  riskSoft: "#F8EEDB",
  competition: "#626B82",
  competitionSoft: "#ECEEF4",
  demand: "#3E718C",
  demandSoft: "#E8F0F4",
  supply: "#4B7F83",
  supplySoft: "#E7F0EE",
  border: "#E0E5DA",
  borderStrong: "#A9B8AB",
  success: "#34805B",
  successSoft: "#E4F1E8",
  danger: "#BD4F48",
  dangerSoft: "#FBECE8",
  warning: "#A76D24",
  warningSoft: "#F8EEDB",
  info: "#3E718C",
  infoSoft: "#E8F0F4",
  weather: "#3E718C",
  weatherSoft: "#E8F0F4",
  market: "#AE7930",
  marketSoft: "#F8EEDB",
  prediction: "#626B82",
  predictionSoft: "#ECEEF4",
  tips: "#1B5A42",
  tipsSoft: "#E5F0E5",
  news: "#77613F",
  newsSoft: "#F1EBDF",
  marketUp: "#34805B",
  marketUpSoft: "#E4F1E8",
  marketDown: "#BD4F48",
  marketDownSoft: "#FBECE8",
  marketFlat: "#6D7E73",
  marketFlatSoft: "#EFEEE7",
  weatherGood: "#34805B",
  weatherGoodSoft: "#E4F1E8",
  weatherWarning: "#A76D24",
  weatherDanger: "#BD4F48",
  recommendation: "#1B5A42",
  recommendationSoft: "#E5F0E5",
  aiBackground: "#F1F2ED",
  positive: "#34805B",
  negative: "#BD4F48",
  neutral: "#6D7E73",
  white: "#FFFFFF",
  black: "#000000",
  overlay: "rgba(8, 27, 25, 0.48)",
  overlayStrong: "rgba(15, 118, 110, 0.16)",
  shadow: "#123D39",
  shadowOpacity: 0.09,
  shadowOpacityStrong: 0.16,
};

export const darkColors: AppColors = {
  background: "#0B1712",
  backgroundAlt: "#112219",
  surface: "#162A20",
  surfaceSecondary: "#20372B",
  text: "#F1F5EC",
  textSecondary: "#C0D0C0",
  textMuted: "#8FA58F",
  textInverted: "#FFFFFF",
  primary: "#9CD5AF",
  primaryDark: "#1B5A42",
  primaryLight: "#B9E1C4",
  primarySoft: "rgba(156, 213, 175, 0.12)",
  primaryContrast: "#05201D",
  secondary: "#D5BD8C",
  secondarySoft: "rgba(213, 189, 140, 0.12)",
  accent: "#DBB56E",
  accentSoft: "rgba(219, 181, 110, 0.12)",
  ai: "#B8BDD4",
  aiSoft: "rgba(184, 189, 212, 0.12)",
  crop: "#65C486",
  cropSoft: "rgba(101, 196, 134, 0.16)",
  yield: "#65C486",
  revenue: "#69B6A0",
  risk: "#E1A75C",
  riskSoft: "rgba(225, 167, 92, 0.17)",
  competition: "#AAA3EC",
  competitionSoft: "rgba(170, 163, 236, 0.16)",
  demand: "#73B8E6",
  demandSoft: "rgba(115, 184, 230, 0.16)",
  supply: "#69B6A0",
  supplySoft: "rgba(105, 182, 160, 0.16)",
  border: "#30473A",
  borderStrong: "#5B7966",
  success: "#65C486",
  successSoft: "rgba(101, 196, 134, 0.16)",
  danger: "#F08080",
  dangerSoft: "rgba(240, 128, 128, 0.16)",
  warning: "#E1A75C",
  warningSoft: "rgba(225, 167, 92, 0.17)",
  info: "#73B8E6",
  infoSoft: "rgba(115, 184, 230, 0.16)",
  weather: "#73B8E6",
  weatherSoft: "rgba(115, 184, 230, 0.16)",
  market: "#E1A75C",
  marketSoft: "rgba(225, 167, 92, 0.17)",
  prediction: "#65C486",
  predictionSoft: "rgba(101, 196, 134, 0.16)",
  tips: "#69B6A0",
  tipsSoft: "rgba(105, 182, 160, 0.16)",
  news: "#AAA3EC",
  newsSoft: "rgba(170, 163, 236, 0.16)",
  marketUp: "#65C486",
  marketUpSoft: "rgba(101, 196, 134, 0.16)",
  marketDown: "#F08080",
  marketDownSoft: "rgba(240, 128, 128, 0.16)",
  marketFlat: "#91A596",
  marketFlatSoft: "rgba(145, 165, 150, 0.15)",
  weatherGood: "#65C486",
  weatherGoodSoft: "rgba(101, 196, 134, 0.16)",
  weatherWarning: "#E1A75C",
  weatherDanger: "#F08080",
  recommendation: "#65C486",
  recommendationSoft: "rgba(101, 196, 134, 0.16)",
  aiBackground: "#202D27",
  positive: "#65C486",
  negative: "#F08080",
  neutral: "#91A596",
  white: "#FFFFFF",
  black: "#000000",
  overlay: "rgba(0, 0, 0, 0.72)",
  overlayStrong: "rgba(0, 0, 0, 0.42)",
  shadow: "#000000",
  shadowOpacity: 0.34,
  shadowOpacityStrong: 0.5,
};

export const spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  xxxl: 32,
  huge: 40,
  giant: 48,
} as const;
export type Spacing = typeof spacing;

export const radius = { sm: 12, md: 16, lg: 22, xl: 28, pill: 999 } as const;
export type Radius = typeof radius;

export type FontWeight = "900" | "800" | "700" | "600" | "500" | "400";
export type TextStyle = {
  fontSize: number;
  fontWeight?: FontWeight;
  lineHeight?: number;
};

export type Typography = {
  displayLarge: TextStyle;
  displayMedium: TextStyle;
  headlineLarge: TextStyle;
  headlineMedium: TextStyle;
  titleLarge: TextStyle;
  titleMedium: TextStyle;
  bodyLarge: TextStyle;
  bodyMedium: TextStyle;
  bodySmall: TextStyle;
  labelLarge: TextStyle;
  labelMedium: TextStyle;
  caption: TextStyle;
  title: TextStyle;
  heading: TextStyle;
  subheading: TextStyle;
  body: TextStyle;
  small: TextStyle;
};

export function createTypography(_colors: AppColors): Typography {
  return {
    displayLarge: { fontSize: 36, fontWeight: "900", lineHeight: 44 },
    displayMedium: { fontSize: 30, fontWeight: "900", lineHeight: 38 },
    headlineLarge: { fontSize: 25, fontWeight: "800", lineHeight: 32 },
    headlineMedium: { fontSize: 21, fontWeight: "800", lineHeight: 28 },
    titleLarge: { fontSize: 19, fontWeight: "700", lineHeight: 26 },
    titleMedium: { fontSize: 17, fontWeight: "700", lineHeight: 24 },
    bodyLarge: { fontSize: 16, fontWeight: "400", lineHeight: 24 },
    bodyMedium: { fontSize: 15, lineHeight: 22 },
    bodySmall: { fontSize: 14, lineHeight: 20 },
    labelLarge: { fontSize: 15, fontWeight: "600", lineHeight: 20 },
    labelMedium: { fontSize: 13, fontWeight: "600", lineHeight: 18 },
    caption: { fontSize: 12, fontWeight: "500", lineHeight: 17 },
    title: { fontSize: 30, fontWeight: "900", lineHeight: 38 },
    heading: { fontSize: 21, fontWeight: "800", lineHeight: 28 },
    subheading: { fontSize: 17, fontWeight: "700", lineHeight: 24 },
    body: { fontSize: 15, lineHeight: 22 },
    small: { fontSize: 12, lineHeight: 17 },
  };
}

export type Shadows = { card: ViewStyle; soft: ViewStyle };

export function createShadows(colors: AppColors): Shadows {
  return { card: premiumShadow(true, colors === darkColors), soft: premiumShadow(false, colors === darkColors) };
}

export type AppTheme = {
  mode: ThemeMode;
  isDark: boolean;
  colors: AppColors;
  spacing: Spacing;
  radius: Radius;
  typography: Typography;
  shadows: Shadows;
};

export function createTheme(
  mode: ThemeMode,
  isDark: boolean,
  colors: AppColors,
): AppTheme {
  return {
    mode,
    isDark,
    colors,
    spacing,
    radius,
    typography: createTypography(colors),
    shadows: createShadows(colors),
  };
}

export const lightTheme = createTheme("light", false, lightColors);
export const darkTheme = createTheme("dark", true, darkColors);

export const THEME_STORAGE_KEY = "@smart_crop_theme_mode";

/** Shared design tokens reused across feature modules. */
export const tokens = {
  buttonHeight: 48,
  cardPadding: 16,
  iconSize: { sm: 18, md: 22, lg: 28, xl: 36 },
} as const;
