package com.smartcrop.backend.service;

import java.net.URI;
import java.net.http.*;
import java.time.*;
import java.util.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.google.cloud.firestore.*;

/** Durable in-app reminders and optional Expo push. Runs independently of the mobile app. */
@Service
public class CultivationReminderService {
    private static final Logger log=LoggerFactory.getLogger(CultivationReminderService.class);
    private final Firestore firestore;
    private final ObjectMapper json;
    private final HttpClient http=HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(8)).build();
    public CultivationReminderService(Firestore firestore,ObjectMapper json){this.firestore=firestore;this.json=json;}

    @Scheduled(initialDelayString="${cultivation.reminders.initial-delay-ms:60000}",fixedDelayString="${cultivation.reminders.interval-ms:900000}")
    public void checkPlans(){
        try {
            var plans=firestore.collection("cropPlans").whereEqualTo("status","active").get().get();
            for(var doc:plans.getDocuments()) {
                try { process(doc); } catch(Exception e) {log.warn("Crop reminder check failed for {}: {}",doc.getId(),e.getMessage());}
            }
            var pending=firestore.collection("app_notifications").whereEqualTo("pushSent",false).limit(50).get().get();
            for(var event:pending.getDocuments())push(event);
        } catch(Exception e){log.warn("Crop reminder scan unavailable: {}",e.getMessage());}
    }
    @SuppressWarnings("unchecked")
    private void process(QueryDocumentSnapshot snapshot) throws Exception {
        if(!(snapshot.get("cultivation") instanceof Map<?,?> raw))return;
        var initial=(Map<String,Object>)raw;
        if(!Boolean.TRUE.equals(initial.get("remindersEnabled"))||initial.containsKey("harvest"))return;
        Map<String,double[]> weather=forecast(initial);
        ZonedDateTime now=ZonedDateTime.now(CultivationSchedule.ZONE);
        // Re-read inside the transaction so completed or rescheduled activities aren't overwritten.
        firestore.runTransaction(tx->{
            var fresh=tx.get(snapshot.getReference()).get();
            if(!"active".equals(fresh.getString("status"))||!(fresh.get("cultivation") instanceof Map<?,?> map))return List.<Map<String,Object>>of();
            var plan=new HashMap<>((Map<String,Object>)map);
            if(!Boolean.TRUE.equals(plan.get("remindersEnabled"))||plan.containsKey("harvest"))return List.<Map<String,Object>>of();
            List<Map<String,Object>> activities=new ArrayList<>();
            List<Map<String,Object>> notifications=new ArrayList<>();
            List<DocumentReference> references=new ArrayList<>();
            boolean changed=false;
            boolean si="si".equals(plan.get("language"));
            for(Object value:(List<?>)plan.get("activities")) {
                var a=new HashMap<>((Map<String,Object>)value);activities.add(a);
                String phase=CultivationSchedule.reminderPhase(a,now);
                if(phase==null)continue;
                String oldDate=a.get("dueDate").toString();String kind=a.get("kind").toString();
                double[] predicted=weather.get(oldDate);
                if("fertilizer".equals(kind)&&!"upcoming".equals(phase)&&predicted!=null&&predicted[0]>=10&&oldDate.equals(now.toLocalDate().toString())) {
                    a.put("dueDate",LocalDate.parse(oldDate).plusDays(1).toString());a.put("postponed",true);phase="weather";changed=true;
                }
                String eventId="cultivation-"+snapshot.getId()+"-"+a.get("id")+"-"+oldDate+"-"+phase+"-"+now.toLocalDate();
                var reference=firestore.collection("app_notifications").document(eventId);
                boolean existed=tx.get(reference).get().exists();
                if(existed)continue;
                String title=((Map<String,String>)a.get("title")).get(si?"si":"en");
                String prefix=si?(phase.equals("upcoming")?"හෙට":phase.equals("overdue")?"ප්‍රමාදයි":phase.equals("weather")?"කල් දැමිණි":"අද"):(phase.equals("upcoming")?"Tomorrow":phase.equals("overdue")?"Overdue":phase.equals("weather")?"Postponed":"Today");
                String advice=CultivationSchedule.weatherMessage(kind,predicted==null?null:predicted[0],predicted==null?null:predicted[1],si);
                var event=new HashMap<String,Object>();
                event.put("user_id",fresh.getString("farmerId"));event.put("title",prefix+": "+title);event.put("body",fresh.getString("cropName")+" · "+a.get("dueDate")+" · "+a.get("time")+". "+advice);
                event.put("category","tips");event.put("emoji","🌱");event.put("priority","normal");event.put("read_status","unread");event.put("created_at_text",now.toInstant().toString());
                event.put("deep_link","smartcrop://crop-plan/"+snapshot.getId()+"?activity="+a.get("id"));
                event.put("planId",snapshot.getId());event.put("activityId",a.get("id"));event.put("scheduledDate",a.get("dueDate"));
                event.put("pushToken",Objects.toString(plan.get("expoPushToken"),""));event.put("pushSent",false);
                notifications.add(event);references.add(reference);
            }
            // Firestore transactions require every read before the first write.
            for(int i=0;i<notifications.size();i++)tx.create(references.get(i),notifications.get(i));
            if(changed){activities.sort(Comparator.comparing(a->a.get("dueDate").toString()));plan.put("activities",activities);tx.update(snapshot.getReference(),"cultivation",plan);}
            return notifications;
        }).get();
    }
    private Map<String,double[]> forecast(Map<String,Object> plan) {
        Map<String,double[]> result=new HashMap<>();
        if(!(plan.get("latitude") instanceof Number lat)||!(plan.get("longitude") instanceof Number lon))return result;
        try {
            URI uri=URI.create("https://api.open-meteo.com/v1/forecast?latitude="+lat.doubleValue()+"&longitude="+lon.doubleValue()+"&daily=precipitation_sum,temperature_2m_max&forecast_days=7&timezone=Asia%2FColombo");
            var response=http.send(HttpRequest.newBuilder(uri).timeout(Duration.ofSeconds(12)).GET().build(),HttpResponse.BodyHandlers.ofString());
            if(response.statusCode()!=200)return result;
            var daily=json.readTree(response.body()).path("daily");
            for(int i=0;i<daily.path("time").size();i++)if(daily.path("precipitation_sum").get(i).isNumber()&&daily.path("temperature_2m_max").get(i).isNumber())result.put(daily.path("time").get(i).asText(),new double[]{daily.path("precipitation_sum").get(i).asDouble(),daily.path("temperature_2m_max").get(i).asDouble()});
        }catch(Exception e){log.debug("Cultivation weather unavailable: {}",e.getMessage());}
        return result;
    }
    private void push(QueryDocumentSnapshot event) {
        String token=Objects.toString(event.get("pushToken"),"");
        try {
            var current=firestore.collection("cropPlans").document(event.getString("planId")).get().get();
            if(!"active".equals(current.getString("status")) || !(current.get("cultivation") instanceof Map<?,?> plan) || !Boolean.TRUE.equals(plan.get("remindersEnabled")) || !(plan.get("activities") instanceof List<?> activities) || activities.stream().noneMatch(a->a instanceof Map<?,?> activity && Objects.equals(activity.get("id"),event.get("activityId")) && Objects.equals(activity.get("dueDate"),event.get("scheduledDate")) && "pending".equals(activity.get("status")))) {
                event.getReference().update("pushSent",true).get();return;
            }
            if(!token.startsWith("ExponentPushToken[")&&!token.startsWith("ExpoPushToken[")){event.getReference().update("pushSent",true).get();return;}
            var body=Map.of("to",token,"title",event.get("title"),"body",event.get("body"),"sound","default","data",Map.of("deepLink",event.get("deep_link")));
            var response=http.send(HttpRequest.newBuilder(URI.create("https://exp.host/--/api/v2/push/send")).timeout(Duration.ofSeconds(10)).header("Content-Type","application/json").POST(HttpRequest.BodyPublishers.ofString(json.writeValueAsString(body))).build(),HttpResponse.BodyHandlers.ofString());
            if(response.statusCode()==200){
                var ticket=json.readTree(response.body()).path("data");
                if("ok".equals(ticket.path("status").asText())||"DeviceNotRegistered".equals(ticket.path("details").path("error").asText()))event.getReference().update("pushSent",true).get();
                else log.warn("Cultivation push ticket error: {}",ticket.path("details").path("error").asText());
            } else log.warn("Cultivation push delivery returned {}",response.statusCode());
        }catch(Exception e){log.warn("Cultivation push unavailable: {}",e.getMessage());}
    }
}
