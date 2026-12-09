import React, { useCallback, useEffect, useRef, useState } from "react";
import { Animated, Easing, View } from "react-native";
import { SafeAreaProvider, initialWindowMetrics } from "react-native-safe-area-context";

import { AgenticRecommendationScreen } from "@/components/screens/AgenticRecommendationScreen";
import { BuyerHomeScreen } from "@/components/screens/BuyerHomeScreen";
import { BuyerOfflineScreen } from "@/components/screens/BuyerOfflineScreen";
import { BuyersScreen } from "@/components/screens/BuyersScreen";
import { ForgotPasswordScreen } from "@/components/screens/ForgotPasswordScreen";
import { FarmToolkitScreen } from "@/components/screens/FarmToolkitScreen";
import { HomeScreen } from "@/components/screens/HomeScreen";
import { LoadingScreen } from "@/components/screens/LoadingScreen";
import { LoginScreen } from "@/components/screens/LoginScreen";
import { MarketPricesScreen } from "@/components/screens/MarketPricesScreen";
import { NotificationScreen } from "@/components/screens/NotificationScreen";
import { ProfileCompletionScreen } from "@/components/screens/ProfileCompletionScreen";
import { ProfileViewScreen } from "@/components/screens/ProfileViewScreen";
import { SettingsScreen } from "@/components/screens/SettingsScreen";
import { SignUpScreen } from "@/components/screens/SignUpScreen";
import { WeatherScreen } from "@/components/screens/WeatherScreen";
import { YieldPredictionScreen } from "@/components/screens/YieldPredictionScreen";
import {
  ProfileData,
  Role,
  SignupDetails,
} from "@/components/screens/profile-types";
import { ThemeProvider, useTheme } from "@/context/ThemeContext";
import { useNotifications } from "@/hooks/useNotifications";
import { I18nProvider } from "@/i18n";
import { getProfileByEmail } from "@/lib/spring-api";
import { buildCropPlan } from "@/lib/cropPlanBuilder";
import { SmartCultivationPlanScreen } from "@/components/screens/SmartCultivationPlanScreen";
import { savedPlanDraft, restorePlanReminders, cancelFarmerPlanReminders } from '@/lib/cultivationService';
import { getCropPlansForFarmer, type SavedCropPlan } from '@/lib/spring-api';
import { GrowingPlansScreen } from "@/components/screens/GrowingPlansScreen";
import { TradeHubScreen } from "@/components/screens/TradeHubScreen";
import { TradeDealScreen } from "@/components/screens/TradeDealScreen";
import type { CropPlanDraft, CropOption } from "@/lib/plan-types";
import type { TradeConversation } from "@/lib/trade-api";

type Screen =
  | "loading"
  | "login"
  | "forgot-password"
  | "signup"
  | "profile"
  | "profile-view"
  | "market-prices"
  | "weather"
  | "yield-prediction"
    | "agentic-recommendation"
  | "crop-plan"
  | "growing-plans"
  | "farm-tools"
  | "buyer-offline"
  | "trade-hub"
  | "trade-deal"
  | "buyers"
  | "notifications"
  | "settings"
  | "home";

