import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';
import { addDays, type CultivationPlan, type FieldForecast } from './cultivation';
import { cancelCropPlan, getCropPlansForFarmer, saveCultivation, type SavedCropPlan } from './spring-api';
import { buildCropPlan } from './cropPlanBuilder';
import type { CropPlanDraft } from './plan-types';
import { requestNotificationPermission } from './notifications/NotificationService';
import { fetchWithTimeout } from './agent-api';
export function savedPlanDraft(saved: SavedCropPlan): CropPlanDraft {
    const draft = buildCropPlan({ cropId: saved.cropId ?? saved.cropName, cropName: saved.cropName, score: 0, predictedYieldTPerHa: null, marketPriceRsPerKg: null, estimatedDemandTonnes: null, expectedSupplyTonnes: null, demandGapTonnes: null, expectedGrossRevenueRs: null, competitionLevel: null, riskLevel: null, weatherSuitability: null, explanation: '', factors: null, dataStatus: 'ESTIMATED' }, null, saved.season, saved.year, saved.cultivatedArea, saved.hasIrrigation ?? false);
    return { ...draft, id: saved.id, farmerId: saved.farmerId, saved: true, location: saved.location, cultivation: saved.cultivation, expectedProductionTonnes: saved.predictedProduction ?? null, expectedRevenueRs: null, marketPriceRsPerKg: null };
}
export async function fetchFieldForecast(region: string): Promise<{
    forecast: FieldForecast;
    latitude: number;
    longitude: number;
}> {
    const response = await fetchWithTimeout(`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(region)}&count=10&countryCode=LK&format=json`, {}, 12000);
    if (!response.ok)
        throw new Error('Location unavailable');
    const data = await response.json();
    const location = data.results?.find((r: {
        country_code: string;
    }) => r.country_code === 'LK');
    if (!location)
        throw new Error('Location unavailable');
    const weather = await fetchWithTimeout(`https://api.open-meteo.com/v1/forecast?latitude=${location.latitude}&longitude=${location.longitude}&daily=precipitation_sum,temperature_2m_max&forecast_days=7&timezone=Asia%2FColombo`, {}, 12000);
    if (!weather.ok)
        throw new Error('Forecast unavailable');
    const forecast = await weather.json();
    if (!forecast.daily?.time)
        throw new Error('Forecast unavailable');
    return { latitude: location.latitude, longitude: location.longitude, forecast: { fetchedAt: new Date().toISOString(), days: forecast.daily.time.map((date: string, i: number) => ({ date, rainMm: forecast.daily.precipitation_sum[i], maxTemperature: forecast.daily.temperature_2m_max[i] })) } };
}
export async function persistCultivation(id: string, farmerId: string, plan: CultivationPlan): Promise<void> {
    await saveCultivation(id, farmerId, plan);
    await AsyncStorage.setItem(`cultivation:${farmerId}:${id}`, JSON.stringify(plan)).catch(() => {});
    await schedulePlanReminders(id, farmerId, plan).catch(() => { });
}
export async function schedulePlanReminders(id: string, farmerId: string, plan: CultivationPlan): Promise<void> {
    if (Platform.OS === 'web')
        return;
    const key = `cultivation-reminders:${farmerId}:${id}`;
    const previous = JSON.parse(await AsyncStorage.getItem(key) ?? '[]') as string[];
    await Promise.all(previous.map(n => Notifications.cancelScheduledNotificationAsync(n)));
    await AsyncStorage.setItem(key, '[]');
    // Server pushes when an EAS token exists; local fallback survives app closure.
    if (!plan.remindersEnabled || plan.harvest || plan.expoPushToken || !await requestNotificationPermission())
        return;
    if (Platform.OS === 'android')
        await Notifications.setNotificationChannelAsync('cultivation', { name: 'Crop plans', importance: Notifications.AndroidImportance.HIGH });
    const identifiers: string[] = [];
    const existing = await Notifications.getAllScheduledNotificationsAsync();
    const available = Math.max(0, 60 - existing.length);
    try {
        for (const activity of plan.activities.filter(a => a.status === 'pending')) {
            for (const offset of [-1, 0]) {
                if (identifiers.length >= Math.min(40, available))
                    break;
                const date = new Date(`${addDays(activity.dueDate, offset)}T${activity.time}:00+05:30`);
                if (date.getTime() <= Date.now())
                    continue;
                identifiers.push(await Notifications.scheduleNotificationAsync({ content: { title: activity.title[plan.language], body: plan.language === 'si' ? 'බෝග සැලැස්මේ කටයුත්ත නියමිතය. ආරම්භයට පෙර කාලගුණය හා පස පරීක්ෂා කරන්න.' : 'Crop-plan activity is approaching. Open the plan and check weather and soil before starting.', data: { deepLink: `smartcrop://crop-plan/${encodeURIComponent(id)}?activity=${activity.id}`, farmerId }, sound: true }, trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date, channelId: 'cultivation' } }));
            }
        }
    }
    finally {
        await AsyncStorage.setItem(key, JSON.stringify(identifiers));
    }
}
export async function restorePlanReminders(farmerId: string) {
    const plans = await getCropPlansForFarmer(farmerId);
    for (const plan of plans)
        if (plan.status === 'cancelled' || plan.status === 'completed')
            await cancelPlanReminders(plan.id, farmerId);
        else if (plan.cultivation)
            await schedulePlanReminders(plan.id, farmerId, plan.cultivation);
}
export async function cancelPlanReminders(planId: string, farmerId: string) {
    const key = `cultivation-reminders:${farmerId}:${planId}`;
    const ids = JSON.parse(await AsyncStorage.getItem(key) ?? '[]') as string[];
    if (Platform.OS !== 'web')
        await Promise.all(ids.map(id => Notifications.cancelScheduledNotificationAsync(id)));
    await AsyncStorage.removeItem(key);
}
export async function cancelGrowingPlan(plan: SavedCropPlan, farmerId: string): Promise<boolean> {
    await cancelCropPlan(plan.id, farmerId);
    // The server change is authoritative; a local cleanup failure must not undo it.
    try {
        await cancelPlanReminders(plan.id, farmerId);
        if (plan.cultivation)
            await AsyncStorage.setItem(`cultivation:${farmerId}:${plan.id}`, JSON.stringify({ ...plan.cultivation, remindersEnabled: false }));
        return true;
    } catch {
        return false;
    }
}
export async function cancelFarmerPlanReminders(farmerId: string) {
    const keys = (await AsyncStorage.getAllKeys()).filter(k => k.startsWith(`cultivation-reminders:${farmerId}:`));
    for (const key of keys) {
        const ids = JSON.parse(await AsyncStorage.getItem(key) ?? '[]') as string[];
        if (Platform.OS !== 'web')
            await Promise.all(ids.map(id => Notifications.cancelScheduledNotificationAsync(id)));
        await AsyncStorage.removeItem(key);
    }
}
