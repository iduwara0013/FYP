import { premiumStyles } from "@/theme/premium";
import { useFormI18n } from "@/i18n/useFormI18n";
import { useI18n } from '@/i18n';
import { MaterialCommunityIcons } from "@expo/vector-icons";
import React from "react";
import { Text, TouchableOpacity, View } from "react-native";
import { useTheme } from "@/context/ThemeContext";

type Props = { title: string; subtitle?: string; onBack: () => void; icon?: keyof typeof MaterialCommunityIcons.glyphMap; action?: React.ReactNode };

export function ScreenHeader({ title, subtitle, onBack, icon, action }: Props) {
  const { tx } = useFormI18n();
  const {language}=useI18n();

  const { theme } = useTheme(); const { colors } = theme;
  return <View style={[styles.wrap,{backgroundColor:colors.surface,borderBottomColor:colors.border}]}>
    <TouchableOpacity accessibilityRole="button" accessibilityLabel={tx("Go back")} onPress={onBack} style={[styles.back,{backgroundColor:colors.surface,borderColor:colors.border}]}><MaterialCommunityIcons name="arrow-left" size={21} color={colors.text}/></TouchableOpacity>
    <View style={styles.copy}><View style={styles.brandRow}>{icon?<MaterialCommunityIcons name={icon} size={13} color={colors.primary}/>:null}<Text style={[styles.brand,{color:colors.primary}]}>{language==='si'?'ඇග්‍රිලංකා':'AGRILANKA'}</Text></View><Text style={[styles.title,{color:colors.text}]}>{title}</Text>{subtitle?<Text style={[styles.subtitle,{color:colors.textMuted}]}>{subtitle}</Text>:null}</View>{action}
  </View>;
}
const styles=premiumStyles({wrap:{minHeight:92,flexShrink:0,paddingHorizontal:20,paddingVertical:16,flexDirection:"row",alignItems:"center",gap:14,borderBottomWidth:1,zIndex:5},back:{width:44,flexShrink:0,height:44,borderRadius:16,borderWidth:1,alignItems:"center",justifyContent:"center"},copy:{flex:1,minWidth:0},brandRow:{flexDirection:'row',alignItems:'center',gap:6,marginBottom:3},brand:{fontSize:10,fontWeight:'700',letterSpacing:2},title:{fontSize:20,lineHeight:28,fontWeight:"800",letterSpacing:-0.5},subtitle:{fontSize:12,lineHeight:18,fontWeight:"500",marginTop:2}});
