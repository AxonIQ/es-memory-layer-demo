package com.bikeapp.query;

import com.bikeapp.event.*;
import org.axonframework.eventhandling.EventHandler;
import org.axonframework.eventhandling.EventMessage;
import org.axonframework.queryhandling.QueryHandler;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class BikeProjection {

    private static final Logger log = LoggerFactory.getLogger(BikeProjection.class);

    private final Map<String, BikeSummary> bikes = new ConcurrentHashMap<>();

    @EventHandler
    public void on(EventMessage<?> message) {
        Object payload = message.getPayload();

        switch (payload) {
            case BikeRegistered e -> {
                bikes.put(e.bikeId(), new BikeSummary(
                        e.bikeId(), e.bikeType(), e.location(), BikeStatus.AVAILABLE, null
                ));
                log.info("Bike registered: {}", e.bikeId());
            }
            case BikeCheckedOut e -> {
                bikes.computeIfPresent(e.bikeId(), (id, existing) -> new BikeSummary(
                        id, existing.bikeType(), e.location(), BikeStatus.RENTED, e.renter()
                ));
            }
            case BikeReturned e -> {
                bikes.computeIfPresent(e.bikeId(), (id, existing) -> new BikeSummary(
                        id, existing.bikeType(), e.location(), BikeStatus.AVAILABLE, null
                ));
            }
            case BikeDecommissioned e -> bikes.remove(e.bikeId());
            case BikeReserved e -> {}
            case BikeReservationCancelled e -> {}
            default -> {}
        }
    }

    @QueryHandler
    public BikeSummary handle(FindBikeQuery query) {
        return bikes.get(query.bikeId());
    }

    @QueryHandler
    public BikeSummaryList handle(FindAllBikesQuery query) {
        return new BikeSummaryList(bikes.values().stream().toList());
    }
}
