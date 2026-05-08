package com.bikeapp;

import org.axonframework.serialization.upcasting.event.IntermediateEventRepresentation;
import org.axonframework.serialization.upcasting.event.SingleEventUpcaster;
import org.axonframework.serialization.SimpleSerializedType;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.Map;

@Configuration
public class AxonConfig {

    private static final Map<String, String> TYPE_MAPPINGS = Map.of(
            "BikeRegistered", "com.bikeapp.event.BikeRegistered",
            "BikeReserved", "com.bikeapp.event.BikeReserved",
            "BikeCheckedOut", "com.bikeapp.event.BikeCheckedOut",
            "BikeReturned", "com.bikeapp.event.BikeReturned",
            "BikeReservationCancelled", "com.bikeapp.event.BikeReservationCancelled",
            "BikeDecommissioned", "com.bikeapp.event.BikeDecommissioned"
    );

    @Bean
    public SingleEventUpcaster bikeEventUpcaster() {
        return new SingleEventUpcaster() {
            @Override
            protected boolean canUpcast(IntermediateEventRepresentation intermediateRepresentation) {
                return TYPE_MAPPINGS.containsKey(intermediateRepresentation.getType().getName());
            }

            @Override
            protected IntermediateEventRepresentation doUpcast(IntermediateEventRepresentation intermediateRepresentation) {
                String fullName = TYPE_MAPPINGS.get(intermediateRepresentation.getType().getName());
                return intermediateRepresentation.upcastPayload(
                        new SimpleSerializedType(fullName, intermediateRepresentation.getType().getRevision()),
                        intermediateRepresentation.getContentType(),
                        data -> data
                );
            }
        };
    }
}
