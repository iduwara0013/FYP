/** Calendar dates are Sri Lankan field dates, never UTC-midnight timestamps. */
export type Bilingual = {
    en: string;
    si: string;
};
export type ActivityKind = 'preparation' | 'planting' | 'fertilizer' | 'irrigation' | 'inspection' | 'harvest';
export type CultivationActivity = {
    id: string;
    kind: ActivityKind;
    title: Bilingual;
    instructions: Bilingual;
    day: number;
    dueDate: string;
    time: string;
    status: 'pending' | 'completed' | 'skipped';
    completedAt?: string;
    note?: string;
    quantityKg?: number;
    postponed?: boolean;
};
export type CultivationPlan = {
    version: 1;
    plantingDate: string;
    harvestDate: string;
    plotName: string;
    soilType: string;
    variety: string;
    durationDays: number;
    language: 'en' | 'si';
    remindersEnabled: boolean;
    activities: CultivationActivity[];
    sourceUrl?: string;
    latitude?: number;
    longitude?: number;
    expoPushToken?: string;
    weather?: FieldForecast;
    harvest?: {
        date: string;
        quantityKg: number;
        pricePerKg: number;
        note: string;
    };
};
export type FieldForecast = {
    fetchedAt: string;
    days: {
        date: string;
        rainMm: number;
        maxTemperature: number;
    }[];
};
export const bi = (en: string, si: string): Bilingual => ({ en, si });
export function fieldToday(now = new Date()): string {
    return new Date(now.getTime() + 330 * 60000).toISOString().slice(0, 10);
}
export function validDate(value: string): boolean {
    return /^\d{4}-\d{2}-\d{2}$/.test(value) && !Number.isNaN(Date.parse(value)) && new Date(value).toISOString().slice(0, 10) === value;
}
export function addDays(date: string, days: number): string {
    const value = new Date(date + 'T12:00:00Z');
    value.setUTCDate(value.getUTCDate() + days);
    return value.toISOString().slice(0, 10);
}
export function daysBetween(a: string, b: string): number { return Math.round((Date.parse(b) - Date.parse(a)) / 86400000); }
// Timing only, from DOA HORDI. Rates require the local soil/variety programme.
const fertilizerPrograms: Record<string, {
    days: number[];
    url: string;
}> = {
    tomato: { days: [-2, 21, 42], url: 'https://doa.gov.lk/hordi-crop-tomato/' },
    cabbage: { days: [-1, 21, 42], url: 'https://doa.gov.lk/hordi-crop-cabbage/' },
    carrot: { days: [-1, 21, 42, 56, 63], url: 'https://doa.gov.lk/hordi-crop-carrot/' },
};
export function createCultivation(crop: string, plantingDate: string, durationDays: number, language: 'en' | 'si', settings: {
    plotName?: string;
    soilType?: string;
    variety?: string;
} = {}): CultivationPlan {
    if (!validDate(plantingDate))
        throw new Error('Invalid planting date');
    if (!Number.isInteger(durationDays) || durationDays < 30 || durationDays > 730)
        throw new Error('Invalid crop duration');
    const program = fertilizerPrograms[crop.toLowerCase()];
    const activities: CultivationActivity[] = [];
    const add = (kind: ActivityKind, day: number, title: Bilingual, instructions: Bilingual, time = '07:00') => {
        activities.push({ id: `${kind}-${day}`, kind, day, title, instructions, time, dueDate: addDays(plantingDate, day), status: 'pending' });
    };
    const ground: Record<string,Bilingual> = {
      tomato: bi('Break soil into a fine tilth, prepare planting holes and mix in decomposed organic matter. Prepare drains to prevent water retention.','පස සිහින් වන ලෙස සකස් කර සිටුවීමේ වළවල් සාදා දිරාපත් කාබනික ද්‍රව්‍ය මිශ්‍ර කරන්න. ජලය රැඳීම වැළැක්වීමට කාණු සකස් කරන්න.'),
      cabbage: bi('Prepare deep, well-drained loamy soil. Check acidity and obtain advice before adding lime. Prepare space for hardened seedlings.','ගැඹුරු හා හොඳින් ජලය බැස යන ලෝම පස සකස් කරන්න. ආම්ලිකතාව පරීක්ෂා කර හුණු යෙදීමට පෙර උපදෙස් ගන්න. දැඩි කළ පැළ සඳහා ඉඩ සකස් කරන්න.'),
      carrot: bi('Prepare fine, well-drained soil and raised beds approximately one metre wide. Remove stones and clods before direct sowing.','සිහින් හා හොඳින් ජලය බැස යන පස සහ මීටරයක් පමණ පළල උස් පාත්ති සකස් කරන්න. බීජ වැපිරීමට පෙර ගල් හා පස් කැට ඉවත් කරන්න.'),
    };
    add('preparation', -7, bi('Prepare the ground', 'බිම සකස් කරන්න'), ground[crop.toLowerCase()] ?? bi('Clear weeds, loosen soil and prepare beds or bunds appropriate to this crop. Provide drainage and check soil before planting.', 'වල් ඉවත් කර පස බුරුල් කර බෝගයට සුදුසු පාත්ති හෝ නියර සකස් කරන්න. ජලාපවහනය සකස් කර සිටුවීමට පෙර පස පරීක්ෂා කරන්න.'));
    add('preparation', -3, bi('Check seeds and soil', 'බීජ සහ පස පරීක්ෂා කරන්න'), bi('Confirm healthy planting material, variety, spacing and soil-test advice with your agricultural officer.', 'නිරෝගී රෝපණ ද්‍රව්‍ය, ප්‍රභේදය, පරතරය සහ පාංශු පරීක්ෂණ උපදෙස් කෘෂිකර්ම නිලධාරියා සමඟ තහවුරු කරන්න.'));
    add('planting', 0, bi('Plant or transplant', 'සිටුවීම හෝ පැළ මාරු කිරීම'), bi('Record the actual field planting date. Check spacing and water the root zone as needed. Later activities are calculated from this date.', 'සැබෑ ක්ෂේත්‍ර සිටුවීමේ දිනය සටහන් කරන්න. පරතරය පරීක්ෂා කර අවශ්‍ය පරිදි මුල් කලාපයට ජලය දෙන්න. ඉදිරි කටයුතු මෙම දිනයෙන් ගණනය වේ.'), '16:00');
    for (const day of program?.days ?? [-2, 21, 42]) {
        if (day >= durationDays)
            continue;
        add('fertilizer', day, bi(day < 0 ? 'Basal fertilizer' : `Top dressing · day ${day}`, day < 0 ? 'මූලික පොහොර' : `මතුපිට පොහොර · දින ${day}`), bi(program ? 'This timing follows DOA crop guidance. Remove weeds first. Confirm formulation and quantity using the soil test, district and variety. Avoid application to flooded soil or before heavy rain. Record the amount actually applied.' : 'Estimated nutrient-review checkpoint. Ask your agricultural officer for this crop’s fertilizer programme before applying. Record the approved fertilizer and quantity; do not apply a generic dose.', 'පළමුව වල් ඉවත් කරන්න. පාංශු පරීක්ෂණය, දිස්ත්‍රික්කය හා ප්‍රභේදය අනුව පොහොර වර්ගය හා ප්‍රමාණය කෘෂිකර්ම නිලධාරියා සමඟ තහවුරු කරන්න. ජලයෙන් යට වූ පසට හෝ තද වැසි පෙර පොහොර නොයොදන්න. යෙදූ ප්‍රමාණය සටහන් කරන්න.'));
    }
    // A moisture inspection is deliberately not an unconditional watering dose.
    for (let day = 1; day < durationDays; day += day < 14 ? 1 : 3)
        add('irrigation', day, bi('Check soil moisture and irrigation', 'පාංශු තෙතමනය හා වාරි ජලය පරීක්ෂා කරන්න'), bi('Check moisture at the root zone and recent rainfall. Water only when the crop needs it. Use the weather advice below; check drainage if rain is expected. Record what you did.', 'මුල් කලාපයේ තෙතමනය හා මෑත වැසි පරීක්ෂා කරන්න. බෝගයට අවශ්‍ය නම් පමණක් ජලය දෙන්න. පහත කාලගුණ උපදෙස් භාවිත කරන්න. වැසි අපේක්ෂිත නම් ජලාපවහනය පරීක්ෂා කරන්න. කළ දේ සටහන් කරන්න.'));
    for (let day = 7; day < durationDays; day += 7)
        add('inspection', day, bi('Inspect weeds, pests and crop growth', 'වල්, පළිබෝධ හා බෝග වර්ධනය පරීක්ෂා කරන්න'), bi('Inspect leaves and roots, remove weeds and record symptoms. Contact your agricultural officer if the crop is affected.', 'පත්‍ර හා මුල් පරීක්ෂා කර වල් ඉවත් කර රෝග ලක්ෂණ සටහන් කරන්න. බෝගයට හානි නම් කෘෂිකර්ම නිලධාරියා අමතන්න.'));
    add('harvest', durationDays - 7, bi('Check harvest maturity', 'අස්වැන්නෙහි පරිණතභාවය පරීක්ෂා කරන්න'), bi('The harvest date is an estimate. Check crop maturity and arrange harvesting, transport and storage.', 'අස්වැන්න දිනය ඇස්තමේන්තුවකි. බෝගයේ පරිණතභාවය පරීක්ෂා කර නෙලීම, ප්‍රවාහනය හා ගබඩා කිරීම සැලසුම් කරන්න.'));
    add('harvest', durationDays, bi('Harvest and record results', 'අස්වැන්න නෙලා ප්‍රතිඵල සටහන් කරන්න'), bi('Harvest when mature. Enter the actual date, harvested kilograms and selling price in Records.', 'පරිණත වූ විට අස්වැන්න නෙලන්න. සැබෑ දිනය, කිලෝග්‍රෑම් හා විකිණුම් මිල සටහන් කොටසට ඇතුළත් කරන්න.'));
    return { version: 1, plantingDate, harvestDate: addDays(plantingDate, durationDays), durationDays, plotName: settings.plotName ?? '', soilType: settings.soilType ?? '', variety: settings.variety ?? '', language, remindersEnabled: true, activities: activities.sort((a, b) => a.dueDate.localeCompare(b.dueDate)), sourceUrl: program?.url };
}
export function reschedulePlanting(plan: CultivationPlan, date: string): CultivationPlan {
    if (!validDate(date))
        throw new Error('Invalid planting date');
    const shift = daysBetween(plan.plantingDate, date);
    return { ...plan, plantingDate: date, harvestDate: addDays(date, plan.durationDays), activities: plan.activities.map(a => a.status === 'pending' ? { ...a, dueDate: addDays(a.dueDate, shift) } : a) };
}
export function weatherAdvice(activity: CultivationActivity, forecast?: FieldForecast): Bilingual {
    const day = forecast?.days.find(d => d.date === activity.dueDate);
    const stale = !forecast || !Number.isFinite(Date.parse(forecast.fetchedAt)) || Date.now() - Date.parse(forecast.fetchedAt) > 12 * 3600000;
    if (!day || stale)
        return bi('Forecast unavailable for this date. Check weather and field conditions before starting.', 'මෙම දිනයට කාලගුණ අනාවැකිය නොමැත. ආරම්භයට පෙර කාලගුණය හා ක්ෂේත්‍ර තත්ත්වය පරීක්ෂා කරන්න.');
    if (day.rainMm >= 10)
        return bi('Heavy rain forecast: postpone fertilizer or irrigation and inspect drainage.', 'තද වැසි අපේක්ෂිතය: පොහොර හා ජලය යෙදීම කල් දමා ජලාපවහනය පරීක්ෂා කරන්න.');
    if (activity.kind === 'irrigation' && day.rainMm >= 3)
        return bi('Rain expected: inspect soil first; additional irrigation may be unnecessary.', 'වැසි අපේක්ෂිතය: පළමුව පස පරීක්ෂා කරන්න. අමතර ජලය අවශ්‍ය නොවිය හැක.');
    if (day.maxTemperature >= 34)
        return bi('Hot conditions: inspect moisture and work during the cooler morning or evening.', 'උණුසුම් තත්ත්වය: තෙතමනය පරීක්ෂා කර සිසිල් උදෑසන හෝ සවස වැඩ කරන්න.');
    return bi('No heavy rain forecast. Check field moisture before watering or applying fertilizer.', 'තද වැසි අපේක්ෂා නොකෙරේ. ජලය හෝ පොහොර යෙදීමට පෙර ක්ෂේත්‍ර තෙතමනය පරීක්ෂා කරන්න.');
}
export function cultivationProgress(plan: CultivationPlan): number { return plan.harvest ? 100 : Math.round(100 * plan.activities.filter(a => a.status !== 'pending').length / plan.activities.length); }
export function growthStage(plan: CultivationPlan, today = fieldToday()): Bilingual {
    const day = daysBetween(plan.plantingDate, today);
    if (plan.harvest)
        return bi('Harvest completed', 'අස්වැන්න අවසන්');
    if (day < 0)
        return bi('Land preparation', 'බිම සකස් කිරීම');
    if (day < 14)
        return bi('Establishment', 'පැළ ස්ථාපනය');
    if (day < plan.durationDays * .45)
        return bi('Vegetative growth', 'ශාක වර්ධනය');
    if (day < plan.durationDays * .85)
        return bi('Crop development', 'බෝග වර්ධනය');
    return bi('Harvest readiness', 'අස්වැන්නට සූදානම්');
}