function AppContent() {
  const { theme } = useTheme();
  const [currentScreen, setCurrentScreen] = useState<Screen>("loading");
  const [userRole, setUserRole] = useState<Role | null>(null);
  const [signupDetails, setSignupDetails] = useState<SignupDetails | null>(
    null,
  );
    const [profileData, setProfileData] = useState<ProfileData | null>(null);
  const [cropPlan, setCropPlan] = useState<CropPlanDraft | null>(null);
  const [planActivity, setPlanActivity] = useState<string | undefined>();
  const [planBack, setPlanBack] = useState<Screen>('home');
  const openSavedPlan = useCallback((plan: SavedCropPlan, activity?: string) => {
    setCropPlan(savedPlanDraft(plan)); setPlanActivity(activity); setPlanBack('growing-plans'); setCurrentScreen('crop-plan');
  }, []);
  const openPlanLink = useCallback((link: string) => {
    if (!profileData?.id || !link.startsWith('smartcrop://crop-plan/')) return false;
    const [planPart, query] = link.slice('smartcrop://crop-plan/'.length).split('?');
    void getCropPlansForFarmer(profileData.id).then(plans => {
      const selected = plans.find(plan => plan.id === decodeURIComponent(planPart));
      if(selected && selected.status !== 'cancelled') openSavedPlan(selected, new URLSearchParams(query).get('activity') ?? undefined);
      else setCurrentScreen('growing-plans');
    }).catch(() => setCurrentScreen('growing-plans'));
    return true;
  }, [profileData?.id, openSavedPlan]);
  useEffect(() => { if(profileData?.role === 'farmer' && profileData.id) void restorePlanReminders(profileData.id).catch(() => {}); }, [profileData?.id, profileData?.role]);
  const [tradeConversation, setTradeConversation] = useState<TradeConversation | null>(null);
  const screenOpacity = useRef(new Animated.Value(1)).current;
  const screenOffset = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    screenOpacity.setValue(0);
    screenOffset.setValue(12);
    Animated.parallel([
      Animated.timing(screenOpacity, { toValue: 1, duration: 260, easing: Easing.out(Easing.cubic), useNativeDriver: true }),
      Animated.spring(screenOffset, { toValue: 0, damping: 18, stiffness: 180, mass: .75, useNativeDriver: true }),
    ]).start();
  }, [currentScreen, screenOffset, screenOpacity]);

  // Wire up the notification system (push permission, background checks,
  // deep-link handling, live unread count).
  const { unreadCount } = useNotifications({
    profile: profileData,
    onDeepLink: (deepLink) => {
      if(openPlanLink(deepLink)) return;
      if (deepLink === "smartcrop://weather") setCurrentScreen("weather");
      else if (deepLink === "smartcrop://market-prices")
        setCurrentScreen("market-prices");
      else if (deepLink === "smartcrop://yield-prediction")
        setCurrentScreen("yield-prediction");
      else if (deepLink === "smartcrop://trade-hub")
        setCurrentScreen("trade-hub");
      else if (deepLink === "smartcrop://home") setCurrentScreen("home");
    },
    enabled: !!profileData,
  });

  useEffect(() => {
    const timer = setTimeout(() => setCurrentScreen("login"), 2400);
    return () => clearTimeout(timer);
  }, []);

  const handleSignUp = (role: Role, details: SignupDetails) => {
    setUserRole(role);
    setSignupDetails(details);
    setProfileData(null);
    setCurrentScreen("profile");
  };

  const handleLogin = async (email: string) => {
    const profile = await getProfileByEmail(email);
    setProfileData(profile);
    setCurrentScreen("home");
  };

    const handleLogout = () => {
    if(profileData?.id) void cancelFarmerPlanReminders(profileData.id).catch(() => {});
    setProfileData(null);
    setUserRole(null);
    setSignupDetails(null);
    setCurrentScreen("login");
  };

  const handleViewPlan = useCallback(
    (option: CropOption, context?: { season: 'Yala'|'Maha'; year:number; landArea:number; district:string; hasIrrigation:boolean }) => {
      const month = new Date().getMonth() + 1;
      const season: "Yala" | "Maha" = [10, 11, 12, 1, 2, 3].includes(month)
        ? "Maha"
        : "Yala";
      const year = new Date().getFullYear();
      const landArea =
        profileData?.role === "farmer" && profileData?.totalLandArea
          ? profileData.totalLandArea
          : 1.0;
      const hasIrrigation =
        profileData?.role === "farmer"
          ? profileData?.hasIrrigation ?? true
          : true;
      setCropPlan(
        {...buildCropPlan(option, profileData, context?.season ?? season, context?.year ?? year, context?.landArea ?? landArea, context?.hasIrrigation ?? hasIrrigation), location: context?.district ?? profileData?.region ?? 'Kandy'},
      );
      setPlanActivity(undefined); setPlanBack('agentic-recommendation');
      setCurrentScreen("crop-plan");
    },
    [profileData],
  );

  return (
    <Animated.View style={{ flex: 1, width: '100%', maxWidth: 1280, alignSelf: 'center', backgroundColor: theme.colors.background, opacity: screenOpacity, transform: [{ translateY: screenOffset }] }}>
      {currentScreen === "loading" && (
        <LoadingScreen onLoadComplete={() => setCurrentScreen("login")} />
      )}

      {currentScreen === "login" && (
        <LoginScreen
          onForgotPassword={() => setCurrentScreen("forgot-password")}
          onSignUp={() => setCurrentScreen("signup")}
          onLogin={handleLogin}
        />
      )}

      {currentScreen === "forgot-password" && (
        <ForgotPasswordScreen onBackToLogin={() => setCurrentScreen("login")} />
      )}

      {currentScreen === "signup" && (
        <SignUpScreen
          onLogin={() => setCurrentScreen("login")}
          onSignUp={handleSignUp}
        />
      )}

      {currentScreen === "profile" && userRole && (
        <ProfileCompletionScreen
          role={userRole}
          initialValues={signupDetails}
          onComplete={(profile) => {
            setProfileData(profile);
            setCurrentScreen("home");
          }}
        />
      )}

      {currentScreen === "profile-view" && profileData && (
        <ProfileViewScreen
          profile={profileData}
          onBackToHome={() => setCurrentScreen("home")}
          onProfileUpdated={setProfileData}
        />
      )}

      {currentScreen === "settings" && (
        <SettingsScreen
          profile={profileData}
          onBackToHome={() => setCurrentScreen("home")}
          onEditProfile={() =>
            setCurrentScreen(profileData ? "profile-view" : "profile")
          }
          onViewProfile={() =>
            setCurrentScreen(profileData ? "profile-view" : "profile")
          }
          onLogout={handleLogout}
        />
      )}

      {currentScreen === "home" &&
        profileData &&
        (profileData.role === "buyer" ? (
          <BuyerHomeScreen
            profile={profileData}
            onMarketPrices={() => setCurrentScreen("market-prices")}
            onWeatherUpdate={() => setCurrentScreen("weather")}
            onBrowsePeople={() => setCurrentScreen("buyers")}
            onProfile={() =>
              setCurrentScreen(profileData ? "profile-view" : "profile")
            }
            onNotifications={() => setCurrentScreen("notifications")}
            onSettings={() => setCurrentScreen("settings")}
            onOfflineWorkspace={() => setCurrentScreen("buyer-offline")}
            onTradeHub={() => setCurrentScreen("trade-hub")}
            unreadNotifications={unreadCount}
          />
        ) : (
          <HomeScreen
            onOpenCropPlan={openSavedPlan}
            profile={profileData}
            onMarketPrices={() => setCurrentScreen("market-prices")}
            onWeatherUpdate={() => setCurrentScreen("weather")}
            onBuyers={() => setCurrentScreen("buyers")}
            onYieldPrediction={() => setCurrentScreen("yield-prediction")}
                        onCropRecommendation={() =>
              setCurrentScreen("agentic-recommendation")
            }
            onGrowingPlan={() => setCurrentScreen("growing-plans")}
            onFarmTools={() => setCurrentScreen("farm-tools")}
            onTradeHub={() => setCurrentScreen("trade-hub")}
            onProfile={() =>
              setCurrentScreen(profileData ? "profile-view" : "profile")
            }
            onNotifications={() => setCurrentScreen("notifications")}
            onSettings={() => setCurrentScreen("settings")}
            unreadNotifications={unreadCount}
          />
        ))}

      {currentScreen === "weather" && (
        <WeatherScreen
          region={profileData?.region?.trim() || "Kandy"}
          onBackToHome={() => setCurrentScreen("home")}
        />
      )}

      {currentScreen === "yield-prediction" && (
        <YieldPredictionScreen
          profile={profileData}
          onBackToHome={() => setCurrentScreen("home")}
        />
      )}

      {currentScreen === "agentic-recommendation" && (
                <AgenticRecommendationScreen
          profile={profileData}
          onBackToHome={() => setCurrentScreen("home")}
          onViewPlan={handleViewPlan}
        />
      )}

      {currentScreen === "crop-plan" && cropPlan && (
        <SmartCultivationPlanScreen
          key={`${cropPlan.id}:${planActivity ?? ''}`}
          profile={profileData}
          plan={cropPlan}
          initialActivityId={planActivity}
          onBack={() => {
            setCropPlan(null);
            setCurrentScreen(planBack);
          }}
        />
      )}

      {currentScreen === "growing-plans" && (
        <GrowingPlansScreen
          onOpenPlan={openSavedPlan}
          profile={profileData}
          onBack={() => setCurrentScreen("home")}
        />
      )}

      {currentScreen === "farm-tools" && (
        <FarmToolkitScreen onBack={() => setCurrentScreen("home")} />
      )}

      {currentScreen === "buyer-offline" && profileData && (
        <BuyerOfflineScreen profile={profileData} onBack={() => setCurrentScreen("home")} />
      )}

      {currentScreen === "trade-hub" && profileData && (
        <TradeHubScreen
          profile={profileData}
          onBack={() => setCurrentScreen("home")}
          onOpenDeal={(conversation) => {
            setTradeConversation(conversation);
            setCurrentScreen("trade-deal");
          }}
        />
      )}

      {currentScreen === "trade-deal" && profileData && tradeConversation && (
        <TradeDealScreen
          profile={profileData}
          initialConversation={tradeConversation}
          onBack={() => {
            setTradeConversation(null);
            setCurrentScreen("trade-hub");
          }}
        />
      )}

      {currentScreen === "market-prices" && (
        <MarketPricesScreen onBackToHome={() => setCurrentScreen("home")} />
      )}

      {currentScreen === "buyers" && (
        <BuyersScreen
          onBackToHome={() => setCurrentScreen("home")}
          userRegion={profileData?.region}
        />
      )}

      {currentScreen === "notifications" && profileData && (
        <NotificationScreen
          profile={profileData}
          onBackToHome={() => setCurrentScreen("home")}
          onDeepLink={(deepLink) => {
            if(openPlanLink(deepLink)) return;
            if (deepLink === "smartcrop://weather") setCurrentScreen("weather");
            else if (deepLink === "smartcrop://market-prices")
              setCurrentScreen("market-prices");
            else if (deepLink === "smartcrop://yield-prediction")
              setCurrentScreen("yield-prediction");
            else if (deepLink === "smartcrop://trade-hub")
              setCurrentScreen("trade-hub");
            else setCurrentScreen("home");
          }}
        />
      )}
    </Animated.View>
  );
}

function AppSurface() {
  const {theme}=useTheme();
  return <View style={{flex:1,backgroundColor:theme.colors.background,overflow:'hidden'}}><AppContent/></View>;
}

export default function EntryScreen() {
  return (
    <SafeAreaProvider initialMetrics={initialWindowMetrics}>
      <I18nProvider>
        <ThemeProvider>
          <AppSurface />
        </ThemeProvider>
      </I18nProvider>
    </SafeAreaProvider>
  );
}
