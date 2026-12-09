import { useTheme } from "@/context/ThemeContext";
import { useI18n } from "@/i18n";
import type { AppColors } from "@/theme/theme";
import { premiumStyles } from "@/theme/premium";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import React, { useEffect, useRef, useState } from "react";
import {
  ActivityIndicator,
  Animated,
  Easing,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  TouchableWithoutFeedback,
  View,
} from "react-native";

import { createUserWithEmailAndPassword, updateProfile } from "firebase/auth";

import { getFirebaseAuth } from "../../lib/firebase";

type Role = "farmer" | "buyer";

type SignupDetails = {
  fullName: string;
  email: string;
  region: string;
};

type SignUpScreenProps = {
  onLogin: () => void;
  onSignUp: (role: Role, details: SignupDetails) => void;
};

export function SignUpScreen({ onLogin, onSignUp }: SignUpScreenProps) {
  const { t } = useI18n();
  const {theme}=useTheme(); const colors=theme.colors; const styles=createStyles(colors);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [region, setRegion] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [agreedToTerms, setAgreedToTerms] = useState(false);
  const [step, setStep] = useState<1 | 2>(1);
  const [selectedRole, setSelectedRole] = useState<Role | null>(null);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [nameFocused, setNameFocused] = useState(false);
  const [emailFocused, setEmailFocused] = useState(false);
  const [regionFocused, setRegionFocused] = useState(false);
  const [passwordFocused, setPasswordFocused] = useState(false);
  const [confirmFocused, setConfirmFocused] = useState(false);
  const stepOpacity = useRef(new Animated.Value(0)).current;
  const stepOffset = useRef(new Animated.Value(12)).current;
  const buttonScale = useRef(new Animated.Value(1)).current;

  useEffect(() => {
    stepOpacity.setValue(0);
    stepOffset.setValue(12);

    Animated.parallel([
      Animated.timing(stepOpacity, {
        toValue: 1,
        duration: 500,
        easing: Easing.bezier(0.16, 1, 0.3, 1),
        useNativeDriver: true,
      }),
      Animated.timing(stepOffset, {
        toValue: 0,
        duration: 500,
        easing: Easing.bezier(0.16, 1, 0.3, 1),
        useNativeDriver: true,
      }),
    ]).start();
  }, [step, stepOpacity, stepOffset]);

  const handlePressIn = () => {
    Animated.spring(buttonScale, {
      toValue: 0.97,
      useNativeDriver: true,
      speed: 40,
      bounciness: 0,
    }).start();
  };

  const handlePressOut = () => {
    Animated.spring(buttonScale, {
      toValue: 1,
      useNativeDriver: true,
      speed: 40,
      bounciness: 8,
    }).start();
  };

  const handleContinue = () => {
    setStep(2);
  };

  const handleCreateAccount = async () => {
    const trimmedEmail = email.trim();

    if (!selectedRole) {
      setErrorMessage(t("errSelectRole"));
      return;
    }

    if (!fullName.trim() || !trimmedEmail || !password.trim()) {
      setErrorMessage(t("errEnterSignupFields"));
      return;
    }

    if (password !== confirmPassword) {
      setErrorMessage(t("errPasswordsMismatch"));
      return;
    }

    if (!agreedToTerms) {
      setErrorMessage(t("errAcceptTerms"));
      return;
    }

    try {
      setLoading(true);
      setErrorMessage("");

      const credential = await createUserWithEmailAndPassword(
        getFirebaseAuth(),
        trimmedEmail,
        password,
      );

      await updateProfile(credential.user, {
        displayName: fullName.trim(),
      });

      onSignUp(selectedRole, {
        fullName: fullName.trim(),
        email: trimmedEmail,
        region: region.trim(),
      });
    } catch (error) {
      const code =
        typeof error === "object" && error && "code" in error
          ? String((error as { code?: string }).code)
          : "";

      if (code === "auth/email-already-in-use") {
        setErrorMessage(t("errEmailInUse"));
      } else if (code === "auth/invalid-email") {
        setErrorMessage(t("errInvalidEmail"));
      } else if (code === "auth/weak-password") {
        setErrorMessage(t("errWeakPassword"));
      } else {
        setErrorMessage(
          error instanceof Error ? error.message : t("errSignupFailed"),
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const fullNameValid = fullName.trim().length > 0;
  const emailValid = email.trim().length > 0;
  const passwordValid = password.trim().length > 0;
  const canContinue = selectedRole !== null;
  const canCreate =
    fullNameValid && emailValid && passwordValid && agreedToTerms && !loading;

  return (
    <SafeAreaView style={styles.container}>
      <LinearGradient
        colors={[colors.background, colors.primarySoft, colors.background]}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={StyleSheet.absoluteFill}
      />
      <View style={styles.backgroundLeafOne} />
      <View style={styles.backgroundLeafTwo} />
      <View style={styles.backgroundLeafThree} />

      <ScrollView
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
        keyboardShouldPersistTaps="handled"
      >
        {/* Step indicator */}
        <View style={styles.stepRow}>
          <View style={[styles.stepItem, step === 1 && styles.stepItemActive]}>
            <View style={[styles.stepDot, step >= 1 && styles.stepDotActive]}>
              <Text style={styles.stepDotText}>1</Text>
            </View>
            <Text
              style={[styles.stepLabel, step === 1 && styles.stepLabelActive]}
            >
              {t("stepRole")}
            </Text>
          </View>
          <View
            style={[styles.stepLine, step === 2 && styles.stepLineActive]}
          />
          <View style={[styles.stepItem, step === 2 && styles.stepItemActive]}>
            <View style={[styles.stepDot, step === 2 && styles.stepDotActive]}>
              {step === 2 ? (
                <MaterialCommunityIcons
                  name="check"
                  size={12}
                  color={colors.primaryContrast}
                />
              ) : (
                <Text style={styles.stepDotText}>2</Text>
              )}
            </View>
            <Text
              style={[styles.stepLabel, step === 2 && styles.stepLabelActive]}
            >
              {t("stepAccount")}
            </Text>
          </View>
        </View>

        {step === 1 ? (
          <>
            <Animated.View
              style={[
                styles.heroCard,
                {
                  opacity: stepOpacity,
                  transform: [{ translateY: stepOffset }],
                },
              ]}
            >
              <View style={styles.badge}>
                <MaterialCommunityIcons
                  name="account-plus-outline"
                  size={30}
                  color={colors.primary}
                />
              </View>
              <Text style={styles.title}>{t("chooseYourRole")}</Text>
              <Text style={styles.subtitle}>{t("chooseRoleSubtitle")}</Text>
            </Animated.View>

            <Animated.View
              style={[
                styles.formCard,
                {
                  opacity: stepOpacity,
                  transform: [{ translateY: stepOffset }],
                },
              ]}
            >
              <TouchableOpacity
                onPress={() => setSelectedRole("farmer")}
                style={[
                  styles.roleCard,
                  selectedRole === "farmer" && styles.roleCardActiveGreen,
                ]}
                accessibilityLabel="Select Farmer role"
              >
                <View style={[styles.roleIcon, styles.roleIconGreen]}>
                  <MaterialCommunityIcons
                    name="sprout"
                    size={24}
                    color={colors.primaryContrast}
                  />
                </View>
                <View style={styles.roleTextWrap}>
                  <Text style={styles.roleTitle}>{t("farmerRole")}</Text>
                  <Text style={styles.roleDescription}>{t("farmerSignupDesc")}</Text>
                </View>
                {selectedRole === "farmer" ? (
                  <View style={styles.checkCircle}>
                    <MaterialCommunityIcons
                      name="check"
                      size={14}
                      color={colors.primaryContrast}
                    />
                  </View>
                ) : null}
              </TouchableOpacity>

              <TouchableOpacity
                onPress={() => setSelectedRole("buyer")}
                style={[
                  styles.roleCard,
                  selectedRole === "buyer" && styles.roleCardActiveAmber,
                ]}
                accessibilityLabel="Select Buyer role"
              >
                <View style={[styles.roleIcon, styles.roleIconAmber]}>
                  <MaterialCommunityIcons
                    name="storefront-outline"
                    size={24}
                    color={colors.primaryContrast}
                  />
                </View>
                <View style={styles.roleTextWrap}>
                  <Text style={styles.roleTitle}>{t("buyer")}</Text>
                  <Text style={styles.roleDescription}>{t("buyerSignupDesc")}</Text>
                </View>
                {selectedRole === "buyer" ? (
                  <View style={[styles.checkCircle, styles.checkCircleAmber]}>
                    <MaterialCommunityIcons
                      name="check"
                      size={14}
                      color={colors.primaryContrast}
                    />
                  </View>
                ) : null}
              </TouchableOpacity>

              <Animated.View style={{ transform: [{ scale: buttonScale }] }}>
                <TouchableWithoutFeedback
                  onPressIn={handlePressIn}
                  onPressOut={handlePressOut}
                  onPress={handleContinue}
                  disabled={!canContinue}
                >
                  <LinearGradient
                    colors={
                      canContinue
                        ? [colors.primary, colors.primaryLight]
                        : [colors.textMuted, colors.textMuted]
                    }
                    start={{ x: 0, y: 0 }}
                    end={{ x: 1, y: 0 }}
                    style={[
                      styles.primaryButton,
                      !canContinue && styles.primaryButtonDisabled,
                    ]}
                  >
                    <Text style={styles.primaryButtonText}>{t("continueLabel")}</Text>
                    <MaterialCommunityIcons
                      name="arrow-right"
                      size={20}
                      color={colors.primaryContrast}
                    />
                  </LinearGradient>
                </TouchableWithoutFeedback>
              </Animated.View>

              <Text style={styles.footerText}>
                {t("alreadyHaveAccount")}{" "}
                <Text onPress={onLogin} style={styles.footerLink}>
                  {t("login")}
                </Text>
              </Text>
            </Animated.View>
          </>
        ) : (
          <>
            <Animated.View
              style={[
                styles.heroCard,
                {
                  opacity: stepOpacity,
                  transform: [{ translateY: stepOffset }],
                },
              ]}
            >
              <View style={styles.badge}>
                <MaterialCommunityIcons
                  name="account-plus-outline"
                  size={30}
                  color={colors.primary}
                />
              </View>
              <Text style={styles.title}>{t("createAccount")}</Text>
              <Text style={styles.subtitle}>
                {t("joinAsRolePrefix")}{" "}
                <Text style={styles.roleInline}>
                  {selectedRole === "farmer" ? t("farmerRole") : t("buyer")}
                </Text>{" "}
                {t("joinAsRoleSuffix")}
              </Text>
            </Animated.View>

            <Animated.View
              style={[
                styles.formCard,
                {
                  opacity: stepOpacity,
                  transform: [{ translateY: stepOffset }],
                },
              ]}
            >
              {errorMessage ? (
                <View style={styles.errorBanner}>
                  <MaterialCommunityIcons
                    name="alert-circle-outline"
                    size={18}
                    color="#DC2626"
                  />
                  <Text style={styles.errorText}>{errorMessage}</Text>
                </View>
              ) : null}

              <View style={styles.fieldGroup}>
                <Text style={styles.fieldLabel}>{t("fullName")}</Text>
                <View
                  style={[
                    styles.inputGroup,
                    nameFocused && styles.inputGroupFocused,
                  ]}
                >
                  <MaterialCommunityIcons
                    name="account-outline"
                    size={20}
                    color={nameFocused ? colors.primary : "#6B7280"}
                  />
                  <TextInput
                    placeholder="John Farmer"
                    placeholderTextColor={colors.textMuted}
                    value={fullName}
                    onChangeText={setFullName}
                    onFocus={() => setNameFocused(true)}
                    onBlur={() => setNameFocused(false)}
                    style={styles.input}
                    accessibilityLabel="Full name"
                  />
                </View>
              </View>

              <View style={styles.fieldGroup}>
                <Text style={styles.fieldLabel}>{t("email")}</Text>
                <View
                  style={[
                    styles.inputGroup,
                    emailFocused && styles.inputGroupFocused,
                  ]}
                >
                  <MaterialCommunityIcons
                    name="email-outline"
                    size={20}
                    color={emailFocused ? colors.primary : "#6B7280"}
                  />
                  <TextInput
                    placeholder="you@example.com"
                    placeholderTextColor={colors.textMuted}
                    value={email}
                    onChangeText={setEmail}
                    onFocus={() => setEmailFocused(true)}
                    onBlur={() => setEmailFocused(false)}
                    style={styles.input}
                    keyboardType="email-address"
                    autoCapitalize="none"
                    autoCorrect={false}
                    accessibilityLabel="Email address"
                  />
                </View>
              </View>

              <View style={styles.fieldGroup}>
                <Text style={styles.fieldLabel}>{t("password")}</Text>
                <View
                  style={[
                    styles.inputGroup,
                    passwordFocused && styles.inputGroupFocused,
                  ]}
                >
                  <MaterialCommunityIcons
                    name="lock-outline"
                    size={20}
                    color={passwordFocused ? colors.primary : "#6B7280"}
                  />
                  <TextInput
                    placeholder={t("createPasswordPlaceholder")}
                    placeholderTextColor={colors.textMuted}
                    value={password}
                    onChangeText={setPassword}
                    secureTextEntry={!showPassword}
                    onFocus={() => setPasswordFocused(true)}
                    onBlur={() => setPasswordFocused(false)}
                    style={[styles.input, styles.passwordInput]}
                    accessibilityLabel="Password"
                  />
                  <TouchableOpacity
                    onPress={() => setShowPassword((value) => !value)}
                    style={styles.iconButton}
                    accessibilityLabel={
                      showPassword ? "Hide password" : "Show password"
                    }
                  >
                    <MaterialCommunityIcons
                      name={showPassword ? "eye-off-outline" : "eye-outline"}
                      size={20}
                      color="#6B7280"
                    />
                  </TouchableOpacity>
                </View>
              </View>

              <View style={styles.fieldGroup}>
                <Text style={styles.fieldLabel}>{t("confirmPasswordLabel")}</Text>
                <View
                  style={[
                    styles.inputGroup,
                    confirmFocused && styles.inputGroupFocused,
                  ]}
                >
                  <MaterialCommunityIcons
                    name="lock-check-outline"
                    size={20}
                    color={confirmFocused ? colors.primary : "#6B7280"}
                  />
                  <TextInput
                    placeholder={t("reenterPasswordPlaceholder")}
                    placeholderTextColor={colors.textMuted}
                    value={confirmPassword}
                    onChangeText={setConfirmPassword}
                    secureTextEntry={!showConfirmPassword}
                    onFocus={() => setConfirmFocused(true)}
                    onBlur={() => setConfirmFocused(false)}
                    style={[styles.input, styles.passwordInput]}
                    accessibilityLabel="Confirm password"
                  />
                  <TouchableOpacity
                    onPress={() => setShowConfirmPassword((value) => !value)}
                    style={styles.iconButton}
                    accessibilityLabel={
                      showConfirmPassword ? "Hide password" : "Show password"
                    }
                  >
                    <MaterialCommunityIcons
                      name={
                        showConfirmPassword ? "eye-off-outline" : "eye-outline"
                      }
                      size={20}
                      color="#6B7280"
                    />
                  </TouchableOpacity>
                </View>
              </View>

              <View style={styles.fieldGroup}>
                <Text style={styles.fieldLabel}>{t("regionOrDistrict")}</Text>
                <View
                  style={[
                    styles.inputGroup,
                    regionFocused && styles.inputGroupFocused,
                  ]}
                >
                  <MaterialCommunityIcons
                    name="map-marker-outline"
                    size={20}
                    color={regionFocused ? colors.primary : "#6B7280"}
                  />
                  <TextInput
                    placeholder={t("regionExamplePlaceholder")}
                    placeholderTextColor={colors.textMuted}
                    value={region}
                    onChangeText={setRegion}
                    onFocus={() => setRegionFocused(true)}
                    onBlur={() => setRegionFocused(false)}
                    style={styles.input}
                    accessibilityLabel="Region or district"
                  />
                </View>
              </View>

              <View style={styles.termsRow}>
                <TouchableOpacity
                  onPress={() => setAgreedToTerms((value) => !value)}
                  style={[
                    styles.checkbox,
                    agreedToTerms && styles.checkboxActive,
                  ]}
                  accessibilityLabel={
                    agreedToTerms ? "Deselect terms" : "Accept terms"
                  }
                >
                  {agreedToTerms ? (
                    <MaterialCommunityIcons
                      name="check"
                      size={14}
                      color={colors.primaryContrast}
                    />
                  ) : null}
                </TouchableOpacity>
                <Text style={styles.termsText}>
                  {t("agreeTermsPrefix")}{" "}
                  <Text style={styles.termsLink}>{t("termsOfService")}</Text>{" "}
                  {t("andWord")}{" "}
                  <Text style={styles.termsLink}>{t("privacyPolicy")}</Text>
                </Text>
              </View>

              <Animated.View style={{ transform: [{ scale: buttonScale }] }}>
                <TouchableWithoutFeedback
                  onPressIn={handlePressIn}
                  onPressOut={handlePressOut}
                  onPress={handleCreateAccount}
                  disabled={!canCreate}
                >
                  <LinearGradient
                    colors={
                      canCreate
                        ? [colors.primary, colors.primaryLight]
                        : [colors.textMuted, colors.textMuted]
                    }
                    start={{ x: 0, y: 0 }}
                    end={{ x: 1, y: 0 }}
                    style={[
                      styles.primaryButton,
                      !canCreate && styles.primaryButtonDisabled,
                    ]}
                  >
                    {loading ? (
                      <ActivityIndicator color={colors.primaryContrast} />
                    ) : (
                      <>
                        <Text style={styles.primaryButtonText}>
                          {loading ? t("creatingAccount") : t("signUp")}
                        </Text>
                        <MaterialCommunityIcons
                          name="check-circle-outline"
                          size={20}
                          color={colors.primaryContrast}
                        />
                      </>
                    )}
                  </LinearGradient>
                </TouchableWithoutFeedback>
              </Animated.View>

              <TouchableOpacity
                onPress={() => setStep(1)}
                style={styles.backLink}
                accessibilityLabel="Back to role selection"
              >
                <MaterialCommunityIcons
                  name="chevron-left"
                  size={16}
                  color={colors.textSecondary}
                />
                <Text style={styles.backLinkText}>{t("backToRoleSelection")}</Text>
              </TouchableOpacity>
            </Animated.View>
          </>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const createStyles = (colors:AppColors) => premiumStyles({
  container: {
    flex: 1,
    backgroundColor: colors.background,
  },
  backgroundLeafOne: {
    position: "absolute",
    width: 200,
    height: 200,
    borderRadius: 200,
    backgroundColor: colors.primarySoft,
    opacity: 0.5,
    top: -60,
    right: -80,
  },
  backgroundLeafTwo: {
    position: "absolute",
    width: 180,
    height: 180,
    borderRadius: 180,
    backgroundColor: colors.accentSoft,
    opacity: 0.4,
    bottom: -60,
    left: -70,
  },
  backgroundLeafThree: {
    position: "absolute",
    width: 140,
    height: 140,
    borderRadius: 140,
    backgroundColor: colors.infoSoft,
    opacity: 0.4,
    top: "45%",
    left: -50,
  },
  scrollContent: {
    flexGrow: 1,
    padding: 20,
    justifyContent: "center",
  },
  stepRow: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 18,
    paddingHorizontal: 40,
  },
  stepItem: {
    alignItems: "center",
  },
  stepItemActive: {
    opacity: 1,
  },
  stepDot: {
    width: 30,
    height: 30,
    borderRadius: 15,
    backgroundColor: colors.border,
    alignItems: "center",
    justifyContent: "center",
  },
  stepDotActive: {
    backgroundColor: colors.primary,
  },
  stepDotText: {
    color: colors.primaryContrast,
    fontSize: 13,
    fontWeight: "800",
  },
  stepLabel: {
    marginTop: 4,
    fontSize: 10,
    fontWeight: "700",
    color: colors.textMuted,
  },
  stepLabelActive: {
    color: colors.primary,
  },
  stepLine: {
    flex: 1,
    height: 2,
    backgroundColor: colors.border,
    marginHorizontal: 8,
  },
  stepLineActive: {
    backgroundColor: colors.primary,
  },
  heroCard: {
    alignItems: "center",
    marginBottom: 18,
  },
  badge: {
    width: 84,
    height: 84,
    borderRadius: 42,
    backgroundColor: colors.primarySoft,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 16,
  },
  title: {
    fontSize: 28,
    fontWeight: "900",
    color: colors.text,
    textAlign: "center",
    letterSpacing: 0.2,
  },
  subtitle: {
    marginTop: 8,
    textAlign: "center",
    color: colors.textSecondary,
    lineHeight: 22,
  },
  errorBanner: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
    backgroundColor: colors.dangerSoft,
    borderRadius: 14,
    padding: 12,
    marginBottom: 14,
    borderWidth: 1,
    borderColor: colors.dangerSoft,
  },
  errorText: {
    color: colors.danger,
    fontWeight: "600",
    flex: 1,
    fontSize: 13,
  },
  formCard: {
    width:"100%", maxWidth:520, alignSelf:"center",
    backgroundColor: colors.surface,
    borderRadius: 28,
    padding: 24,
    shadowColor: colors.text,
    shadowOpacity: 0.08,
    shadowRadius: 24,
    shadowOffset: { width: 0, height: 12 },
    elevation: 6,
    borderWidth: 1,
    borderColor: colors.border,
  },
  roleCard: {
    flexDirection: "row",
    alignItems: "center",
    borderWidth: 1.5,
    borderColor: colors.border,
    borderRadius: 22,
    padding: 16,
    marginBottom: 14,
    backgroundColor: colors.surface,
  },
  roleCardActiveGreen: {
    borderColor: colors.primary,
    backgroundColor: colors.primarySoft,
  },
  roleCardActiveAmber: {
    borderColor: colors.accent,
    backgroundColor: colors.accentSoft,
  },
  roleIcon: {
    width: 52,
    height: 52,
    borderRadius: 18,
    alignItems: "center",
    justifyContent: "center",
    marginRight: 14,
  },
  roleIconGreen: {
    backgroundColor: colors.primary,
  },
  roleIconAmber: {
    backgroundColor: colors.accent,
  },
  roleTextWrap: {
    flex: 1,
  },
  roleTitle: {
    fontSize: 16,
    fontWeight: "800",
    color: colors.text,
    marginBottom: 4,
  },
  roleDescription: {
    color: colors.textSecondary,
    lineHeight: 19,
    fontSize: 12,
  },
  checkCircle: {
    width: 26,
    height: 26,
    borderRadius: 13,
    backgroundColor: colors.primary,
    alignItems: "center",
    justifyContent: "center",
  },
  checkCircleAmber: {
    backgroundColor: colors.accent,
  },
  fieldGroup: {
    marginBottom: 14,
  },
  fieldLabel: {
    fontSize: 12,
    fontWeight: "700",
    color: colors.textSecondary,
    marginBottom: 6,
  },
  inputGroup: {
    flexDirection: "row",
    alignItems: "center",
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 18,
    backgroundColor: colors.background,
    paddingHorizontal: 14,
    minHeight: 56,
    gap: 10,
  },
  inputGroupFocused: {
    borderColor: colors.primary,
    backgroundColor: colors.surface,
    shadowColor: colors.primary,
    shadowOpacity: 0.1,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 4 },
    elevation: 2,
  },
  input: {
    flex: 1,
    fontSize: 15,
    color: colors.text,
  },
  passwordInput: {
    paddingRight: 4,
  },
  iconButton: {
    padding: 4,
  },
  termsRow: {
    flexDirection: "row",
    alignItems: "flex-start",
    gap: 10,
    marginTop: 4,
    marginBottom: 18,
  },
  checkbox: {
    width: 22,
    height: 22,
    borderRadius: 6,
    borderWidth: 1.5,
    borderColor: colors.borderStrong,
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
    marginTop: 1,
  },
  checkboxActive: {
    backgroundColor: colors.primary,
    borderColor: colors.primary,
  },
  termsText: {
    flex: 1,
    color: colors.textSecondary,
    lineHeight: 20,
    fontSize: 12,
  },
  termsLink: {
    color: colors.primary,
    fontWeight: "700",
  },
  primaryButton: {
    height: 56,
    borderRadius: 18,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 8,
    shadowColor: colors.primary,
    shadowOpacity: 0.25,
    shadowRadius: 16,
    shadowOffset: { width: 0, height: 10 },
    elevation: 5,
  },
  primaryButtonDisabled: {
    shadowOpacity: 0.1,
  },
  primaryButtonText: {
    color: colors.primaryContrast,
    fontSize: 16,
    fontWeight: "800",
  },
  footerText: {
    marginTop: 16,
    textAlign: "center",
    color: colors.textSecondary,
    fontSize: 13,
  },
  footerLink: {
    color: colors.primary,
    fontWeight: "800",
  },
  roleInline: {
    fontWeight: "800",
    color: colors.text,
    textTransform: "capitalize",
  },
  backLink: {
    marginTop: 14,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 4,
  },
  backLinkText: {
    textAlign: "center",
    color: colors.textSecondary,
    fontWeight: "700",
  },
});
