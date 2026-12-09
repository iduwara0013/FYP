import { Platform, StyleSheet, type TextStyle, type ViewStyle } from 'react-native';

/** Shared visual treatment for native and web; layout and feature behavior stay in each screen. */
export const premiumFont = Platform.OS === 'web'
  ? 'ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
  : Platform.OS === 'ios' ? 'System' : 'sans-serif';

function shadowColor(color: string, opacity: number): string {
  if (/^#[0-9a-f]{6}$/i.test(color)) {
    const rgb = [1, 3, 5].map(offset => parseInt(color.slice(offset, offset + 2), 16));
    return `rgba(${rgb.join(',')},${opacity})`;
  }
  return `rgba(24,52,39,${opacity})`;
}

export function premiumShadow(strong = false, dark = false): ViewStyle {
  if (Platform.OS === 'web') return {
    boxShadow: strong
      ? `0 16px 40px -16px rgba(12,35,26,${dark ? .5 : .18}), 0 2px 6px rgba(12,35,26,.04)`
      : `0 6px 22px -10px rgba(12,35,26,${dark ? .35 : .12})`,
  };
  return { shadowColor: '#102E23', shadowOffset: { width: 0, height: strong ? 8 : 4 }, shadowRadius: strong ? 20 : 12, shadowOpacity: dark ? .3 : .09, elevation: strong ? 4 : 2 };
}

export function premiumStyles<T extends StyleSheet.NamedStyles<T> | StyleSheet.NamedStyles<any>>(styles: T & StyleSheet.NamedStyles<any>): T {
  const result: Record<string, ViewStyle & TextStyle> = {};
  for (const [name, original] of Object.entries(styles)) {
    const style = { ...original } as ViewStyle & TextStyle;
    if (style.fontSize != null) {
      style.fontFamily ??= premiumFont;
      if (style.fontWeight === '900') style.fontWeight = '800';
      if (style.fontSize >= 22) style.letterSpacing ??= -.6;
      if (style.fontSize < 12) style.fontSize = 12;
      style.lineHeight = Math.max(style.lineHeight ?? 0, Math.ceil(style.fontSize * 1.4));
    }
    if (/card|panel|formBox|tool$/i.test(name) && typeof style.borderRadius === 'number' && style.borderRadius < 40) {
      style.borderRadius = Math.max(style.borderRadius, 22);
      if (typeof style.padding === 'number') style.padding = Math.max(style.padding, 18);
      if (style.boxShadow == null && style.shadowOpacity == null && Platform.OS === 'web') {
        const shadow = premiumShadow().boxShadow;
        if (typeof shadow === 'string') style.boxShadow = shadow;
      }
    }
    if (/inputGroup|field$|primaryButton|confirmBtn|saveButton|submitButton/i.test(name) && style.borderRadius !== 999) {
      style.borderRadius = 16;
      if (typeof style.minHeight === 'number') style.minHeight = Math.max(style.minHeight, 52);
    }
    if (Platform.OS === 'web' && style.shadowOpacity != null) {
      const offset = style.shadowOffset ?? { width: 0, height: 6 };
      style.boxShadow = `${offset.width}px ${offset.height}px ${Math.max(12, style.shadowRadius ?? 18)}px -6px ${shadowColor(typeof style.shadowColor === 'string' ? style.shadowColor : '#143D2C', typeof style.shadowOpacity === 'number' ? style.shadowOpacity : .1)}`;
      delete style.shadowColor; delete style.shadowOffset; delete style.shadowRadius; delete style.shadowOpacity; delete style.elevation;
    }
    result[name] = style;
  }
  return StyleSheet.create(result) as T;
}
