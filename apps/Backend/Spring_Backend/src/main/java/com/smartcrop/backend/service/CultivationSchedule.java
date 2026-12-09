package com.smartcrop.backend.service;

import java.time.*;
import java.util.*;

/** Pure calendar rules, shared by validation and the scheduled reminder worker. */
public final class CultivationSchedule {
    public static final ZoneId ZONE = ZoneId.of("Asia/Colombo");
    private CultivationSchedule() {}

    public static void validate(Map<String, Object> plan) {
        LocalDate planting = LocalDate.parse(Objects.toString(plan.get("plantingDate")));
        LocalDate harvest = LocalDate.parse(Objects.toString(plan.get("harvestDate")));
        int duration = ((Number) plan.get("durationDays")).intValue();
        if (duration < 30 || duration > 730 || !harvest.equals(planting.plusDays(duration))) throw new IllegalArgumentException("Invalid cultivation duration");
        if (!List.of("en", "si").contains(plan.get("language"))) throw new IllegalArgumentException("Invalid language");
        if (!(plan.get("remindersEnabled") instanceof Boolean)) throw new IllegalArgumentException("Invalid reminders setting");
        if (!(plan.get("activities") instanceof List<?> activities) || activities.isEmpty() || activities.size() > 500) throw new IllegalArgumentException("Invalid activities");
        Set<String> ids = new HashSet<>();
        for (Object value : activities) {
            if (!(value instanceof Map<?,?> a)) throw new IllegalArgumentException("Invalid activity");
            String id = Objects.toString(a.get("id"));
            if (!id.matches("[a-z]+--?\\d+") || !ids.add(id)) throw new IllegalArgumentException("Invalid activity id");
            LocalDate date = LocalDate.parse(Objects.toString(a.get("dueDate")));
            if (date.isBefore(planting.minusDays(60)) || date.isAfter(harvest.plusDays(365))) throw new IllegalArgumentException("Activity date outside plan");
            LocalTime.parse(Objects.toString(a.get("time")));
            if (!List.of("pending", "completed", "skipped").contains(a.get("status"))) throw new IllegalArgumentException("Invalid activity status");
            if (!List.of("preparation", "planting", "fertilizer", "irrigation", "inspection", "harvest").contains(a.get("kind"))) throw new IllegalArgumentException("Invalid activity kind");
            if (!(a.get("title") instanceof Map<?,?> title) || !(title.get("en") instanceof String) || !(title.get("si") instanceof String)) throw new IllegalArgumentException("Missing activity title");
            if (a.get("quantityKg") instanceof Number n && (!Double.isFinite(n.doubleValue()) || n.doubleValue()<0)) throw new IllegalArgumentException("Invalid quantity");
        }
        if (plan.get("harvest") instanceof Map<?,?> record) {
            LocalDate actual = LocalDate.parse(Objects.toString(record.get("date")));
            if (actual.isBefore(planting) || actual.isAfter(LocalDate.now(ZONE))) throw new IllegalArgumentException("Invalid harvest date");
            for(String key:List.of("quantityKg","pricePerKg")) if (!(record.get(key) instanceof Number n) || !Double.isFinite(n.doubleValue()) || n.doubleValue()<0) throw new IllegalArgumentException("Invalid harvest value");
        }
    }

    public static String reminderPhase(Map<String, Object> activity, ZonedDateTime now) {
        if (!"pending".equals(activity.get("status"))) return null;
        LocalDate due = LocalDate.parse(Objects.toString(activity.get("dueDate")));
        LocalDate today = now.withZoneSameInstant(ZONE).toLocalDate();
        LocalTime time = now.withZoneSameInstant(ZONE).toLocalTime();
        if (today.equals(due.minusDays(1)) && !time.isBefore(LocalTime.of(7,0))) return "upcoming";
        if (today.equals(due) && !time.isBefore(LocalTime.parse(Objects.toString(activity.get("time"))))) return "due";
        if (today.isAfter(due) && !time.isBefore(LocalTime.of(7,0))) return "overdue";
        return null;
    }
    public static String weatherMessage(String kind, Double rain, Double temperature, boolean sinhala) {
        if(rain == null) return sinhala ? "කාලගුණය නොමැත. ආරම්භයට පෙර ක්ෂේත්‍ර තත්ත්වය පරීක්ෂා කරන්න." : "Forecast unavailable. Check field conditions before starting.";
        if(rain>=10) return sinhala ? "තද වැසි අපේක්ෂිතය. පොහොර හා ජලය යෙදීම කල් දමා ජලාපවහනය පරීක්ෂා කරන්න." : "Heavy rain expected. Delay fertilizer or irrigation and inspect drainage.";
        if(kind.equals("irrigation") && rain>=3) return sinhala ? "වැසි අපේක්ෂිතය. පළමුව පස පරීක්ෂා කරන්න; අමතර ජලය අවශ්‍ය නොවිය හැක." : "Rain expected. Inspect soil first; additional irrigation may be unnecessary.";
        if(temperature!=null && temperature>=34) return sinhala ? "උණුසුම් තත්ත්වය. සිසිල් උදෑසන හෝ සවස වැඩ කරන්න." : "Hot conditions. Work in the cooler morning or evening.";
        return sinhala ? "ආරම්භයට පෙර පාංශු තෙතමනය පරීක්ෂා කරන්න." : "Check soil moisture before starting.";
    }
}
