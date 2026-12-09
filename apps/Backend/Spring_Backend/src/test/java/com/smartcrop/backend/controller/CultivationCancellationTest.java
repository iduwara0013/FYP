package com.smartcrop.backend.controller;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;
import com.google.api.core.ApiFutures;
import com.google.cloud.firestore.*;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.mockito.ArgumentMatchers;
import org.springframework.web.server.ResponseStatusException;

class CultivationCancellationTest {
    private final Firestore firestore = mock(Firestore.class);
    private final Transaction tx = mock(Transaction.class);
    private final DocumentReference ref = mock(DocumentReference.class);
    private final DocumentSnapshot doc = mock(DocumentSnapshot.class);
    private final CultivationController controller = new CultivationController(firestore);

    @BeforeEach void setup() throws Exception {
        var collection = mock(CollectionReference.class);
        when(firestore.collection("cropPlans")).thenReturn(collection);
        when(collection.document("plan-1")).thenReturn(ref);
        when(tx.get(ref)).thenReturn(ApiFutures.immediateFuture(doc));
        when(doc.exists()).thenReturn(true);
        when(doc.getString("farmerId")).thenReturn("farmer-1");
        when(doc.getString("status")).thenReturn("active");
        when(firestore.runTransaction(ArgumentMatchers.<Transaction.Function<Object>>any())).thenAnswer(call -> {
            Transaction.Function<Object> fn = call.getArgument(0);
            try { return ApiFutures.immediateFuture(fn.updateCallback(tx)); }
            catch (Exception error) { return ApiFutures.immediateFailedFuture(error); }
        });
    }
    @Test void cancelsWithoutDeletingHistory() throws Exception {
        var activities = java.util.List.of(Map.of("id", "done", "status", "completed"));
        when(doc.get("cultivation")).thenReturn(Map.of("remindersEnabled", true, "activities", activities));
        assertEquals("cancelled", controller.cancel("plan-1", Map.of("farmerId", "farmer-1")).get("status"));
        @SuppressWarnings("unchecked") ArgumentCaptor<Map<String,Object>> capture = ArgumentCaptor.forClass(Map.class);
        verify(tx).update(eq(ref), capture.capture());
        var updates = capture.getValue();
        assertEquals("cancelled", updates.get("status"));
        var cultivation = (Map<?,?>) updates.get("cultivation");
        assertEquals(false, cultivation.get("remindersEnabled"));
        assertEquals(activities, cultivation.get("activities"));
        assertNotNull(updates.get("cancelledAt"));
    }
    @Test void rejectsOtherFarmerAndMissingPlan() {
        assertEquals(403, assertThrows(ResponseStatusException.class, () -> controller.cancel("plan-1", Map.of("farmerId", "other"))).getStatusCode().value());
        when(doc.exists()).thenReturn(false);
        assertEquals(404, assertThrows(ResponseStatusException.class, () -> controller.cancel("plan-1", Map.of("farmerId", "farmer-1"))).getStatusCode().value());
        verify(tx, never()).update(eq(ref), ArgumentMatchers.<String,Object>anyMap());
    }
    @Test void completedPlansCannotBeCancelled() {
        when(doc.getString("status")).thenReturn("completed");
        assertEquals(409, assertThrows(ResponseStatusException.class, () -> controller.cancel("plan-1", Map.of("farmerId", "farmer-1"))).getStatusCode().value());
    }
    @Test void repeatedCancellationIsSafe() throws Exception {
        when(doc.getString("status")).thenReturn("cancelled");
        controller.cancel("plan-1", Map.of("farmerId", "farmer-1"));
        verify(tx, never()).update(eq(ref), ArgumentMatchers.<String,Object>anyMap());
    }
}
