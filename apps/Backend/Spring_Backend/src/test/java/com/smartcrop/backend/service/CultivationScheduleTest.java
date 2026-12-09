package com.smartcrop.backend.service;
import static org.junit.jupiter.api.Assertions.*;
import java.time.*;
import java.util.*;
import org.junit.jupiter.api.Test;
class CultivationScheduleTest {
    private Map<String,Object> activity(){return new HashMap<>(Map.of("id","fertilizer-21","kind","fertilizer","status","pending","dueDate","2026-10-13","time","07:00","title",Map.of("en","Fertilizer","si","පොහොර")));}
    private ZonedDateTime at(String value){return ZonedDateTime.of(LocalDateTime.parse(value),CultivationSchedule.ZONE);}
    @Test void dueTimeAndAdvanceNotice(){var a=activity();assertNull(CultivationSchedule.reminderPhase(a,at("2026-10-13T06:59:00")));assertEquals("due",CultivationSchedule.reminderPhase(a,at("2026-10-13T07:00:00")));assertEquals("upcoming",CultivationSchedule.reminderPhase(a,at("2026-10-12T07:00:00")));assertEquals("overdue",CultivationSchedule.reminderPhase(a,at("2026-10-14T08:00:00")));}
    @Test void completedAndSkippedNeverNotify(){var a=activity();for(String status:List.of("completed","skipped")){a.put("status",status);assertNull(CultivationSchedule.reminderPhase(a,at("2026-10-14T08:00:00")));}}
    @Test void weatherAdviceIncludesUnavailableAndSinhala(){assertTrue(CultivationSchedule.weatherMessage("fertilizer",12.0,29.0,false).contains("Heavy rain"));assertTrue(CultivationSchedule.weatherMessage("irrigation",4.0,29.0,false).contains("unnecessary"));assertTrue(CultivationSchedule.weatherMessage("fertilizer",null,null,true).contains("කාලගුණය"));}
    @Test void rejectsDuplicateIdsAndBadDates(){var a=activity();var plan=new HashMap<String,Object>(Map.of("plantingDate","2026-09-22","harvestDate","2026-12-31","durationDays",100,"language","en","remindersEnabled",true,"activities",List.of(a)));CultivationSchedule.validate(plan);plan.put("activities",List.of(a,a));assertThrows(IllegalArgumentException.class,()->CultivationSchedule.validate(plan));plan.put("activities",List.of(a));plan.put("harvestDate","2026-02-30");assertThrows(RuntimeException.class,()->CultivationSchedule.validate(plan));}
}
