package com.bikeapp.event;

public record BikeReserved(String bikeId, String renter, String location, String dateTime, String reservationId) {
}
