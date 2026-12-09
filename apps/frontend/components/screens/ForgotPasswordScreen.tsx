import { useTheme } from "@/context/ThemeContext";
import { useI18n } from "@/i18n";
import type { AppColors } from "@/theme/theme";
import { premiumStyles } from "@/theme/premium";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import { sendPasswordResetEmail } from "firebase/auth";
import React, { useEffect, useRef, useState } from "react";
import {
  ActivityIndicator,
  Animated,
  Easing,
  SafeAreaView,
  ScrollView,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";

import { getFirebaseAuth } from "../../lib/firebase";

type ForgotPasswordScreenProps = {
  onBackToLogin: () => void;
};

export function ForgotPasswordScreen({
  onBackToLogin,
}: ForgotPasswordScreenProps) {
  const { t } = useI18n();
  const { theme } = useTheme();
  const colors = theme.colors;
  const styles = createStyles(colors);

  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  const cardOpacity = useRef(new Animated.Value(0)).current;
  const cardOffset = useRef(new Animated.Value(12)).current;

  useEffect(() => {
    Animated.parallel([
      Animated.timing(cardOpacity, {
        toValue: 1,
        duration: 520,
        easing: Easing.bezier(0.16, 1, 0.3, 1),
        useNativeDriver: true,
      }),
      Animated.timing(cardOffset, {
        toValue: 0,
        duration: 520,
        easing: Easing.bezier(0.16, 1, 0.3, 1),
        useNativeDriver: true,
      }),
    ]).start();
  }, [cardOpacity, cardOffset]);

  const handleSendReset = async () => {
    const trimmedEmail = email.trim();
    setErrorMessage("");
    setSuccessMessage("");

    if (!trimmedEmail) {
      setErrorMessage(t("errEnterEmail"));
      return;
    }

    try {
      setLoading(true);
      await sendPasswordResetEmail(getFirebaseAuth(), trimmedEmail);
      setSuccessMessage(t("resetEmailSent"));
    } catch (error) {
      const code =
        typeof error === "object" && error && "code" in error
          ? String((error as { code?: string }).code)
          : "";
      if (code === "auth/invalid-email") {
        setErrorMessage(t("errInvalidEmail"));
      } else if (code === "auth/user-not-found") {
        setErrorMessage(t("errUserNotFound"));
      } else {
        setErrorMessage(
          error instanceof Error ? error.message : t("errResetFailed"),
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.backgroundGlowOne} />
      <View style={styles.backgroundGlowTwo} />
      <ScrollView
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
        keyboardShouldPersistTaps="handled"
      >
        <Animated.View
          style={{
            opacity: cardOpacity,
            transform: [{ translateY: cardOffset }],
          }}
        >
          <TouchableOpacity onPress={onBackToLogin} style={styles.backRow}>
            <MaterialCommunityIcons
              name="arrow-left"
              size={20}
              color={colors.textSecondary}
            />
            <Text style={styles.backText}>{t("back")}</Text>
          </TouchableOpacity>
        </Animated.View>

        <Animated.View
          style={[
            styles.iconWrap,
            {
              opacity: cardOpacity,
              transform: [{ translateY: cardOffset }],
            },
          ]}
        >
          <MaterialCommunityIcons
            name="lock-reset"
            size={36}
            color={colors.primary}
          />
        </Animated.View>

        <Animated.View
          style={{
            opacity: cardOpacity,
            transform: [{ translateY: cardOffset }],
          }}
        >
          <Text style={styles.title}>{t("resetPasswordTitle")}</Text>
          <Text style={styles.subtitle}>{t("resetPasswordSubtitle")}</Text>
        </Animated.View>

        <Animated.View
          style={[
            styles.formCard,
            {
              opacity: cardOpacity,
              transform: [{ translateY: cardOffset }],
            },
          ]}
        >
          {errorMessage ? (
            <View style={styles.errorBanner}>
              <MaterialCommunityIcons
                name="alert-circle-outline"
                size={18}
                color={colors.danger}
              />
              <Text style={styles.errorText}>{errorMessage}</Text>
            </View>
          ) : null}

          {successMessage ? (
            <View style={styles.successBanner}>
              <MaterialCommunityIcons
                name="check-circle-outline"
                size={18}
                color={colors.primary}
              />
              <Text style={styles.successText}>{successMessage}</Text>
            </View>
          ) : null}

          <View style={styles.inputGroup}>
            <MaterialCommunityIcons
              name="email-outline"
              size={20}
              color="#6B7280"
            />
            <TextInput
              placeholder={t("emailAddressPlaceholder")}
              placeholderTextColor={colors.textMuted}
              style={styles.input}
              value={email}
              onChangeText={setEmail}
              keyboardType="email-address"
              autoCapitalize="none"
              autoCorrect={false}
              editable={!loading}
            />
          </View>

          <TouchableOpacity
            activeOpacity={0.9}
            style={[styles.primaryButton, loading && styles.primaryButtonDisabled]}
            onPress={handleSendReset}
            disabled={loading}
          >
            {loading ? (
              <ActivityIndicator color={colors.primaryContrast} />
            ) : (
              <Text style={styles.primaryButtonText}>{t("sendResetLink")}</Text>
            )}
          </TouchableOpacity>

          <TouchableOpacity onPress={onBackToLogin} style={styles.backToLogin}>
            <Text style={styles.backToLoginText}>
              {t("rememberPasswordBack")}
            </Text>
          </TouchableOpacity>
        </Animated.View>
      </ScrollView>
    </SafeAreaView>
  );
}

const createStyles = (colors: AppColors) =>
  premiumStyles({
    container: {
      flex: 1,
      backgroundColor: colors.background,
    },
    backgroundGlowOne: {
      position: "absolute",
      width: 200,
      height: 200,
      borderRadius: 200,
      backgroundColor: colors.primarySoft,
      opacity: 0.35,
      top: -60,
      right: -60,
    },
    backgroundGlowTwo: {
      position: "absolute",
      width: 160,
      height: 160,
      borderRadius: 160,
      backgroundColor: colors.accentSoft,
      opacity: 0.28,
      bottom: -40,
      left: -60,
    },
    scrollContent: {
      flexGrow: 1,
      padding: 20,
      justifyContent: "center",
    },
    backRow: {
      flexDirection: "row",
      alignItems: "center",
      gap: 8,
      marginBottom: 18,
    },
    backText: {
      color: colors.textSecondary,
      fontWeight: "700",
    },
    iconWrap: {
      width: 86,
      height: 86,
      borderRadius: 43,
      backgroundColor: colors.primarySoft,
      alignItems: "center",
      justifyContent: "center",
      alignSelf: "center",
      marginBottom: 18,
    },
    title: {
      fontSize: 28,
      fontWeight: "800",
      color: colors.text,
      textAlign: "center",
    },
    subtitle: {
      marginTop: 10,
      textAlign: "center",
      color: colors.textSecondary,
      lineHeight: 22,
      marginBottom: 18,
    },
    formCard: {
      width: "100%",
      maxWidth: 520,
      alignSelf: "center",
      backgroundColor: colors.surface,
      borderRadius: 28,
      padding: 20,
      shadowColor: colors.text,
      shadowOpacity: 0.08,
      shadowRadius: 24,
      shadowOffset: { width: 0, height: 12 },
      elevation: 6,
    },
    errorBanner: {
      flexDirection: "row",
      alignItems: "center",
      gap: 8,
      backgroundColor: colors.dangerSoft,
      borderRadius: 14,
      padding: 12,
      marginBottom: 14,
    },
    errorText: {
      flex: 1,
      color: colors.danger,
      fontSize: 13,
      fontWeight: "600",
    },
    successBanner: {
      flexDirection: "row",
      alignItems: "center",
      gap: 8,
      backgroundColor: colors.primarySoft,
      borderRadius: 14,
      padding: 12,
      marginBottom: 14,
    },
    successText: {
      flex: 1,
      color: colors.primary,
      fontSize: 13,
      fontWeight: "600",
    },
    inputGroup: {
      flexDirection: "row",
      alignItems: "center",
      borderWidth: 1,
      borderColor: colors.border,
      borderRadius: 18,
      backgroundColor: colors.background,
      paddingHorizontal: 14,
      marginBottom: 16,
      minHeight: 56,
    },
    input: {
      flex: 1,
      fontSize: 15,
      color: colors.text,
      marginLeft: 10,
    },
    primaryButton: {
      backgroundColor: colors.primary,
      borderRadius: 18,
      minHeight: 54,
      alignItems: "center",
      justifyContent: "center",
    },
    primaryButtonDisabled: {
      opacity: 0.7,
    },
    primaryButtonText: {
      color: colors.primaryContrast,
      fontSize: 16,
      fontWeight: "800",
    },
    backToLogin: {
      marginTop: 16,
      alignItems: "center",
    },
    backToLoginText: {
      color: colors.primary,
      fontWeight: "700",
      fontSize: 14,
    },
  });
