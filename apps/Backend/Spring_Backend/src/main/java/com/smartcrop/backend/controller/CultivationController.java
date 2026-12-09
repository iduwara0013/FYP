package com.smartcrop.backend.controller;

import java.util.Map;
import java.util.concurrent.ExecutionException;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import com.google.cloud.firestore.Firestore;
import com.smartcrop.backend.service.CultivationSchedule;

@RestController
@RequestMapping("/api/collections/cropPlans")
public class CultivationController {
    private final Firestore firestore;
    public CultivationController(Firestore firestore) { this.firestore=firestore; }
    @PutMapping("/{id}/cultivation")
    public Map<String,String> save(@PathVariable String id,@RequestBody Map<String,Object> payload) throws Exception {
        if (!(payload.get("farmerId") instanceof String farmerId) || farmerId.isBlank() || !(payload.get("cultivation") instanceof Map<?,?> raw)) throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Missing farmer or cultivation plan");
        @SuppressWarnings("unchecked") Map<String,Object> plan=(Map<String,Object>) raw;
        try { CultivationSchedule.validate(plan); } catch(RuntimeException e) { throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid cultivation calendar",e); }
        var ref=firestore.collection("cropPlans").document(id);
        try { firestore.runTransaction(tx->{
            var doc=tx.get(ref).get();
            if(!doc.exists()) throw new ResponseStatusException(HttpStatus.NOT_FOUND,"Crop plan not found");
            if(!farmerId.equals(doc.getString("farmerId"))) throw new ResponseStatusException(HttpStatus.FORBIDDEN,"This crop plan belongs to another farmer");
            if("cancelled".equals(doc.getString("status"))) throw new ResponseStatusException(HttpStatus.CONFLICT,"A cancelled crop plan cannot be changed");
            tx.update(ref,Map.of("cultivation",plan,"status",plan.containsKey("harvest")?"completed":"active"));
            return null;
        }).get(); } catch (ExecutionException error) {
            Throwable cause=error;
            while(cause!=null){if(cause instanceof ResponseStatusException status)throw status;cause=cause.getCause();}
            throw error;
        }
        return Map.of("id",id,"message","Cultivation plan saved");
    }

    @PutMapping("/{id}/cancel")
    public Map<String,String> cancel(@PathVariable String id,@RequestBody Map<String,Object> payload) throws Exception {
        if (!(payload.get("farmerId") instanceof String farmerId) || farmerId.isBlank())
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Missing farmer");
        var ref=firestore.collection("cropPlans").document(id);
        try { firestore.runTransaction(tx->{
            var doc=tx.get(ref).get();
            if(!doc.exists()) throw new ResponseStatusException(HttpStatus.NOT_FOUND,"Crop plan not found");
            if(!farmerId.equals(doc.getString("farmerId"))) throw new ResponseStatusException(HttpStatus.FORBIDDEN,"This crop plan belongs to another farmer");
            if("cancelled".equals(doc.getString("status"))) return null;
            if("completed".equals(doc.getString("status")) || doc.get("cultivation.harvest")!=null)
                throw new ResponseStatusException(HttpStatus.CONFLICT,"A harvested crop plan cannot be cancelled");
            var updates=new java.util.HashMap<String,Object>();
            updates.put("status","cancelled");
            updates.put("cancelledAt",java.time.Instant.now().toString());
            if(doc.get("cultivation") instanceof Map<?,?> raw){
                var cultivation=new java.util.HashMap<String,Object>();
                raw.forEach((key,value)->cultivation.put(key.toString(),value));
                cultivation.put("remindersEnabled",false);
                updates.put("cultivation",cultivation);
            }
            tx.update(ref,updates);
            return null;
        }).get(); } catch (ExecutionException error) {
            Throwable cause=error;
            while(cause!=null){if(cause instanceof ResponseStatusException status)throw status;cause=cause.getCause();}
            throw error;
        }
        return Map.of("id",id,"status","cancelled");
    }
}
